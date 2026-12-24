#!/usr/bin/env python3
"""Il duello col capitano della battaglia media (ARC08-08, ARC08-09): chi lo vince, da solo e in coppia.

Viene da ../scontri-epici-pregen-2026-11-25/simula_scontri_epici.py: iniziativa,
pf e CA degli eroi, tiro per colpire, Riflessi con l'1 e il 20 naturali. Qui si
aggiunge quello che al tavolo si vede: i quadretti. Regole di prova del foglio
dei giocatori:

- quattro giri, distanza di partenza 14 quadretti, una diagonale vale uno;
- danni fissi (la media, arrotondata in giu'), niente critici;
- a un quadretto di distanza dal bersaglio si fanno tutti gli attacchi; entro il
  movimento uno; entro il doppio la carica, uno con +2; piu' lontano si corre;
- finche' il capitano non si e' mosso sta dietro il carro: 25 contro le frecce;
- Harbek ha gia' addosso il potere divino; Yrsa non usa la Sfida;
- si vince abbattendolo o mandandolo via con Suggestione entro il quarto giro.

Il capitano e' Bestiario/mostri/teschio-nero-commander-cr10.md, senza nome e
senza fazione, gia' in ira (+4 For e Cos, +2 Volonta', -2 CA). Va sempre
dall'eroe piu' vicino. Gli eroi fanno sempre la cosa ovvia: Harbek i due
incantesimi e poi il martello, Nala le due Suggestioni e poi lo stocco.

Uso: python3 duello_capitano.py [--n 20000]
"""
import argparse
import importlib.util
import itertools
import random
from pathlib import Path

VECCHIO = Path(__file__).resolve().parents[1] / "scontri-epici-pregen-2026-11-25" / "simula_scontri_epici.py"
_spec = importlib.util.spec_from_file_location("simula_scontri_epici", VECCHIO)
epici = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(epici)

EROI = ("Yrsa", "Harbek", "Dara", "Nala")
PF = {n: epici.EROI[n]["pf"] + (12 if n == "Harbek" else 0) for n in EROI}  # potere divino: +12 pf
CA = {n: epici.EROI[n]["ca"] for n in EROI}
INIZ = {n: epici.EROI[n]["iniz"] for n in EROI}
PASSI = dict(Yrsa=6, Harbek=4, Dara=4, Nala=4)  # quadretti da 1,5 m (ARC08-15)
MISCHIA = dict(Yrsa=((23, 18, 13), 15), Harbek=((20, 15, 10), 12), Nala=((14, 9), 6))
CAPITANO = dict(ca=21, carro=25, pf=115, attacchi=(19, 14), danni=18, passi=4, iniz=1, rifl=4, vol=7)
CFG = dict(giri=4, distanza=14, suggestioni=2, incantesimi=2, sfida=False, fugge_a_meta=False)


class Duello:
    def __init__(self, nomi, rng, **cfg):
        self.c = dict(CFG, **cfg)
        self.r, self.nomi = rng, nomi
        self.pf = {n: PF[n] for n in nomi}
        self.pos = {n: 0 for n in nomi}
        self.cap = self.c["distanza"]
        self.vita = CAPITANO["pf"]
        self.mosso = self.via = False
        self.sug, self.inc = self.c["suggestioni"], self.c["incantesimi"]

    def d20(self):
        return self.r.randint(1, 20)

    def colpisce(self, bonus, ca):
        t = self.d20()
        return t == 20 or (t > 1 and t + bonus >= ca)

    def salva(self, bonus, cd):
        t = self.d20()
        return t == 20 or (t > 1 and t + bonus >= cd)

    @staticmethod
    def avanza(dist, passi, attacchi):
        """Quadretti fatti e attacchi: il passo, il movimento, la carica, la corsa."""
        if dist <= 2:
            return dist - 1, attacchi
        if dist <= passi + 1:
            return dist - 1, attacchi[:1]
        if dist <= 2 * passi + 1:
            return dist - 1, (attacchi[0] + 2,)
        return 2 * passi, ()

    def turno_capitano(self):
        vivi = [n for n in self.nomi if self.pf[n] > 0]
        n = min(vivi, key=lambda k: (abs(self.cap - self.pos[k]), self.pf[k]))
        verso = 1 if self.cap > self.pos[n] else -1
        fatti, att = self.avanza(abs(self.cap - self.pos[n]), CAPITANO["passi"], CAPITANO["attacchi"])
        self.cap -= verso * fatti
        self.mosso = True
        for b in att:
            if self.pf[n] > 0 and self.colpisce(b, CA[n]):
                self.pf[n] -= CAPITANO["danni"]

    def turno_eroe(self, n):
        dist = abs(self.cap - self.pos[n])
        verso = 1 if self.cap > self.pos[n] else -1
        if n == "Dara":
            if dist == 1:  # il passo indietro
                self.pos[n] -= verso
                dist = 2
            k = 1 if dist <= 6 else 0
            for b in (18, 18, 13, 8):
                if self.colpisce(b + k, CAPITANO["ca"] if self.mosso else CAPITANO["carro"]):
                    self.vita -= 10 + k
            return
        if n == "Harbek" and self.inc:
            self.inc -= 1
            primo = self.inc == self.c["incantesimi"] - 1
            if primo:  # colpo infuocato: chi riesce dimezza
                self.vita -= 21 if self.salva(CAPITANO["rifl"], 21) else 42
            elif not self.salva(CAPITANO["rifl"], 22):  # barriera di lame: chi riesce la schiva
                self.vita -= 42
            return
        if n == "Nala" and self.sug:
            if dist > 9:
                k = min(PASSI[n], dist - 9)
                self.pos[n] += verso * k
                dist -= k
            elif dist == 1:
                self.pos[n] -= verso
            if dist <= 9:
                self.sug -= 1
                self.via = not self.salva(CAPITANO["vol"], 16)
            return
        att, danni = MISCHIA[n]
        fatti, att = self.avanza(dist, PASSI[n], att)
        self.pos[n] += verso * fatti
        for b in att:
            if self.colpisce(b, CAPITANO["ca"]):
                self.vita -= danni + (18 if n == "Yrsa" and self.c["sfida"] else 0)

    def gioca(self):
        """(vinto, giri giocati, eroi a terra)."""
        ordine = sorted([(self.d20() + INIZ[n], self.r.random(), n) for n in self.nomi]
                        + [(self.d20() + CAPITANO["iniz"], self.r.random(), None)], reverse=True)
        fine = CAPITANO["pf"] / 2 if self.c["fugge_a_meta"] else 0
        for giro in range(1, self.c["giri"] + 1):
            for _, _, n in ordine:
                if n is None:
                    self.turno_capitano()
                elif self.pf[n] > 0:
                    self.turno_eroe(n)
                giu = sum(p <= 0 for p in self.pf.values())
                if self.via or self.vita <= fine:
                    return True, giro, giu
                if giu == len(self.nomi):
                    return False, giro, giu
        return False, self.c["giri"], sum(p <= 0 for p in self.pf.values())


def misura(nomi, n=20000, seme=1372, **cfg):
    rng = random.Random(f"{seme}{nomi}")
    e = [Duello(nomi, rng, **cfg).gioca() for _ in range(n)]
    return dict(vinti=round(100 * sum(x[0] for x in e) / n), giri=round(sum(x[1] for x in e) / n, 1),
                a_terra=round(100 * sum(x[2] > 0 for x in e) / n))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20000)
    n = ap.parse_args().n
    squadre = [(x,) for x in EROI] + list(itertools.combinations(EROI, 2))
    for titolo, cfg in (("le regole del foglio", {}), ("tre giri", dict(giri=3)), ("cinque giri", dict(giri=5)),
                        ("distanza 9", dict(distanza=9)), ("distanza 18", dict(distanza=18)),
                        ("una Suggestione, un incantesimo", dict(suggestioni=1, incantesimi=1)),
                        ("con la Sfida di Yrsa", dict(sfida=True)),
                        ("fugge a meta' pf, come nel libretto", dict(fugge_a_meta=True))):
        print(f"\n{titolo}: vinti %, giri medi, almeno un eroe a terra %")
        for s in squadre:
            m = misura(s, n, **cfg)
            print(f"  {'+'.join(s):14} {m['vinti']:3} {m['giri']:4} {m['a_terra']:3}")


if __name__ == "__main__":
    main()
