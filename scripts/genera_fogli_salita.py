#!/usr/bin/env python3
"""
genera_fogli_salita.py - i quattro fogli della salita a Hammerfist, per giocatori e DM.

PROVVISORIO. Lo sostituirà render_map_svg quando saprà disegnare il sentiero
curvo (proposta ADR-0202, non ancora nel repo). Fino ad allora chi cambia un
contratto in "08_La Battaglia Di Hammerfist/Mappe/sentiero-specchio/" deve
riportare il cambio anche qui: questo script non li legge, ha la geometria e i
testi scritti dentro.

Disegna un SVG per foglio e lo rasterizza con lo script Node accanto
(genera_fogli_salita.js). Uscita: 8 PNG in
"08_La Battaglia Di Hammerfist/Mappe/salita-stampa/". Gli SVG non restano.

Uso:
    python3 scripts/genera_fogli_salita.py

Serve (canale unstable, ADR-0099): node con il pacchetto playwright e il suo
Chromium, installati a mano; il repo non li installa. I caratteri sono quelli
del sistema (EB Garamond, poi Georgia, poi DejaVu Serif): su un'altra macchina
i pixel possono differire.

Icone da game-icons.net, licenza CC BY 3.0: falling di sbed, wind-slap e
wolf-head di Lorc, qui ricolorate. Il credito è stampato in fondo a ogni foglio.

Exit code: 0 = ok; 1 = node o playwright mancanti, o rasterizzazione fallita.
"""
from __future__ import annotations

import argparse
import math
import random
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
USCITA = RADICE / "08_La Battaglia Di Hammerfist" / "Mappe" / "salita-stampa"
RASTER = Path(__file__).resolve().with_name("genera_fogli_salita.js")

CREDITO = "Icone: game-icons.net, CC BY 3.0 · falling di sbed · wind-slap e wolf-head di Lorc · ricolorate"
ALTEZZA_CREDITO = 18      # unità SVG della fascia aggiunta sotto il foglio

# misure del foglio: quadretto, origine della griglia, griglia 20 x 25
S, X, Y = 28, 46, 41
W, H = 20, 25
INK, CARTA, ROSSO, BLU = '#2b2118', '#f3ead6', '#a01f26', '#1f4e9c'


# ---- proiezione a specchio: parete a est, vuoto a ovest; testi e lettere restano dritti
def px(x):
    return X + (W - x)*S


def py(y):
    return Y + y*S




# ---- primitive
def rect(x, y, w, h, f, extra=''):
    return f'<rect x="{px(x+w):.1f}" y="{py(y):.1f}" width="{w*S:.1f}" height="{h*S:.1f}" fill="{f}" {extra}/>'

def linea(pts, col, w, extra=''):
    return f'<path d="M' + ' L'.join(f'{px(a):.1f} {py(b):.1f}' for a, b in pts) + f'" fill="none" stroke="{col}" stroke-width="{w}" {extra}/>'

def testo(x, y, t, sz=15, col=INK, extra='text-anchor="middle"'):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{sz}" font-weight="bold" fill="{col}" {extra}>{t}</text>'

def sasso(x, y):
    a, b = px(x+1), py(y)
    return (f'<path d="M{a+3} {b+22} L{a+6} {b+8} L{a+15} {b+3} L{a+24} {b+10} L{a+25} {b+23} L{a+14} {b+26} Z" fill="#6f6a60" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M{a+6} {b+8} L{a+14} {b+13} L{a+24} {b+10} M{a+14} {b+13} L{a+14} {b+26}" fill="none" stroke="#b9b3a5" stroke-width="1.5"/>')

def worg(x, y):
    return (f'<g transform="translate({px(x+.5):.1f},{py(y+.5):.1f})"><rect x="-10" y="-10" width="20" height="20" transform="rotate(45)" fill="{ROSSO}" stroke="{CARTA}" stroke-width="2"/>'
            f'<path d="M-7 -6 L-2 -2 L2 -2 L7 -6 L6 2 L0 8 L-6 2 Z" fill="{CARTA}"/></g>')

def ic(nome, col=CARTA):
    L = f'fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    return {
     'equilibrio': f'<circle cx="0" cy="-7" r="2.6" fill="{col}"/><path d="M0 -4 L0 2 M-9 -3 L0 -1 L9 -5 M0 2 L-3 8 M0 2 L4 8" {L}/><path d="M-10 9.5 L10 9.5" {L}/>',
    }[nome]

def badge(x, y, nome, testo, fondo=INK):
    """Pastiglia: icona + poche cifre, centrata in (x, y) px."""
    w = 40 + 11 * len(testo)
    return (f'<g transform="translate({x-w/2:.1f},{y:.1f})"><rect x="0" y="-15" width="{w:.1f}" height="30" rx="15" fill="{fondo}" stroke="{CARTA}" stroke-width="2"/>'
            f'<g transform="translate(16,0)">{ic(nome)}</g><text x="29" y="6" font-size="17" font-weight="bold" fill="{CARTA}">{testo}</text></g>')

def porta(x, y, testo):
    w = 40 + 10.2 * len(testo)
    return (f'<g transform="translate({x:.1f},{y:.1f})"><rect x="0" y="-13" width="{w:.1f}" height="26" rx="4" fill="{BLU}" stroke="{CARTA}" stroke-width="2"/>'
            f'<path d="M14 7 L14 -7 M8 -1 L14 -8 L20 -1" fill="none" stroke="{CARTA}" stroke-width="3" stroke-linecap="round"/>'
            f'<text x="27" y="5.5" font-size="15" font-weight="bold" fill="{CARTA}">{testo}</text></g>')


# ---- geometria del sentiero: colonne e righe dall’alto, ogni foglio entra ed esce a x=10
VIE = {1: [(10,25),(10.5,23),(14,18.5),(6,12.5),(13.5,6.5),(10,2),(10,0)],
       2: [(10,25),(6.5,21),(14,15),(6,9),(13,4),(10,0)],
       3: [(10,25),(14,20),(8.5,16.5),(8.5,9.5),(14,5),(10,0)],
       4: [(10,25),(6,20),(14,13.5),(6,7),(10,2.5),(10,0)]}

RIFUGI = {1: dict(N=15.5, F=9, S=20.5, A=5), 2: dict(N=18, F=12, S=6, A=3.5),
          3: dict(N=18.5, F=7.5, S=3, A=22), 4: dict(N=16.5, F=10, S=4.5, A=22.5)}

def spline(P, n=24):
    Q = [P[0]] + P + [P[-1]]; out = []
    for i in range(1, len(Q)-2):
        p0, p1, p2, p3 = Q[i-1:i+3]
        for k in range(n):
            t = k/n
            out.append(tuple(.5*((2*p1[j]) + (-p0[j]+p2[j])*t + (2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t*t + (-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t**3) for j in (0, 1)))
    out.append(P[-1])
    return out

CURVE = {n: spline(v) for n, v in VIE.items()}

def xa(n, riga):
    return min(CURVE[n], key=lambda p: abs(p[1]-riga))[0]

def quota(n, riga):
    return 15*(n-1) + 15*(25-riga)/25

def d(pts):
    return 'M' + ' L'.join(f'{px(x):.1f} {py(y):.1f}' for x, y in pts)


# ---- terreno e cornice
def terreno(n):
    c = CURVE[n]; rnd = random.Random(n); o = []
    o.append('<defs><linearGradient id="vuoto" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#2c2a30"/><stop offset="1" stop-color="#050508"/></linearGradient></defs>')
    o.append(rect(0, 0, W, H, 'url(#vuoto)'))
    for k in range(46):
        y = rnd.uniform(0, 24); x = xa(n, y) + rnd.uniform(1.6, 9)
        if x < 19.3: o.append(linea([(x, y), (x+.25, y+rnd.uniform(.7, 1.8))], '#8b8577', 1.5, 'opacity=".35"'))
    o.append(f'<path d="{d(c)} L{px(0)} {py(0)} L{px(0)} {py(25)} Z" fill="#8a7a63"/>')   # parete a ovest
    for _ in range(420):
        y = rnd.uniform(.1, 24.6); lim = xa(n, y) - 1.5
        if lim > .5:
            x = rnd.uniform(0, lim)
            o.append(f'<path d="M{px(x):.0f} {py(y):.0f} l{rnd.randint(5,11)} {rnd.randint(-5,5)} l{rnd.randint(3,7)} {rnd.randint(3,8)}" fill="none" stroke="#5a4c3a" stroke-width="1.6" opacity=".55"/>')
    R = RIFUGI[n]
    # spiazzo col masso (5 quadretti dentro la parete) e fenditura (5 quadretti, stretta), poi la nicchia
    y = R['S']; x = xa(n, y)
    o.append(rect(x-7, y-1, 7, 2, '#d8bd8c', 'rx="14"'))
    y = R['F']; x = xa(n, y)
    o.append(f'<path d="M{px(x)} {py(y-.55)} L{px(x-2)} {py(y-.8)} L{px(x-3.5)} {py(y-.25)} L{px(x-5.8)} {py(y-.45)} L{px(x-5.8)} {py(y+.45)} L{px(x-3.3)} {py(y+.6)} L{px(x-2)} {py(y+.15)} L{px(x)} {py(y+.55)} Z" fill="#3d3226" stroke="{INK}" stroke-width="2.5"/>')
    y = R['N']; x = xa(n, y)
    o.append(f'<circle cx="{px(x-1.6)}" cy="{py(y)}" r="{S*1.05}" fill="#d8bd8c" stroke="{INK}" stroke-width="3"/>')
    # cengia: 2 quadretti = 3 m
    o.append(f'<path d="{d(c)}" fill="none" stroke="#6d5836" stroke-width="{2*S+5}" stroke-linejoin="round"/>')
    o.append(f'<path d="{d(c)}" fill="none" stroke="#e3c99c" stroke-width="{2*S}" stroke-linejoin="round"/>')
    for _ in range(160):
        k = rnd.randrange(len(c)); x, y = c[k]
        o.append(f'<circle cx="{px(x+rnd.uniform(-.7,.7)):.0f}" cy="{py(y+rnd.uniform(-.3,.3)):.0f}" r="{rnd.uniform(1,2.4):.1f}" fill="#8d744c" opacity=".7"/>')
    if n == 3:                                                  # canalone e ponte 3 x 6 m
        o.append(rect(0, 11, 20, 4, '#0c0b10'))
        o.append(linea([(0, 11), (20, 11)], '#000', 5) + linea([(0, 15), (20, 15)], '#000', 5))
        o.append(rect(7.5, 11, 2, 4, '#cdbfa6', f'stroke="{INK}" stroke-width="3"'))
        for k in range(1, 4): o.append(linea([(7.6, 11+k), (9.4, 11+k)], '#8d744c', 2))
    # ciglio: riga nera sul lato del vuoto
    cig = [(x+1.02, y) for x, y in c if not (n == 3 and 11 <= y <= 15)]
    if n == 3:
        a = [p for p in cig if p[1] > 15]; b = [p for p in cig if p[1] < 11]
        o.append(f'<path d="{d(a)}" fill="none" stroke="#000" stroke-width="6"/><path d="{d(b)}" fill="none" stroke="#000" stroke-width="6"/>')
    else:
        o.append(f'<path d="{d(cig)}" fill="none" stroke="#000" stroke-width="6"/>')
    # massi (spiazzo)
    y = R['S']; x = xa(n, y)
    o.append(sasso(x-6.2, y-.5))
    if n == 2:                                                   # frana
        ff = [p for p in c if 13.5 <= p[1] <= 16.5]
        o.append(f'<path d="M{px(0)} {py(12.6)} L{px(xa(2,13.5)-1)} {py(13.5)} L{px(xa(2,16.5)-1)} {py(16.5)} L{px(0)} {py(14.8)} Z" fill="#6f6456" stroke="{INK}" stroke-width="2" stroke-dasharray="4 3"/>')
        for k in range(34):
            u = rnd.random(); yy = 13 + 2.9*u + rnd.uniform(-.5,.5); xx = rnd.uniform(.3, max(.6, xa(2,yy)-1.3))
            o.append(f'<circle cx="{px(xx):.0f}" cy="{py(yy):.0f}" r="{rnd.randint(3,9)}" fill="#9a958a" stroke="{INK}"/>')
        o.append(f'<path d="{d(ff)}" fill="none" stroke="#98705a" stroke-width="{2*S}"/><path d="{d(ff)}" fill="none" stroke="#4a3a28" stroke-width="3" stroke-dasharray="7 5"/>')
        for k in range(14):
            x, y = ff[rnd.randrange(len(ff))]
            o.append(f'<circle cx="{px(x+rnd.uniform(-.6,.6)):.0f}" cy="{py(y):.0f}" r="{rnd.randint(3,7)}" fill="#6f6a60" stroke="{INK}"/>')
    # griglia sopra tutto
    for i in range(1, W): o.append(linea([(i, 0), (i, H)], '#cfc4ad', .7, 'opacity=".28"'))
    for i in range(1, H): o.append(linea([(0, i), (W, i)], '#cfc4ad', .7, 'opacity=".28"'))
    return ''.join(o)

def salita(n):
    out = ''
    c = CURVE[n]
    for i in range(14, len(c)-8, 30):
        for giro, lo, hi, nuova in ((1, 23.0, 26, 22.4), (2, 15.5, 17.6, 18.3)):
            if n == giro and lo <= c[i][1] <= hi:
                i = min(range(1, len(c)-1), key=lambda k: abs(c[k][1]-nuova))
        (ax, ay), (bx, by) = c[i-1], c[i+1]
        if n == 3 and 10.5 <= c[i][1] <= 15.5: continue
        if abs(c[i][1] - RIFUGI[n]['A']) < 1.6: continue
        out += (f'<g transform="translate({px(c[i][0]):.0f},{py(c[i][1]):.0f}) rotate({math.degrees(math.atan2(by-ay, ax-bx)):.0f})">'
                f'<path d="M-7 -8 L3 0 L-7 8" fill="none" stroke="#7a3b12" stroke-width="4" stroke-linecap="round"/></g>')
    return out

def vignetta4(n):
    o = ['<g transform="translate(22,-52)">']
    for k in range(1, 5):
        xx = (k-1)*46; att = k == n
        p = 'M' + ' L'.join(f'{xx+4+(W-x)*1.7:.1f} {3+y*1.7:.1f}' for x, y in CURVE[k][::4])
        o.append(f'<rect x="{xx}" y="0" width="42" height="48" rx="3" fill="{INK if att else CARTA}" stroke="{INK}" stroke-width="1.5"/>'
                 f'<path d="{p}" fill="none" stroke="{"#ffd35a" if att else "#8a6a45"}" stroke-width="{2.8 if att else 1.6}"/>' + testo(xx+21, 64, str(k), 15))
    o.append(testo((n-1)*46+21, -4, 'SEI QUI', 12))
    return ''.join(o) + '</g>'

def sezione(y0, n):
    """La sezione di lato: perché chi cade arriva in fondo."""
    q = f'+{15*(n-1)}/+{15*n} m'
    return (f'<g transform="translate(22,{y0})">' + testo(0, 12, 'DI LATO (guardando a nord)', 14, INK, '')
            + '<g transform="translate(172,0) scale(-1,1)">'
            + f'<path d="M0 24 L130 24 L130 62 L96 62 L96 70 L150 70 L150 80 L130 80 Q112 96 118 124 L0 124 Z" fill="#8a7a63" stroke="{INK}" stroke-width="2"/>'
            + f'<path d="M96 62 L150 62 L150 70 L96 70 Z" fill="#e3c99c" stroke="{INK}" stroke-width="2"/>'
            + f'<circle cx="123" cy="51" r="4" fill="#2a6fc9"/><path d="M123 55 L123 62" stroke="#2a6fc9" stroke-width="3"/>'
            + f'<path d="M166 66 L166 122 M160 112 L166 123 L172 112" fill="none" stroke="{ROSSO}" stroke-width="3"/>'
            + '</g>' + testo(186, 60, 'cengia 3 m, a quota ' + q, 14, INK, '')
            + testo(186, 82, 'a est la parete sale', 14, INK, '')
            + testo(186, 104, 'a ovest la roccia rientra: sotto non c’è', 14, INK, '')
            + testo(186, 124, 'niente fino alla piana (0 m)', 14, INK, '') + '</g>')


# ---- disegni del progetto, griglia 48x48
GLIFI_PROPRI = {
 'nicchia': '<rect x="4" y="6" width="40" height="36" fill="{c}"/><path d="M15 42 L15 24 Q24 12 33 24 L33 42 Z" fill="{i}"/>',
 'fenditura': '<rect x="4" y="6" width="40" height="36" fill="{c}"/><path d="M22 6 L26 16 L20 24 L29 34 L25 42" fill="none" stroke="{i}" stroke-width="3.5" stroke-linejoin="round"/>',
}

# ---- game-icons.net, CC BY 3.0: falling (sbed), wind-slap e wolf-head (Lorc)
GLIFI_GAME_ICONS = {
 'raffica': '<path fill="currentColor" d="M164.672 15.316c-4.24-.02-8.52-.008-12.848.032c356.973 34.267 149.668 296.606-133.02 225.675v29.272c208.715 52.028 406.9-83.077 335.225-186.316c74.252 54.5 10.927 228.767-217.44 261.272c80.052-17.795 151.75-58.013 188.793-112.78v-.003c-76.777 75.27-199.896 99.73-306.61 83.514v38.547l.03.003v29.983c103.604 17.95 230.47-10.83 317.05-98.192c-64.335 91.95-198.984 149.52-317.05 142.64v62.942C398.408 491.783 590.073 234.433 449.346 98c90.898 155.644-119.865 338.862-308.12 339.258C392.92 399.278 523.24 116.29 322.532 33.352c-43.685-11.26-96.104-17.76-157.86-18.036"/>',
 'caduta': '<path fill="currentColor" d="M221.313 16a23.682 23.695 0 0 0-23.688 23.688v106.406a23.682 23.695 0 0 0 2.156 9.72a23.682 23.695 0 0 0 3.157 13.81l41.75 71.626l-79 55.438l6.094-48.625a23.682 23.695 0 0 0-8.186-20.97l-66.28-81.937a23.682 23.695 0 0 0-33.314-3.5l-9.188 7.438a23.682 23.695 0 0 0-3.53 33.344l59.78 73.906l-11.25 89.937a23.682 23.695 0 0 0 12.47 23.876l37.468 53.47a23.695 23.682 1.57 0 0 2.344 2.812a23.682 23.695 0 0 0 13.594 20.062L262 491.53a23.682 23.695 0 0 0 9.97 2.22a23.682 23.695 0 0 0 23.53-2.063l87.156-60.937a23.682 23.695 0 0 0 5.844-33l-6.78-9.688a23.682 23.695 0 0 0-32.97-5.875l-72.406 50.657l-59.063-27.625l120.595-84.626a23.695 23.682 1.57 0 0 5.53-5.5a23.682 23.695 0 0 0 14.626-13.594l37.22-91.53l87.813-44.845a23.694 23.682 1.18 0 0 10.312-31.875L488 122.687a23.694 23.682 1.18 0 0-31.875-10.343l-94.688 48.375a23.694 23.682 1.18 0 0-9.843 9.436a23.682 23.695 0 0 0-8.344 10.47l-27.375 67.31l-5.22-7.436a23.682 23.695 0 0 0-3-8.844l-50.81-87.094V39.688A23.682 23.695 0 0 0 233.154 16h-11.843zM77.75 376A59.994 60 0 0 0 16 436a59.994 60 0 1 0 120 0a59.994 60 0 0 0-58.25-60"/>',
 'pattuglia': '<path fill="currentColor" d="M179.3 38.94C154.7 77.7 142.7 139.7 168.4 185.9l-16.3 9.2c-6.7-11.9-11.2-24.4-13.9-37.2c-34.5-6.3-69.42-7.5-104.98-2.1c34.07 10.1 52.77 23.7 76.68 46.7c-26.82 9.7-60.25 30.2-92.93 70.2c35.47-8.8 64.83-11.5 89.43-6.3c-36.94 22.5-64.06 56.1-88.34 114.1c35.9-17.2 64.89-18.8 102.94-18.8c-23.07 32.7-35.27 77.2-36.31 112.8c24.51-26 57.61-60.2 87.21-79c3 29.9 15 58.3 35.9 85.3c-.2-43.9 10.3-88.3 31.6-133.4c-18.8 9-32.4 18.1-49.9 29.3c6.2-27.9 12.4-55.8 18.7-83.7c-23.3 2.4-39 10-60.5 18.5c16.3-33.1 32.7-66.1 49.1-99.2l16.8 8.3l-28.4 57.4c18.4-4.4 28.7-4.1 45.7-1.3c-4.5 20.4-9 40.7-13.6 61c65.3-36.2 148.3-45.9 226.7-50c7.6-12.9 13.8-24.2 18.8-34.8l-6.3-24.4l-24.4 30.8l-7.8-27.5l-22.5 29.2l-7.5-26.1l-23.9 31.5l-7.7-28.2l-23.8 31.4l1.2-41.1l22.6-42.7l7.6 28.3l23.9-31.5l7.6 28.2l23.5-30l6.5 26.9l24.5-30.8l7.8 27.5l24.6-32c2.3-10.8 4.6-22.4 7.4-35.7c-55.5-3.7-106.3 4.8-154 9.8c-38-20.8-80.8-26.8-121.9-18.5c-13.6-29.69-27.2-59.38-40.9-89.06M325.5 158.3c-4.5 14.2-13 18.3-24.7 20.6c-16.1-4.4-28.3-15.5-34.4-30.2c20.4-3.8 42.4 3.4 59.1 9.6"/>',
}


# ---- simboli, legenda e foglio
def _d_A(key):
    return re.search(r' d="([^"]+)"', GLIFI_GAME_ICONS[key]).group(1)

def _wrapA(key):                  # disegno A (game-icons) riportato nella tessera, stesso inchiostro
    return f'<g transform="translate(4,4) scale({40/512:.5f})"><path fill="{{i}}" d="{_d_A(key)}"/></g>'

TESSERA = '<rect x="4" y="4" width="40" height="40" rx="4" fill="{c}"/>'

GLIFI_M = {
 'nicchia': GLIFI_PROPRI['nicchia'],                       # disegno del progetto
 'fenditura': GLIFI_PROPRI['fenditura'],                   # disegno del progetto
 'raffica': TESSERA + _wrapA('raffica'),              # game-icons
 'caduta': TESSERA + _wrapA('caduta'),                # game-icons
 'pattuglia': TESSERA + _wrapA('pattuglia'),          # game-icons
 'eroi': TESSERA + ''.join(f'<circle cx="{x}" cy="{y}" r="7" fill="{{i}}"/><text x="{x}" y="{y+3.5}" font-size="9" font-weight="bold" text-anchor="middle" fill="{{c}}">{l}</text>'
                          for x, y, l in ((16, 16, 'B'), (32, 16, 'H'), (16, 32, 'D'), (32, 32, 'N'))),
}

CONCETTO = {'N': 'nicchia', 'F': 'fenditura', 'S': 'spiazzo', 'A': 'appiglio'}

def glifo_m(key, fondo=INK):
    return GLIFI_M[key].replace('{c}', CARTA).replace('{i}', INK)

def disco_m(cx, cy, key, fondo=INK, r=S):
    """Icona di due quadretti: disco scuro, tessera carta col disegno inchiostro."""
    k = r*1.5/48
    return (f'<g transform="translate({cx:.1f},{cy:.1f})"><circle r="{r}" fill="{fondo}" stroke="{CARTA}" stroke-width="2"/>'
            f'<g transform="translate({-24*k:.2f},{-24*k:.2f}) scale({k:.4f})">{glifo_m(key)}</g></g>')

def pastiglia_m(x, y, key, testo_, fondo=INK):
    """Pillola della mappa (DM): stessa icona in piccolo, centrata in (x, y) px."""
    w = 40 + 11 * len(testo_)
    return (f'<g transform="translate({x-w/2:.1f},{y:.1f})"><rect x="0" y="-15" width="{w:.1f}" height="30" rx="15" fill="{fondo}" stroke="{CARTA}" stroke-width="2"/>'
            f'<g transform="translate(4,-12) scale(0.5)">{glifo_m(key)}</g>'
            f'<text x="29" y="6" font-size="17" font-weight="bold" fill="{CARTA}">{testo_}</text></g>')

def tok(x, y, lettera):
    return (f'<circle cx="{px(x+.5):.1f}" cy="{py(y+.5):.1f}" r="12" fill="#2a6fc9" stroke="{CARTA}" stroke-width="2.5"/>'
            + testo(px(x+.5), py(y+.5)+5, lettera, 14, CARTA))

def punti(n):
    """Per N, F, S, A: (centro disco, riga, punto del fenomeno). Disco sulla parete, a est del punto."""
    res = {}
    for k, r_ in RIFUGI[n].items():
        xa_ = xa(n, r_)
        xp = {'N': xa_-1.6, 'F': xa_-4.8, 'S': xa_-4.4, 'A': xa_+.95}[k]
        xc = max(1.2, xp-2.2) if k != 'A' else max(1.2, xa_-3.5)
        res[k] = (xc, r_, xp)
    return res

def etichetta(cx, cy, t, big=True):
    w = 62 if big else 50
    return (f'<rect x="{cx-w/2:.1f}" y="{cy-19:.1f}" width="{w}" height="38" rx="8" fill="{CARTA}" stroke="{INK}" stroke-width="3.5"/>'
            + f'<text x="{cx:.1f}" y="{cy+9:.1f}" font-size="26" font-weight="bold" text-anchor="middle" fill="{INK}">{t}</text>')

def sample(key):
    if key == 'massi':
        return (f'<rect x="-16" y="-15" width="32" height="30" fill="#6f6456" stroke="{INK}"/>'
                + ''.join(f'<path d="{p}" fill="#9a958a" stroke="{INK}"/>' for p in ('M-11 -9 l8 -2 l3 6 l-6 4 z', 'M3 -3 l8 1 l-1 7 l-7 -1 z', 'M-9 4 l6 1 l1 6 l-8 0 z')))
    return (f'<rect x="-16" y="-15" width="32" height="30" fill="#0c0b10" stroke="{INK}"/><rect x="-8" y="-15" width="16" height="30" fill="#cdbfa6" stroke="{INK}" stroke-width="2"/>'
            + ''.join(f'<line x1="-7" y1="{y}" x2="7" y2="{y}" stroke="#8d744c" stroke-width="2"/>' for y in (-6, 3)))

def pastiglia_t(x, y, t_, fondo=INK):
    w = 40 + 11 * len(t_)
    return (f'<g transform="translate({x-w/2:.1f},{y:.1f})"><rect x="0" y="-15" width="{w:.1f}" height="30" rx="15" fill="{fondo}" stroke="{CARTA}" stroke-width="2"/>'
            f'<text x="{w/2:.1f}" y="6" font-size="17" font-weight="bold" text-anchor="middle" fill="{CARTA}">{t_}</text></g>')

def icona_punto(xc, riga, xp, sigla=None):
    cx, cy = px(xc), py(riga)
    punta = cy
    if sigla == 'A4': cy -= 2.0*S
    if sigla and sigla[0] == 'S': cy += 1.8*S
    o = f'<path d="M{cx:.1f} {cy:.1f} L{cx-S*1.4:.1f} {punta:.1f} L{px(xp):.1f} {punta:.1f}" fill="none" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
    if sigla and sigla[0] in 'SA': o += etichetta(cx, cy, sigla)
    else: o += disco_m(cx, cy, CONCETTO[sigla[0]] if sigla else '')
    if sigla and sigla[0] not in 'SA':
        o += (f'<rect x="{cx-27:.1f}" y="{cy+S-10:.1f}" width="54" height="26" rx="10" fill="{CARTA}" stroke="{INK}" stroke-width="2.5"/>'
              + testo(cx, cy+S+10, sigla, 20, INK))
    return o

def blind_bordo():
    return (f'<rect x="{X}" y="{Y}" width="560" height="700" fill="none" stroke="{INK}" stroke-width="3"/>'
            + ''.join(testo(X+(i+.5)*S, Y-5, chr(65+i), 14) for i in range(W))
            + ''.join(testo(X-4, py(i+.5)+5, f'{i+1:02d}', 14, INK, 'text-anchor="end"') for i in range(H)))

def foglio_m(n, dm):
    o = [terreno(n), salita(n)]
    for k, (xc, riga, xp) in punti(n).items():
        o.append(icona_punto(xc, riga, xp, f'{k}{n}'))
    if n == 1:
        o.append(tok(9, 23, 'B') + tok(10, 23, 'H') + tok(9, 24, 'D') + tok(10, 24, 'N'))
    o.append(porta(px(xa(n, 24)-2.3), py(24), 'PARTITE QUI' if n == 1 else f'DAL {n-1}'))
    o.append(porta(px(xa(n, 1)-2.3), py(1), f'AL {n+1}' if n < 4 else 'TORRIONE'))
    if n == 4:
        o.append(linea([(6.6, 7.2), (3.0, 7.5)], INK, 3))
        o.append(disco_m(px(3.0), py(7.5), 'pattuglia'))
    for riga in (21.5, {2: 15, 3: 9}.get(n, 12.5), 2.5):
        x = min(17.2, max(max(xa(n, riga-.6), xa(n, riga), xa(n, riga+.6)) + 4.4, 14.5))
        h = 3*round(quota(n, riga)/3)
        o.append(pastiglia_m(px(x), py(riga), 'caduta', f'{h} m: {h//3}d6', ROSSO) if dm and h else
                 f'<rect x="{px(x)-26}" y="{py(riga)-11}" width="52" height="22" rx="4" fill="{CARTA}" stroke="{INK}"/>' + testo(px(x), py(riga)-13, 'quota', 13, CARTA) + testo(px(x), py(riga)+5, f'+{h} m', 14))
    if n == 3:
        o.append(pastiglia_m(px(15.3), py(13), 'caduta', '36 m: 12d6', ROSSO) if dm else testo(px(14.5), py(13.2), 'CANALONE', 17, CARTA))
        if dm: o.append(badge(px(3.6), py(13), 'equilibrio', 'Equilibrio 12'))
    if dm:
        o.append(f'<path d="{d(CURVE[n])}" fill="none" stroke="{ROSSO}" stroke-width="3.5" stroke-dasharray="9 7"/>')
        if n == 2: o.append(pastiglia_t(px(16.1), py(18.6), 'massi sul tratto'))
        if n == 4:
            for c in (15, 17, 19):
                o.append(f'<g transform="translate({px(c-.5)},{py(4.3)})"><path d="M0 0 L0 62 M-9 48 L0 63 L9 48" fill="none" stroke="#f8fbff" stroke-width="6" stroke-linecap="round"/></g>')
            o.append(pastiglia_m(px(16.5), py(7.5), 'raffica', 'Forza 15'))
            cx, cy = xa(4, 5), 5
            o.append(f'<clipPath id="campo"><rect x="{X}" y="{Y}" width="560" height="700"/></clipPath><g clip-path="url(#campo)"><circle cx="{px(cx)}" cy="{py(cy)}" r="{6*S}" fill="{ROSSO}" fill-opacity=".10" stroke="{ROSSO}" stroke-width="3" stroke-dasharray="8 6"/></g>')
            for yy in (4.2, 5.4, 6.6): o.append(worg(xa(4, yy)-.5, yy-.5))
            o.append(testo(px(xa(4, 5.4)+4.2), py(4.6), 'partono', 15, CARTA) + testo(px(xa(4, 5.4)+4.2), py(5.3), 'da qui', 15, CARTA))
    o = [f'<clipPath id="quadro"><rect x="{X}" y="{Y}" width="560" height="700"/></clipPath><g clip-path="url(#quadro)">'] + o + ['</g>']
    bordo = (blind_bordo()
             + testo(326, -16, 'NORD', 20) + testo(326, 766, 'SUD', 20)
             + f'<g transform="translate(590,-34)"><path d="M0 -30 L9 10 L0 3 L-9 10 Z" fill="{ROSSO}" stroke="{INK}"/>' + testo(0, 30, 'N', 17) + '</g>'
             + ''.join(f'<rect x="{46+28*k}" y="774" width="28" height="8" fill="{INK if k % 2 == 0 else CARTA}" stroke="{INK}"/>' for k in range(5))
             + testo(194, 783, '7,5 m (5 quadretti)', 13, INK, ''))
    q = lambda f, extra='': f'<rect x="-15" y="-15" width="30" height="30" fill="{f}" stroke="{INK}"/>{extra}'
    tondo = lambda key, f=INK: f'<g transform="translate(0,0)">{disco_m(0, 0, key, f)}</g>'
    voci = [(q('#e3c99c'), 'Cengia di 3 m:|l’unica strada'),
            (q('#8a7a63', '<path d="M-9 -4 l8 -3 l5 6 M-7 8 l9 -4 l6 5" fill="none" stroke="#3f3428" stroke-width="2"/>'), 'A est: parete'),
            (q('#17120d', '<path d="M-8 -15 L-8 15" stroke="#000" stroke-width="5"/>'), 'A ovest, oltre la riga nera:|il vuoto fino in fondo'),
            (tondo('nicchia'), f'N{n} · nicchia: ci si nasconde'),
            (tondo('fenditura'), f'F{n} · fenditura: dal fondo|non vi vedono'),
            (etichetta(0, 0, f'S{n}', False), f'S{n} · spiazzo: riparo|dietro il masso'),
            (etichetta(0, 0, f'A{n}', False), f'A{n} · appiglio: ci si cala|appesi sotto il ciglio')]
    if n == 1: voci.append((tondo('eroi'), 'I vostri 4 eroi' if not dm else 'I 4 pregen'))
    if n == 2: voci.append((sample('massi'), 'Ghiaione sulla parete:|i sassi cadono sotto'))
    if n == 3: voci.append((sample('ponte'), 'Ponte 3 × 6 m sul canalone:|lastra sopra il vuoto'))
    if not dm: voci.append((f'<rect x="-26" y="-11" width="52" height="22" rx="4" fill="{CARTA}" stroke="{INK}"/>' + testo(0, 5, '+6 m', 13), 'Quota del sentiero|sopra la piana'))
    if dm:
        voci.append((tondo('caduta', ROSSO), 'Chi cade qui: metri e dadi'))
        voci.append((f'<path d="M-15 0 L15 0" stroke="{ROSSO}" stroke-width="4" stroke-dasharray="7 5"/>', 'Giro della pattuglia:|parte dalla cima'))
        voci.append((tondo('pattuglia', ROSSO), 'Pattuglia: 3 goblin su worg'))
        if n == 4: voci.append((tondo('raffica', ROSSO), 'Raffica: vento da nord|forza indicata nella pillola'))
        voci.append((f'<circle r="14" fill="{ROSSO}" fill-opacity=".15" stroke="{ROSSO}" stroke-width="2" stroke-dasharray="4 3"/>', 'Fiuto 9 m; vento da nord:|worg più su 4,5, più giù 18'))
    voci.append(('<path d="M-6 8 L0 -6 L6 8" fill="none" stroke="#7a3b12" stroke-width="4" stroke-linecap="round"/>', 'Si sale da questa parte'))
    L, y0 = [], 797
    righe = (len(voci)+1)//2
    alt = 30 + righe*64 + (254 if dm else 0)
    L.append(f'<rect x="0" y="{y0}" width="652" height="{alt}" fill="{CARTA}"/><line x1="20" y1="{y0+4}" x2="632" y2="{y0+4}" stroke="{INK}" stroke-width="2"/>')
    for k, (dis, t) in enumerate(voci):
        x, y = 22 + (k % 2)*318, y0 + 36 + (k//2)*64
        L.append(f'<g transform="translate({x+26},{y})">{dis}</g>' + ''.join(
            f'<text x="{x+66}" y="{y+1+17*a+(5 if "|" not in t else -1)}" font-size="15" fill="{INK}">{r}</text>' for a, r in enumerate(t.split('|'))))
    if dm:
        pericolo = {1: 'Il worg spinge: Forza contrapposta, +3 (in carica +5); chi è sul bordo esce.',
                    2: 'Massi: Riflessi 15; se fallite, 3d6 e spinti (presa 20).',
                    3: 'Ponte di corsa: Equilibrio 12, di 5 o più si scivola.',
                    4: 'Raffica: Forza 15; di 5 o più, oltre il ciglio: Riflessi 20.'}[n]
        for k, (t, peso) in enumerate(((pericolo, 'bold'), ('Per afferrarsi al ciglio: Riflessi 15 (scivolati), 20 (spinti o colpiti).', ''),
                                       ('Risalire: Scalare 15 a round; 5 se un compagno tiene (Forza 10).', ''))):
            L.append(testo(22, y0 + 40 + righe*64 + 22*k, t, 15, ROSSO if peso else INK, ''))
        if n == 4: L.append(testo(22, y0 + 40 + righe*64 + 66, 'Al preavviso chi si aggrappa alla parete non tira.', 15, ROSSO, ''))
        L.append(sezione(y0 + 128 + righe*64, n))
    Htot = 129 + y0 + alt
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="652" height="{Htot}" viewBox="0 -129 652 {Htot}" font-family="\'EB Garamond\', Georgia, \'DejaVu Serif\', serif">'
           f'<rect x="0" y="-129" width="652" height="{Htot}" fill="#efe4c9"/>'
           + testo(22, -80, f'LA SALITA · FOGLIO {n} DI 4 · da +{15*(n-1)} a +{15*n} m', 19, INK, '')
           + ''.join(o) + bordo + vignetta4(n) + ''.join(L) + '</svg>')
    return svg


def striscia_credito():
    """La fascia del credito: un SVG a parte, messo sotto il foglio senza ridisegnarlo.

    Allungare il viewBox del foglio cambierebbe il ricampionamento di tutta l'immagine.
    """
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="652" height="{ALTEZZA_CREDITO}" viewBox="0 0 652 {ALTEZZA_CREDITO}" '
            'font-family="\'EB Garamond\', Georgia, \'DejaVu Serif\', serif">'
            f'<rect width="652" height="{ALTEZZA_CREDITO}" fill="{CARTA}"/>'
            f'<text x="326" y="12" font-size="11" text-anchor="middle" fill="{INK}">{CREDITO}</text></svg>')


def fogli():
    """(nome senza estensione, SVG) per gli otto fogli, senza la fascia del credito."""
    for n in (1, 2, 3, 4):
        for dm in (False, True):
            yield f'foglio{n}-{"dm" if dm else "giocatori"}', foglio_m(n, dm)


def main(argv=None) -> int:
    argparse.ArgumentParser(description=__doc__.split("\n")[1]).parse_args(argv)
    node = shutil.which("node")
    if not node:
        print("ERRORE: manca node (serve anche il pacchetto playwright)", file=sys.stderr)
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        striscia = Path(tmp) / "credito.svg"
        striscia.write_text(striscia_credito(), encoding="utf-8")
        files = [str(striscia)]
        for nome, svg in fogli():
            f = Path(tmp) / f"{nome}.svg"
            f.write_text(svg, encoding="utf-8")
            files.append(str(f))
        esito = subprocess.run([node, str(RASTER), str(USCITA), *files])
    if esito.returncode:
        print("ERRORE: rasterizzazione fallita (playwright e Chromium installati?)", file=sys.stderr)
        return 1
    print(f"ok: 8 PNG in {USCITA.relative_to(RADICE)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
