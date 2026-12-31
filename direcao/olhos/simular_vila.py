# Regras da primeira vila, em papel. Estado: quem está na praça olhando, crença de cada um, objetos.
from collections import deque
P=('ferreiro','crianca','viuva','guarda')
V=dict(ferreiro='ladra',crianca='heroina',viuva='filha',guarda='ninguem')
# estado: local (junto) de cada pessoa ao portão, crença 0..2, tem_chave, dentro, vizinhos sabem do roubo
ini=(frozenset(['guarda']),(1,1,1,1),False,False,0)
def acoes(s):
    perto,c,chave,dentro,boato=s
    c=dict(zip(P,c)); T=lambda d:tuple(max(0,min(2,d[p])) for p in P)
    pod=lambda p:p in perto and c[p]>0
    out=[]
    def ad(n,perto=perto,d=c,ch=chave,de=dentro,b=boato):
        d=dict(d)
        if de and b==1: d['viuva']-=1;b=2
        out.append((n,(frozenset(perto),T(d),ch,de,b)))
    # trazer gente
    if 'ferreiro' not in perto:   # furtar o martelo faz ele correr atrás
        d=dict(c); d['ferreiro']+=1
        if 'crianca' in perto: d['crianca']=0
        ad('furtar o martelo, ferreiro corre atrás',perto|{'ferreiro'},d,b=max(boato,1))
    if 'crianca' not in perto and c['crianca']>0: ad('chamar a criança',perto|{'crianca'})
    if 'crianca' in perto: ad('mandar a criança para casa',perto-{'crianca'})
    if boato!=1 and c['viuva']==1:
        d=dict(c); d['viuva']=2; ad('jantar com a viúva',d=d)
    if boato==1:
        d=dict(c); d['viuva']-=1; ad('noite: o boato chega à viúva',d=d,b=2)
    if c['viuva']==2 and not chave: ad('viúva entrega a chave do portão',ch=True)
    if c['crianca']==1:
        d=dict(c); d['crianca']=2; ad('tirar o gato do poço diante da criança',d=d)
    # distrair o guarda: só quem é ninguém passa por ele
    livre=pod('guarda')
    if chave and livre: ad('ENTRAR: chave, sem o guarda notar',de=True)
    if pod('ferreiro') and livre:
        d=dict(c)
        if 'crianca' in perto: d['crianca']=0
        ad('ENTRAR: abrir a fechadura como ladra',d=d,de=True)
    if 'crianca' in perto and c['crianca']==2:
        d=dict(c); d['guarda']=0; ad('ENTRAR: arrombar o portão como heroína',d=d,de=True)
    return out
q=deque([(ini,())]);vis={ini:0};fins={}
while q:
    s,c=q.popleft()
    if s[3]:
        m=[x for x in c if x.startswith('ENTRAR')][0]; fins.setdefault((m,s[1]),c); continue
    for n,t in acoes(s):
        if t not in vis: vis[t]=len(c)+1;q.append((t,c+(n,)))
print(len({b for m,b in fins}),'finais de crença;',{m for m,b in fins});print(len(vis),'estados')
for (m,b),c in fins.items(): print(dict(zip(P,b)),'\n  ',' > '.join(c))
# beco sem saída?
def alc(s,seen=None):
    f=[s];seen={s}
    while f:
        x=f.pop()
        if x[3]:return True
        for _,t in acoes(x):
            if t not in seen: seen.add(t);f.append(t)
    return False
print('becos:',[s for s in vis if not alc(s)])
