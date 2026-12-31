"""Pintor isométrico: cada ponto guarda onde fica no mundo, e a luz é calculada depois."""
import sys,math,random,numpy as np
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parent))
from PIL import Image,ImageDraw
import pintar as P
from pintar import Quadro,q_el,spline,hx,pelos,vulto,lenco
W,H=480,270
def tamanho(w,h):
    global W,H,B; W,H=w,h; B=np.tile(P.B4,(h//4+1,w//4+1))[:h,:w]
tamanho(W,H)
class Cena:
    def __init__(s,ox,oy,seed=1):
        s.ox,s.oy=ox,oy; s.cor=np.zeros((H,W,3)); s.z=np.full((H,W),-1e9); s.pos=np.zeros((H,W,3)); s.nor=np.zeros((H,W,3)); s.emi=np.zeros((H,W)); s.caixas=[]; s.luz=[]
        r=np.random.RandomState(seed); s.n=[np.asarray(Image.fromarray((r.rand(g,g)*255).astype('uint8')).resize((1024,1024),Image.BICUBIC))/255. for g in (24,90,300)]
    def ruido(s,a,b,k=1): i=(np.mod(a*32,1024)).astype(int);j=(np.mod(b*32,1024)).astype(int); return s.n[k][i,j]
    def tela(s,x,y,z): return s.ox+(x-y)*16, s.oy+(x+y)*8-z*16
    def face(s,O,A,Bv,alb,n,emi=0,corte=None,op=1):
        O,A,Bv=[np.array(v,float) for v in (O,A,Bv)]; pr=lambda v:np.array([(v[0]-v[1])*16,(v[0]+v[1])*8-v[2]*16])
        o=np.array(s.tela(*O)); a,b=pr(A),pr(Bv); det=a[0]*b[1]-a[1]*b[0]
        if abs(det)<1e-6:return
        c=np.array([o,o+a,o+b,o+a+b]); x0,y0=np.floor(c.min(0)).astype(int); x1,y1=np.ceil(c.max(0)).astype(int)+1
        x0,y0=max(0,x0),max(0,y0);x1,y1=min(W,x1),min(H,y1)
        if x0>=x1 or y0>=y1:return
        yy,xx=np.mgrid[y0:y1,x0:x1]; px,py=xx+.5-o[0],yy+.5-o[1]; u=(px*b[1]-py*b[0])/det; v=(a[0]*py-a[1]*px)/det
        m=(u>=-1e-6)&(u<1)&(v>=-1e-6)&(v<1)
        if corte is not None:m&=corte(u,v)
        p=O+u[...,None]*A+v[...,None]*Bv; d=p.sum(-1); S=(slice(y0,y1),slice(x0,x1)); m&=d>s.z[S]-1e-4
        if not m.any():return
        col=alb(p,u,v) if callable(alb) else np.broadcast_to(hx(alb) if isinstance(alb,str) else alb,p.shape)
        s.cor[S][m]=s.cor[S][m]*(1-op)+col[m]*op
        if op==1: s.z[S][m]=d[m]
        s.pos[S][m]=p[m];s.nor[S][m]=n
        e=emi(p,u,v) if callable(emi) else emi; s.emi[S][m]=np.broadcast_to(e,m.shape)[m]
    def tom(s,c1,c2,k=1,f=1.,ruga=.0):
        a,b=hx(c1),hx(c2)
        def fn(p,u,v):
            t=np.clip((s.ruido(p[...,0]*f+p[...,2]*3,p[...,1]*f+p[...,2]*1.7,k)*.6+s.ruido(p[...,0]*2+p[...,2],p[...,1]*2,2)*.4-.5)*1.5+.5,0,1); t=np.floor(t*5+.5)/5; return a+(b-a)*t[...,None]
        return fn
    def bloco(s,x,y,z0,w,d,z1,topo,lado,sombra=True):
        s.face((x,y,z1),(w,0,0),(0,d,0),topo,(0,0,1)); s.face((x,y+d,z0),(w,0,0),(0,0,z1-z0),lado,(0,1,0)); s.face((x+w,y,z0),(0,d,0),(0,0,z1-z0),lado,(1,0,0))
        if sombra:s.caixas.append((x,y,w,d,z1))
    def telhado(s,x,y,z,w,d,h,c,be=.25):
        # duas águas, cumeeira ao longo de x
        x-=be;w+=2*be;y-=be;d+=2*be
        def telha(p,u,v): b=c(p,u,v); l=(np.floor(v*7)%2==0)[...,None]; k=(np.mod(u*w*4+np.floor(v*7)*.5,1)<.16)[...,None]; return b*(1-.12*l)*(1-.25*k)
        s.face((x,y+d,z),(w,0,0),(0,-d/2,h),telha,(0,.7,.7)); s.face((x,y,z),(w,0,0),(0,d/2,h),telha,(0,-.7,.7))
        s.face((x+w-be,y+be,z),(0,d-2*be,0),(0,0,h),s.tom('#8a6a5c','#6d5050'),(1,0,0),corte=lambda u,v:v<1-abs(u-.5)*2)
        for i in range(6): s.caixas.append((x,y+d*i/12,w,d*(1-i/6),z+h*i/6))
    def casa(s,x,y,z,w,d,h,parede=('#a88470','#7f6058'),telha=('#b05a48','#7d3f48'),janelas=((.25,.75),(.5,)),porta=.5):
        def tab(p,u,v): b=s.tom(*parede)(p,u,v); r=(np.mod((p[...,0]+p[...,1])*4,1)<.13)[...,None]; q=((v<.08)|(v>.93)|(u<.05)|(u>.95))[...,None]; return b*(1-.22*r)*(1-.35*q)
        s.bloco(x,y,z,w,d,z+h,tab,tab); s.telhado(x,y,z+h,w,d,d*.42,s.tom(*telha))
        def jan(O,A,n):
            def c(p,u,v): f=(u<.14)|(u>.86)|(v<.1)|(v>.9)|(abs(u-.5)<.07)|(abs(v-.5)<.06); return np.where(f[...,None],hx('#4a2f34'),hx('#ffd27e'))
            s.face(O,A,(0,0,.5),c,n,emi=lambda p,u,v:np.where((u<.14)|(u>.86)|(v<.1)|(v>.9)|(abs(u-.5)<.07)|(abs(v-.5)<.06),0,1.)); 
        e=.02
        for k in janelas[0]:
            if abs(k-porta)>.15: jan((x+w*k-.2,y+d+e,z+h*.42),(.42,0,0),(0,1,0)); s.luz.append((x+w*k,y+d+.5,z+h*.5,.55,1.5))
        for k in janelas[1]: jan((x+w+e,y+d*k-.2,z+h*.42),(0,.42,0),(1,0,0)); s.luz.append((x+w+.5,y+d*k,z+h*.5,.55,1.5))
        s.face((x+w*porta-.24,y+d+e,z),(.48,0,0),(0,0,.82),'#4a2c30',(0,1,0)); s.face((x+w*porta-.18,y+d+2*e,z),(.36,0,0),(0,0,.74),s.tom('#7d4a3a','#5f3734'),(0,1,0))
    def figura(s,im,x,y,z,esc=1,vira=False,emi=0,alfa=1,sombra=.3,brilho=None):
        im=np.asarray(im).astype(float)
        if vira:im=im[:,::-1]
        if esc!=1:im=im.repeat(esc,0).repeat(esc,1)
        ys=np.where(im[...,3]>100)[0]; pe=ys.max()+1; h,w=im.shape[:2]; cx,cy=s.tela(x,y,z); x0,y0=int(round(cx-w/2)),int(round(cy-pe))
        if sombra: # mancha no chão
            J=(slice(max(0,int(cy)-24),max(0,int(cy)+24)),slice(max(0,int(cx)-32),max(0,int(cx)+32))); po=s.pos[J]; m=(((po[...,0]-x)/sombra)**2+((po[...,1]-y)/sombra)**2<1)&(abs(po[...,2]-z)<.1)&(s.z[J]>-1e8); s.cor[J][m]*=.55
        X0,X1,Y0,Y1=max(0,x0),min(W,x0+w),max(0,y0),min(H,y0+h)
        if X0>=X1 or Y0>=Y1:return
        J=(slice(Y0,Y1),slice(X0,X1)); im=im[Y0-y0:Y1-y0,X0-x0:X1-x0]; zz=z+(pe-(np.arange(Y0,Y1)-y0))[:,None]/16+np.zeros(im.shape[:2]); d=x+y+.35+zz; m=(im[...,3]>=100)&(d>s.z[J])
        s.cor[J][m]=im[...,:3][m]*alfa+s.cor[J][m]*(1-alfa); s.z[J][m]=d[m]; s.pos[J][m]=np.stack([np.full_like(zz,x),np.full_like(zz,y),zz],-1)[m]; s.nor[J][m]=0; s.emi[J][m]=emi
    def arvore(s,x,y,z,h=3.2,r=1.,cores=('#d0a24a','#5a5244'),seed=1):
        n=112;q=Quadro(n,n);rr=random.Random(seed);b=n-6;t=b-h*16
        q.put(q.mask(lambda d:(d.line(spline([(n/2,b),(n/2+3,b-h*7),(n/2-1,t+4)]),fill=255,width=5),d.line([(n/2+1,b-h*8),(n/2+14,t+8)],fill=255,width=2),d.line([(n/2,b-h*7),(n/2-13,t+10)],fill=255,width=2))),'#5a3f42')
        for k in range(26):
            a=rr.random()*6.28;R=r*22*rr.random()**.5; cx,cy=n/2+math.cos(a)*R,t+math.sin(a)*R*.6; e=q_el(q,cx,cy,rr.randint(6,11),rr.randint(5,8))
            f=np.clip((cy-t+16)/34,0,1); q.put(e*(q.noise(seed+k,3,30)>.3),P.hx(cores[0])*(1-f)+P.hx(cores[1])*f); q.put(q.borda(e,-1,1)*(q.noise(seed+k,3,30)>.42),P.hx(cores[0])*1.18,.7)
        im=np.dstack([np.clip(q.c,0,255),np.where(q.a>.5,255,0)]); s.figura(im,x,y,z,sombra=.42); s.caixas.append((x-.12,y-.12,.24,.24,z+h*.7)); s.caixas.append((x-.6,y-.6,1.2,1.2,z+h)) 
    def lampiao(s,x,y,z,h=1.5):
        q=Quadro(16,40);b=39;t=int(b-h*16); q.put(q.mask(lambda d:(d.rectangle([7,t,8,b],fill=255),d.line([(5,t+1),(10,t+1)],fill=255))),'#3a2c3a'); im=np.dstack([q.c,q.a*255]); s.figura(im,x,y,z,sombra=.12)
        g=Quadro(16,16);g.put(q_el(g,8,8,3,3.6),'#ffd98a');g.put(q_el(g,8,8,1.5,2),'#fffbe8'); s.figura(np.dstack([g.c,g.a*255]),x+.02,y+.02,z+h-.35,emi=1,sombra=0); s.luz.append((x+.3,y+.3,z+h,1.25,3.6))
    def ilumina(s,sol=(-.62,.42,.5),csol=(1.12,.72,.46),amb=(.44,.43,.66),fundo=None,fl=1.):
        R=8;N=84;hm=np.full((N*R,N*R),-9.)
        for x,y,w,d,z in s.caixas:
            a,b,c,e=[int(np.clip(round((v+2)*R),0,N*R)) for v in (x,x+w,y,y+d)]; hm[a:b,c:e]=np.maximum(hm[a:b,c:e],z)
        L=np.array(sol);L=L/np.linalg.norm(L); m=s.z>-1e8; p=s.pos+s.nor*.06; sh=np.ones((H,W))
        for k in range(1,70):
            q=p+L*k*.12; i=np.clip(((q[...,0]+2)*R).astype(int),0,N*R-1);j=np.clip(((q[...,1]+2)*R).astype(int),0,N*R-1); sh=np.where(hm[i,j]>q[...,2]+.05,np.minimum(sh,.0),sh)
        bill=(np.abs(s.nor).sum(-1)==0); nl=np.where(bill,.62,np.clip((s.nor*L).sum(-1),0,1)); sh=np.where(bill,np.where(s.pos[...,2]>1.6,1,np.maximum(sh,.45)),sh)
        cima=np.where(bill,.85,.62+.38*s.nor[...,2]+.12*s.nor[...,1]); l=np.array(amb)*cima[...,None]*1.15+np.array(csol)*(nl*sh)[...,None]*1.25
        for x,y,z,f,r in s.luz:
            sx,sy=s.tela(x,y,z); J=(slice(max(0,int(sy-r*24)),max(0,int(sy+r*24))),slice(max(0,int(sx-r*24)),max(0,int(sx+r*24)))); po,no,bi=s.pos[J],s.nor[J],bill[J]
            d=np.sqrt(((po-np.array([x,y,z]))**2).sum(-1)); v=(np.array([x,y,z])-po)/np.maximum(d,.1)[...,None]; k=np.where(bi,.7,np.clip((v*no).sum(-1)*.8+.25,0,1)); l[J]=l[J]+np.array([1.5,.86,.38])*(f*fl*np.clip(1-d/r,0,1)**1.6*k)[...,None]
        c=s.cor*l; c=np.where((s.emi>0)[...,None],s.cor*1.05,c)
        if fundo is not None:c=np.where(m[...,None],c,fundo)
        # brilho em volta das luzes
        g=np.where((s.emi>0)[...,None],s.cor,0); im=Image.fromarray(np.clip(g,0,255).astype('uint8')); from PIL import ImageFilter
        for rad,f in((3,.55),(10,.7)): c=c+np.asarray(im.filter(ImageFilter.GaussianBlur(rad))).astype(float)*f
        c=np.floor(np.clip(c,0,255)/255*30+B[...,None]*.9+.5)/30*255; return np.clip(c,0,255).astype('uint8')
def fig(nome,f=0):
    im=getattr(P,nome[0])(f,nome[1]); return np.dstack([np.clip(im.c,0,255),np.where(im.a>.5,255,0)])
def fundo(dy=0):
    P.S.mkdir(exist_ok=True); s=P.S; a=Image.open(s/'ceu_tarde.png').convert('RGBA').resize((W,H)); g=Image.open(s/'gigante.png').convert('RGBA'); a.alpha_composite(g.crop((30,0,510,230)),(0,dy)); a.alpha_composite(Image.open(s/'serra.png').convert('RGBA').crop((100,0,580,120)),(0,dy+118)); 
    c=np.asarray(a.convert('RGB')).astype(float); q=Quadro(W,H); n=q.noise(41,5,5); n2=q.noise(17,4,9)
    for k,(y0,cor) in enumerate(((168+dy,'#8a5a72'),(190+dy*.7,'#5f4a72'),(212+dy*.5,'#42386a'),(236+dy*.3,'#2c2850'))): # mar de nuvens
        o=y0+22*(np.roll(n,k*90,1)[60]-.5)*2+7*(np.roll(n2,k*50,1)[90]-.5)*2; m=(q.y>o[None]); f=np.clip((q.y-o[None])/26,0,1)[...,None]; c=np.where(m[...,None],hx(cor)*(1.22-.3*f),c); c[(q.y>o[None])&(q.y<=o[None]+1.2)]=hx(cor)*1.5
    return c
