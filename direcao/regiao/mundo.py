"""A primeira região: vila, rio, floresta e torre. Gera mundo.blood, o mapa de dia e de noite e a profundidade."""
import pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import iso; from iso import *
AQUI=pathlib.Path(__file__).resolve().parent; S=AQUI/'saida'; S.mkdir(exist_ok=True)
LX,LY=76,56; OX,OY=LY*16+16,96; TW,TH=(LX+LY)*16+32,(LX+LY)*8+150
BOLHAS=[(13,41,10.5),(34,33,7.5),(42,28,6.5),(39,41,6),(49,22,5.5),(64,13,8.5)]
ELOS=[((13,41),(34,33),3.4),((34,33),(42,28),4),((36,34),(39,41),3),((42,28),(49,22),4),((49,22),(64,13),2.6)]
ESTRADA=[(5,46),(9,42.5),(13,41),(19,38.5),(26.5,35.5),(33,33.5),(38,30),(43,27),(49,22),(54,18.6),(58,16.5),(63,14)]
TRILHA=[(35,33),(37,36.5),(39,41)]
CASAS=[(6,33,4,3,1.6,0),(14,32,4,3,1.8,1),(4,38,3,3,1.45,2),(18,43,3,3,1.45,0),(8,46,4,3,1.5,1)]
FOGOS=[(13.5,42.5),(47.5,24.5)]
LAMPIOES=[(10,40),(16.2,39.3),(16.5,44),(9.6,44.6),(22.5,38.4),(30,36),(20.4,41.6),(58.5,18.8),(57.6,13.9),(69,11.5),(66,19)]
GENTE=dict(GRUMO=(23.6,38.6),PADEIRO=(16,35.8),ILDA=(20.6,40.2),MENINO=(9.6,41.2),TRACA=(18.7,34.2),OSSINHO=(39.2,42.3),CHAPEU=(41.8,44.0),PONTE=(25.2,36.1),PORTAO=(53.4,18.9),SINEIRO=(64.5,13.5),COMECO=(12,43.6),ARCA=(9.8,37.0),PLACA=(30.5,33.4))
# tipo 0 pingo, 1 casca, 2 eco; o grupo é a missão ou o lugar
MONSTROS=[(0,31,32),(0,33.5,35),(0,36.2,31),(0,38,38.5),(0,40.6,39.8),(2,37.2,42.2),(1,40.5,29),(0,42.6,30),(2,44,25.5),(1,48.5,20),(2,51,21.8),(0,50.2,24),(1,52,17.6)]
def dist_linha(P,x,y):
    return min(math.dist((x,y),(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)) for a,b in zip(P,P[1:]) for t in [min(1,max(0,((x-a[0])*(b[0]-a[0])+(y-a[1])*(b[1]-a[1]))/((b[0]-a[0])**2+(b[1]-a[1])**2)))])
def grade():
    r=np.random.RandomState(4); n=np.asarray(Image.fromarray((r.rand(16,16)*255).astype('uint8')).resize((LY,LX),Image.BICUBIC))/255.; alt={}
    for x in range(LX):
        for y in range(LY):
            c=(x+.5,y+.5); k=(n[x,y]-.5)*2.6
            if any(math.dist(c,b[:2])<b[2]+k for b in BOLHAS) or any(dist_linha([a,b],*c)<w+k*.5 for a,b,w in ELOS): alt[x,y]=0.
    for (x,y) in alt:
        c=(x+.5,y+.5)
        if math.dist(c,(64,13))<8.6+(n[x,y]-.5)*2.2: alt[x,y]=1.
    for x in range(53,59):  # degraus até a praça da torre
        for y in range(14,21):
            if (x,y) in alt and dist_linha(ESTRADA,x+.5,y+.5)<1.7: alt[x,y]=min(1.,max(0.,(x-53)*.25))
    return alt
rio=lambda x,y:x in(26,27)
def bake():
    iso.tamanho(TW,TH); s=Cena(OX,OY,3); alt=grade(); livre={}; r=random.Random(11)
    g=s.tom('#86a05a','#4f7050',1); gf=s.tom('#5f8058','#34544c',1); terra0=s.tom('#6b5148','#2c2436',1); cam=s.tom('#a88a6c','#7c6458',1)
    terra=lambda p,u,v:terra0(p,u,v)*np.clip(1.05+.16*p[...,2],.4,1.1)[...,None]
    cl=s.tom('#b3a294','#857a82',1)
    def laje(p,u,v):
        k=np.floor(p[...,1]*1.5); j=(np.mod(p[...,1]*1.5,1)<.08)|(np.mod(p[...,0]*1.5+.5*np.mod(k,2),1)<.08); return cl(p,u,v)*np.where(j,.66,1.)[...,None]*(.88+.24*s.ruido(np.floor(p[...,0]*1.5+.5*np.mod(k,2))*.7,k*.9,2))[...,None]
    def mistura(a,b,f):
        def c(p,u,v): t=f(p); return np.where(t[...,None],a(p,u,v),b(p,u,v))
        return c
    P0=np.array(ESTRADA,float);P1=np.array(TRILHA,float)
    def perto(P,p):
        d=np.full(p.shape[:-1],99.)
        for a,b in zip(P,P[1:]):
            ab=b-a;t=np.clip(((p[...,0]-a[0])*ab[0]+(p[...,1]-a[1])*ab[1])/(ab@ab),0,1); d=np.minimum(d,np.hypot(p[...,0]-a[0]-t*ab[0],p[...,1]-a[1]-t*ab[1]))
        return d
    def chao(p,u,v):
        b=np.where((p[...,0]>29)[...,None]&(s.ruido(p[...,0],p[...,1],0)>.1)[...,None],gf(p,u,v),g(p,u,v)); f=s.ruido(p[...,0]*2,p[...,1]*2,1); c=np.where((perto(P0,p)<1.0+.5*f)[...,None],cam(p,u,v),b); c=np.where((perto(P1,p)<.6+.4*f)[...,None],cam(p,u,v),c)
        pr=np.hypot(p[...,0]-13,p[...,1]-41.3)<3.7+.3*f; return np.where(pr[...,None],laje(p,u,v),c)
    def torre(p,u,v): return np.where((np.hypot(p[...,0]-64,p[...,1]-13.4)<6.9)[...,None],laje(p,u,v),g(p,u,v))
    agua=lambda p,u,v:np.where((np.sin(p[...,1]*7+np.sin(p[...,0]*5)*1.4)>.78)[...,None],hx('#ffd6a8'),hx('#4f8a9a')*(.85+.3*s.ruido(p[...,0],p[...,1],1))[...,None])
    for (x,y),z in alt.items():
        livre[x,y]=z; topo=torre if z>0 and x>57 else (laje if z>0 else chao)
        if rio(x,y): z=-.5; topo=agua; livre[x,y]=None
        s.face((x,y,z),(1,0,0),(0,1,0),topo,(0,0,1)); s.caixas.append((x,y,1,1,z))
        for dx,dy,O,A,n in((0,1,(x,y+1),(1,0,0),(0,1,0)),(1,0,(x+1,y),(0,1,0),(1,0,0))):
            v=alt.get((x+dx,y+dy),-3.2-2.2*r.random()); v=-.5 if rio(x+dx,y+dy) and (x+dx,y+dy) in alt else v
            if v<z: s.face((*O,v),A,(0,0,z-v),terra,n); (z==0 or x<58) and s.face((O[0]+n[0]*.01,O[1]+n[1]*.01,z-.16),A,(0,0,.16),g if x<29 else gf,n,corte=lambda u,v:v>.3+.5*np.sin(u*17+x+y)**2)
    # ponte quebrada: sobram as pontas; a tora é desenhada pelo jogo
    tab=lambda p,u,v:s.tom('#a87850','#7a5444')(p,u,v)*np.where(np.mod(p[...,0]*5,1)<.14,.55,1)[...,None]
    s.bloco(26,35,-.12,.5,2,.04,tab,'#5a3c3a',False); s.bloco(27.6,35,-.12,.4,2,.04,tab,'#5a3c3a',False)
    cores=[(('#a88470','#7f6058'),('#b05a48','#7d3f48')),(('#9a8a8c','#6a5f70'),('#5f6f8a','#3c4664')),(('#b09078','#80665c'),('#c07a4a','#8a4c40'))]
    for x,y,w,d,h,c in CASAS:
        s.casa(x,y,0,w,d,h,*cores[c]); 
        for a in range(w):
            for b in range(d): livre[x+a,y+b]=None
    # a torre do sino
    pedra=s.tom('#a39488','#6a6072',1); tij=lambda p,u,v:pedra(p,u,v)*np.where((np.mod(p[...,2]*3,1)<.1)|(np.mod((p[...,0]+p[...,1])*2+.5*np.mod(np.floor(p[...,2]*3),2),1)<.07),.7,1.)[...,None]
    s.bloco(61,5,1,3,3,4.6,tij,tij); 
    for a,b in((61,5),(63.4,5),(61,7.4),(63.4,7.4)): s.bloco(a,b,4.6,.6,.6,5.9,tij,tij)
    s.telhado(61,5,5.9,3,3,1.3,s.tom('#5f6f8a','#3c4664')); s.face((62,8.02,1),(1,0,0),(0,0,1.6),'#241a2c',(0,1,0))
    for a in range(61,64):
        for b in range(5,8): livre[a,b]=None
    for x,y,h in((58.2,9.5,1.6),(69.6,9.2,2.2),(60,19.5,1.2),(69.3,17,1.9),(57.4,12,.8)):
        X,Y=int(x),int(y); X,Y=min(((a,b) for a,b in alt if alt[a,b]==1.),key=lambda q:math.dist(q,(X,Y))); s.bloco(X+.15,Y+.15,1,.7,.7,1+h,laje,tij); livre[X,Y]=None
    for x,y in((53,17),(53,20)):  # ombreiras do portão
        s.bloco(x+.1,y+.1,alt.get((x,y),0),.8,.8,2.1,laje,tij); livre[x,y]=None
    s.bloco(12.6,40.9,0,.8,.8,.5,laje,tij); livre[12,40]=None  # poço sem corda na praça
    for x,y in LAMPIOES:
        X,Y=int(x),int(y)
        if (X,Y) in alt: s.lampiao(x,y,alt[X,Y])
    for x,y in FOGOS:
        for k in range(6): a=k*1.047; s.bloco(x+math.cos(a)*.34-.08,y+math.sin(a)*.34-.08,0,.16,.16,.12,laje,laje,False)
        s.luz.append((x,y,.6,1.6,4.2))
    pontos=[v for v in GENTE.values()]+[m[1:] for m in MONSTROS]+FOGOS
    def arv(x,y,h,k):
        z=alt[x,y]; s.arvore(x+.5,y+.5,z,h,1.,(('#d0a24a','#5a5244'),('#c9704a','#6a3f46'),('#7f9a5a','#33504a'),('#5f8a6a','#2c4650'))[k],seed=x*57+y); livre[x,y]=None
    beira=lambda x,y:any((x+a,y+b) not in alt for a in(-1,0,1) for b in(-1,0,1))
    for (x,y),z in sorted(alt.items(),key=lambda q:sum(q[0])):
        if livre[x,y] is None or rio(x,y) or (z not in(0.,1.)) or 24<=x<=29 or x in(52,53,54): continue
        c=(x+.5,y+.5)
        if dist_linha(ESTRADA,*c)<2 or dist_linha(TRILHA,*c)<1.6 or any(math.dist(c,p)<1.9 for p in pontos): continue
        if math.dist(c,(64,13.4))<7.2 or math.dist(c,(13,41.3))<5.2 or any(a-1<=x<=a+w and b-1<=y<=b+d for a,b,w,d,*_ in CASAS): continue
        if any(livre.get((x+a,y+b),0) is None and not rio(x+a,y+b) for a in(-1,0,1) for b in(-1,0,1)): continue
        if r.random()<(.5 if x>29 else .3): arv(x,y,r.uniform(2.5,3.7),r.choice((0,1) if x<29 or x>56 else (2,2,3,3,0,1)))
    n=0
    for _ in range(9000):
        x,y=r.uniform(0,LX),r.uniform(0,LY); q=(int(x),int(y))
        if livre.get(q) is None or rio(*q) or alt[q] not in(0.,1.) or dist_linha(ESTRADA,x,y)<1.5 or math.dist((x,y),(13,41.3))<4.2 or math.dist((x,y),(64,13.4))<7: continue
        X,Y=[int(v) for v in s.tela(x,y,alt[q])]; k=r.choice(('#a7bd68','#c9c873','#6f9458','#8fae60') if x<29 else ('#6f9a68','#4f8068','#86a870','#c98ac0'))
        for a in range(r.randint(2,4)):
            b=Y-r.randint(0,3)
            if s.z[b,X+a]<=x+y+alt[q]+1 and abs(s.pos[Y,X+a][2]-alt[q])<.1 and s.nor[Y,X+a][2]==1: s.cor[b,X+a]=hx(k)
    dia=s.ilumina(); noite=s.ilumina(sol=(.5,-.5,.75),csol=(.16,.22,.4),amb=(.15,.17,.36),fl=1.35)
    m=s.z>-1e8
    for nome,im in(('mapa_dia',dia),('mapa_noite',noite)): im[~m]=0; Image.fromarray(im).quantize(160,method=Image.MEDIANCUT,dither=0).save(S/(nome+'.png'),optimize=True)
    d=np.where(m,np.clip(np.round((s.z+6)*16),1,4095),0).astype(int); chaoz=np.where(m&(s.nor[...,2]==1),np.clip(np.round((s.pos[...,2]+1)*16),1,255),0)
    Image.fromarray(np.dstack([d>>8,d&255,chaoz]).astype('uint8')).save(S/'prof.png',optimize=True)
    linhas=[]
    for y in range(LY): linhas.append(''.join('#' if livre.get((x,y)) is None else chr(97+int(round(livre[x,y]*4))) for x in range(LX)))
    t=['/// Gerado por arte/mundo.py. Mude a região lá.','namespace cozinha','','@derive(Copy)','pub struct Ponto { x: f64, y: f64 }','','@derive(Copy)','pub struct Ninho { tipo: i64, x: f64, y: f64 }','',f'pub const LARG: i64 = {LX}',f'pub const ALT: i64 = {LY}','','/// Uma letra por casa: # não passa; a, b, c, d, e são degraus de um quarto.',f'pub const GRADE: str = "{"".join(linhas)}"','']
    f=lambda p:'Ponto { x: %.2f, y: %.2f }'%p
    for k,v in GENTE.items(): t.append(f'pub const {k}: Ponto = {f(v)}')
    t+=['',f'pub const FOGOS: [Ponto; {len(FOGOS)}] = [{", ".join(map(f,FOGOS))}]',f'pub const NINHOS: [Ninho; {len(MONSTROS)}] = [']+['    Ninho { tipo: %d, x: %.2f, y: %.2f },'%m for m in MONSTROS]+[']','']
    (AQUI.parent/'mundo.blood').write_text('\n'.join(t),encoding='utf-8'); (S/'mundo.txt').write_text(f'{OX} {OY} {TW} {TH}')
    for k,v in list(GENTE.items())+[('N%d'%i,m[1:]) for i,m in enumerate(MONSTROS)]:
        if livre.get((int(v[0]),int(v[1]))) is None: print('PRESO',k,v)
if __name__=='__main__': bake()
