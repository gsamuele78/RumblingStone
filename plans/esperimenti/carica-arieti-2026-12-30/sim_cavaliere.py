import random
def run(ca, x, shaken=True, buio=False, fuoco=0, cd=21, dice=15, n=40000, seed=1):
    r=random.Random(seed); dead=0
    for _ in range(n):
        hp=104
        if fuoco:
            d=sum(r.randint(1,6) for _ in range(dice))
            if r.randint(1,20)+6>=cd: d//=2
            hp-=d
        for rd in range(5):
            for b in (17,17,12,7):
                if shaken: b-=2
                if buio and r.random()<0.2: continue
                t=r.randint(1,20)
                if t==1 or (t!=20 and t+b<ca): continue
                d=r.randint(1,8)+x
                if t==20:
                    c=r.randint(1,20)
                    if c+b>=ca: d+=2*x+r.randint(1,8)+r.randint(1,8)
                hp-=d
        dead+=hp<=0
    return 100*dead/n

# DEF-2 Scena 6, «Oppure il cavaliere»: Dara scossa, cinque round prima della carica.
# Arco 1d8+6 (ricavato: con CA 23 ridà i 53 e 24 su 100 del testo), colpo infuocato 12d6, CD 21.
if __name__ == "__main__":
    for ca in (23, 21):
        print(ca, [round(run(ca, 6, buio=b, fuoco=f, dice=12)) for f in (0, 1) for b in (False, True)])
