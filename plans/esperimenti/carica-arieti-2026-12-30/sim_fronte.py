#!/usr/bin/env python3
"""Il fronte dopo l'urto della carica di Hammerfist (ARC08-01, «Scheda del fronte»).

Regole di ARC08-02 §4: 1d20 + AU contro DU, 1 PFU; 2 se si supera di 5, 3 di 10.
Il morale si somma ad AU e DU. Due reparti di nani d'élite (§6: AU 9, DU 20,
12 PFU) contro N reparti di hobgoblin guerrieri (§5: AU 5, DU 17, 11 PFU,
morale +1). Primo round: +2 di carica ai nani. Un reparto nanico a 5 PFU o meno
è in rotta: non attacca e ha −2 alla DU (regola di casa). Senza ali né PG.
"""
import random

def danni(tot, du):
    s = tot - du
    return 0 if s < 0 else 3 if s >= 10 else 2 if s >= 5 else 1

def prova(n, morale, chiamata, rng):
    nani = [12, 12]
    orda = [11] * n
    for r in range(4):
        ko = [0, 0]
        ferite = [0] * len(orda)
        for i, pf in enumerate(nani):
            if pf <= 5 or not orda:
                continue
            m = 5 if chiamata else morale
            j = min(range(len(orda)), key=lambda k: orda[k] - ferite[k])
            ferite[j] += danni(rng.randint(1, 20) + 9 + m + (2 if r == 0 else 0), 17 + 1)
        for j, pf in enumerate(orda):
            i = j % 2
            if nani[i] <= 0:
                i = 1 - i
            du = 20 + morale - (2 if nani[i] <= 5 else 0)
            ko[i] += danni(rng.randint(1, 20) + 5 + 1, du)
        orda = [pf - f for pf, f in zip(orda, ferite) if pf - f > 0]
        nani = [max(0, pf - k) for pf, k in zip(nani, ko)]
    return all(pf >= 6 for pf in nani)

def percento(n, morale, chiamata=False, prove=20000):
    rng = random.Random(1)
    return 100 * sum(prova(n, morale, chiamata, rng) for _ in range(prove)) / prove

if __name__ == "__main__":
    print("morale | Chiamata | 3 reparti | 4 reparti | 6 reparti")
    for m, c in ((5, False), (4, False), (2, False), (2, True), (0, False), (0, True)):
        print(f"{m:+d} | {'sì' if c else 'no'} | " + " | ".join(f"{percento(n, m, c):.1f}" for n in (3, 4, 6)))
