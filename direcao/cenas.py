from iso import *
def grama(s): return s.tom('#86a05a','#4f7050',1)
def terra(s):
    c=s.tom('#6b5148','#2c2436',1)
    def f(p,u,v): return c(p,u,v)*np.clip(1.05+.16*p[...,2],.45,1.1)[...,None]
    return f
def lajes(s,k=2):
    c=s.tom('#b3a294','#857a82',1)
    def f(p,u,v):
        b=c(p,u,v); r=np.floor(p[...,1]*k); j=(np.mod(p[...,1]*k,1)<.1)|(np.mod(p[...,0]*k+.5*np.mod(r,2),1)<.1); return b*np.where(j,.66,1.)[...,None]*(.9+.2*s.ruido(np.floor(p[...,0]*k+.5*np.mod(r,2))*.7,r*.9,2))[...,None]
    return f
def tufos(s,n,ok,seed=2):
    r=random.Random(seed)
    for _ in range(n):
        x,y=r.uniform(0,16),r.uniform(0,16); z=ok(x,y)
        if z is None: continue
        X,Y=[int(v) for v in s.tela(x,y,z)]
        for k in range(r.randint(2,4)):
            a,b=X+k-1,Y-r.randint(0,3)
            if 0<=a<W and 0<=b<H and abs(s.pos[min(H-1,max(0,Y)),a][2]-z)<.1 and s.z[b,a]<=x+y+z+1: s.cor[b,a]=hx(r.choice(('#a7bd68','#c9c873','#6f9458','#e8b45e' if r.random()<.3 else '#8fae60')))
def vila():
    s=Cena(232,38,3); g,t,l=grama(s),terra(s),lajes(s); alt={}
    r=random.Random(5)
    for x in range(15):
        for y in range(13):
            z=0
            if x<5: z=1
            if x<5 and y<4: z=1.75
            if y>10: z=-.75
            if x>=12 and y<5: z=.5
            borda=(x==14 and r.random()<.5)or(y==12 and r.random()<.45)
            if borda: continue
            alt[x,y]=z
    cam=lambda x,y:(5<=x<=11 and 4<=y<=8)or(y in(6,7))or(x in(8,)and y>8)or(x==8 and y<4)
    rio=lambda x,y:x in(12,13) and y>=5
    for (x,y),z in alt.items():
        base=-3.5
        if rio(x,y):
            z=-.45 if y<=10 else -1.1
            def agua(p,u,v): w=np.sin(p[...,1]*9+np.sin(p[...,0]*5)*1.4)>.72; return np.where(w[...,None],hx('#ffd6a8'),hx('#4f8a9a')*(.85+.3*s.ruido(p[...,0],p[...,1],1))[...,None])
            if y in(6,7) and x in(12,13):
                s.bloco(x,y,base,1,1,z,agua,t); 
                s.bloco(x,y,-.12,1,1,.06,lambda p,u,v:s.tom('#a87850','#7a5444')(p,u,v)*np.where(np.mod(p[...,0]*5,1)<.14,.55,1)[...,None],'#5a3c3a')
            else: s.bloco(x,y,base,1,1,z,agua,t)
            alt[x,y]=None; continue
        s.bloco(x,y,base,1,1,z,l if cam(x,y) else g,t)
        if not cam(x,y): # beirada de capim
            s.face((x,y+1.01,z-.16),(1,0,0),(0,0,.16),s.tom('#7d9a55','#55734c'),(0,1,0),corte=lambda u,v:v>.3+.5*np.sin(u*17+x)**2); s.face((x+1.01,y,z-.16),(0,1,0),(0,0,.16),s.tom('#7d9a55','#55734c'),(1,0,0),corte=lambda u,v:v>.3+.5*np.sin(u*15+y)**2)
    for k in range(4): s.bloco(5+k*.3,6,0,.3,2,1-.25*(k+1)+.0,l,l)
    for k in range(3): s.bloco(8,11+k*.0,-.75,.001,.001,-.7,l,l)
    s.casa(1,.6,1.75,3,2.4,1.5); s.casa(8.9,.7,0,2.8,2.5,1.7,parede=('#9a8a8c','#6a5f70'),telha=('#5f6f8a','#3c4664')); s.casa(1.2,8.1,1,2.6,2.2,1.35,telha=('#c07a4a','#8a4c40'))
    # sino caído no meio da praça
    s.bloco(7.4,5.4,0,1.2,1.2,.22,l,l); s.lampiao(5.6,4.3,0); s.lampiao(10.6,8.3,0); s.lampiao(4.6,5.4,1); s.lampiao(11.5,5.5,0); s.lampiao(7.4,9.6,0)
    s.arvore(6.4,1.4,0,3.2,1,seed=3); s.arvore(.6,5,1,3,1,seed=8); s.arvore(12.9,2,.5,3.4,1.1,('#c9704a','#6a3f46'),seed=6); s.arvore(3.6,11.5,-.75,2.6,.9,seed=12); s.arvore(5.6,11.6,-.75,2.6,.9,('#c9704a','#6a3f46'),seed=15)
    # caixas, cerca
    for x,y,z in((4.2,3.3,1.75),(8.4,3.3,0),(11.9,3.4,0)): s.bloco(x,y,z,.45,.45,z+.42,s.tom('#b0835c','#8a6048'),s.tom('#94694c','#6c4a42'))
    tufos(s,900,lambda x,y:(alt.get((int(x),int(y))) if not cam(int(x),int(y)) else None))
    s.figura(fig(('pimenta','para')),8.8,6.9,0); s.figura(fig(('grumo','para')),7.0,7.9,0); s.figura(fig(('traca','para')),9.8,5.6,0,vira=True); s.figura(fig(('ossinho','para')),9.1,8.1,0)
    return s.ilumina(fundo=fundo(-26))
def sineiro():
    n=112;q=Quadro(n,n);x=56;y=106
    q.put(q.mask(lambda d:[d.line([(x+k*13,y-20),(x+k*16,y)],fill=255,width=11) for k in(-1,1)]),'#2c2438')
    m=q.mask(lambda d:(d.polygon(spline([(x-26,y-12),(x-33,y-42),(x-20,y-66),(x+4,y-72),(x+27,y-62),(x+33,y-34),(x+25,y-10),(x-26,y-12)]),fill=255))); m=pelos(q,m,260,3,7); P.PE=y; vulto(q,m,'#6d5c7c','#2b2540',y-72,3)
    r=random.Random(3)
    for _ in range(70):
        a,b=r.randint(x-28,x+28),r.randint(y-64,y-14); q.sobre(q.mask(lambda d:d.line([(a,b),(a-2,b+r.randint(4,8))],fill=255)),r.choice(('#8a7490','#3a3150','#54476a')),.8)
    for k,mx in((-1,x-30),(1,x+30)):
        b=q.mask(lambda d:d.line(spline([(mx,y-52),(mx+k*13,y-34),(mx+k*9,y-8)]),fill=255,width=10)); vulto(q,pelos(q,b,60,7,5),'#75648a','#3a3050',y-56,5)
    # sino no lugar da cabeça
    s=q.mask(lambda d:(d.polygon(spline([(x-9,y-96),(x-16,y-84),(x-19,y-66),(x-27,y-56),(x+27,y-56),(x+19,y-66),(x+16,y-84),(x+9,y-96),(x-9,y-96)]),fill=255),d.rectangle([x-4,y-101,x+4,y-95],fill=255))); q.put(s,q.grad([(0,'#f0c070'),(.5,'#a8703f'),(1,'#5a3a3a')],(q.x-x+26)/54+(q.noise(2,4,9)-.5)*.35,8)); q.put(q.borda(s,1,1),'#fff0c0'); q.sobre(q.mask(lambda d:(d.line([(x-20,y-65),(x+20,y-65)],fill=255),d.line([(x-15,y-86),(x+15,y-86)],fill=255))),'#5a3a3a',.7)
    q.sobre(q.mask(lambda d:d.line([(x+6,y-95),(x+3,y-86),(x+9,y-78),(x+5,y-68)],fill=255)),'#3a2430')
    q.put(q.mask(lambda d:(d.ellipse([x-12,y-61,x-7,y-57],fill=255),d.ellipse([x+7,y-61,x+12,y-57],fill=255))),'#bfe8ff')
    P.PE=60; return np.dstack([np.clip(q.c,0,255),np.where(q.a>.5,255,0)])
def confronto():
    s=Cena(240,52,9); g,t,l=grama(s),terra(s),lajes(s,1); r=random.Random(2); alt={}
    for x in range(-1,13):
        for y in range(-1,12):
            praca=1<=x<=9 and 1<=y<=8; z=0 if praca else (.75 if x<1 or y<1 else -.25)
            if (x in(-1,12) or y in(-1,11)) and r.random()<.5 and x>2 and y>2: continue
            alt[x,y]=z; s.bloco(x,y,-3.5,1,1,z,l if praca and r.random()<.93 else g,t)
    casas={'r':[(4,4),(5,4),(6,4),(4,5),(5,5),(6,5),(5,6),(6,6),(4,6),(4,7)],'a':[(7,6),(8,6),(8,7),(7,7),(6,7),(7,5),(8,5),(6,8),(7,8)]}
    s2=[]
    def marca(x,y,c,op):
        s.face((x+.05,y+.05,.012),(.9,0,0),(0,.9,0),c,(0,0,1),op=op); s2.append((x,y,c))
    for x,y in casas['r']: marca(x,y,'#ff3a30',.72)
    for x,y in casas['a']: marca(x,y,'#6ad4ff',.6)
    for x,y,h in((1,1,2.6),(9,1,2.2),(1,8,1.3),(3.4,.2,3.0),(.2,4,2.4)): s.bloco(x+.15,y+.15,0,.7,.7,h,l,s.tom('#a39488','#6a6072'))
    s.bloco(3.3,.3,3,.8,.7,3.35,l,l); s.lampiao(9.6,3.3,0); s.lampiao(2,8.7,0); s.lampiao(1.5,2.7,0); s.arvore(.1,.3,.75,3.4,1.1,('#c9704a','#6a3f46'),seed=6); s.arvore(10.7,.4,.75,3,1,seed=3); s.arvore(-.3,9,.75,2.8,1,seed=9); s.arvore(4.2,10.6,-.25,2.2,.9,seed=14)
    tufos(s,700,lambda x,y:(alt.get((int(x),int(y))) if not(1<=int(x)<=9 and 1<=int(y)<=8) else None))
    s.figura(sineiro(),3.6,3.6,0,sombra=1.0); s.figura(fig(('pimenta','para'),2),7.5,7.5,0,vira=True); s.figura(fig(('grumo','acao'),1),4.5,7.5,0,vira=False); s.figura(fig(('traca','acao'),1),8.5,3.5,0,vira=True); s.figura(fig(('ossinho','para'),1),2.5,8.4,0)
    return s.ilumina(sol=(-.5,.62,.5),amb=(.4,.42,.7),csol=(1.0,.6,.42),fundo=fundo(-60))
if __name__=='__main__':
    for n in sys.argv[1:] or('vila','confronto'): Image.fromarray(globals()[n]()).save(__import__('pathlib').Path(__file__).parent/f'base_{n}.png')
