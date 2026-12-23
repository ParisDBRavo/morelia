# Carved scenes of the cathedral, sculpted as height fields (metres) and reduced to light meshes.
# Subjects: Transfiguration (main front), Adoration of the Shepherds and of the Magi (side bays),
# Virgin of Guadalupe (east transept), Saint Joseph (west transept). In here x grows to the viewer's right.
import numpy as np, math, bpy
pi=math.pi
def blur(H,s):
    n=max(1,int(3*s));k=np.exp(-.5*(np.arange(-n,n+1)/s)**2);k/=k.sum();P=np.pad(H,n,mode='edge')
    P=np.apply_along_axis(lambda r:np.convolve(r,k,'valid'),0,P);return np.apply_along_axis(lambda r:np.convolve(r,k,'valid'),1,P)
class Talla:
    def __init__(s,w,h,res=.014):
        s.w,s.h,s.res=w,h,res;s.x,s.z=np.meshgrid(np.linspace(-w/2,w/2,int(w/res)+1),np.linspace(0,h,int(h/res)+1));s.H=np.full(s.x.shape,-.4)
    def add(s,h,m,k=.012):
        h=np.where(m,h,-9.);q=np.clip(k-np.abs(s.H-h),0,None)/k;s.H=np.maximum(s.H,h)+q*q*k/4
    def cut(s,x,z,r,d): s.H=s.H-d*np.exp(-((s.x-x)**2+(s.z-z)**2)/(2*r*r))
    def plate(s,top,b=.06,wx=None): wx=wx or s.w/2-.03;s.add(np.full(s.x.shape,b),(np.abs(s.x)<wx)&(s.z>.02)&(s.z<top(np.abs(s.x))))
    def cap(s,p,q,r0,r1,b,fl=1.):
        dx,dz=q[0]-p[0],q[1]-p[1];L=dx*dx+dz*dz+1e-9;t=np.clip(((s.x-p[0])*dx+(s.z-p[1])*dz)/L,0,1);d=np.hypot(s.x-p[0]-t*dx,s.z-p[1]-t*dz);r=r0+(r1-r0)*t;s.add(b+fl*np.sqrt(np.clip(r*r-d*d,0,None)),d<r)
    def ell(s,x,z,rx,rz,b,d,rip=0,n=0,rot=0):
        c,q=math.cos(rot),math.sin(rot);X,Z=s.x-x,s.z-z;u,v=(X*c+Z*q)/rx,(-X*q+Z*c)/rz;e=u*u+v*v;h=b+d*np.sqrt(np.clip(1-e,0,None))
        if rip: h=h+rip*np.sin(n*np.sqrt(e)+2.2*np.arctan2(v,u))
        s.add(h,e<1)
    def ring(s,x,z,rx,rz,t,b,d):
        e=np.hypot((s.x-x)/rx,(s.z-z)/rz);q=(e-1)*min(rx,rz)/t;s.add(b+d*np.sqrt(np.clip(1-q*q,0,None)),np.abs(q)<1)
    def robe(s,p,q,w0,w1,b,d,n=5,ph=0.,tw=0.,bend=0.):
        dx,dz=q[0]-p[0],q[1]-p[1];L=math.hypot(dx,dz);dx/=L;dz/=L;t=((s.x-p[0])*dx+(s.z-p[1])*dz)/L;T=np.clip(t,0,1);a=-(s.x-p[0])*dz+(s.z-p[1])*dx+bend*L*np.sin(pi*T);w=w0+(w1-w0)*T**.8;u=a/w;e=np.clip(1-u*u,0,1)
        g=n*u*(1+.22*np.sin(2.3*u+ph*2))+.55*np.sin(4.2*T+ph+u)+tw*T*3;f=1-np.abs(np.sin(pi/2*g+ph))**.65;f2=np.abs(np.sin(pi*1.1*n*u-7*T+ph*3))*np.exp(-((T-.45)/.28)**2);h=b+d*np.sqrt(e)*np.sqrt(np.clip((t+.05)/.12,0,1))+d*(.62*(f-.4)*(.35+.65*T)-.2*f2)*e**.3;s.add(h,(np.abs(u)<1)&(t>-.05)&(t<1+.025*np.sin(9*u+ph)))
    def head(s,x,z,r,b,turn=0.,beard=0,hair=1,halo=0,crown=0,veil=0,mitre=0,rays=0):
        d=r*.9
        if halo: s.add(np.full(s.x.shape,b+.1*r),np.hypot(s.x-x,s.z-z)<1.75*r);s.ring(x,z,1.7*r,1.7*r,.13*r,b+.1*r,.16*r)
        if rays: s.rays(x,z,1.2*r,2.5*r,16,b,.12*r)
        if veil: s.ell(x,z+.08*r,1.08*r,1.2*r,b,d*.85);[s.robe((x+e*.75*r,z+.5*r),(x+e*1.0*r,z-2.0*r),.34*r,.5*r,b,d*.75,2,.4*e) for e in(-1,1)];s.cap((x,z-.5*r),(x,z-1.4*r),.42*r,.55*r,b-.1*r,.7)
        elif hair: s.ell(x,z+.14*r,.9*r,1.02*r,b,d*.95,.05*r,13);(hair>1) and s.ell(x,z-.4*r,.95*r,.95*r,b,d*.6,.07*r,12)
        f=x+turn*.22*r;s.ell(f,z-.08*r,.64*r,.86*r,b+.15*r,d);t=b+.15*r+d*.86
        s.cap((f+turn*.05*r,z+.2*r),(f+turn*.12*r,z-.2*r),.1*r,.17*r,t+.08*r);s.cap((f-.42*r,z+.2*r),(f-.06*r,z+.24*r),.1*r,.1*r,t-.04*r);s.cap((f+.42*r,z+.2*r),(f+.06*r,z+.24*r),.1*r,.1*r,t-.04*r);[s.ell(f+e*.36*r,z-.22*r,.17*r,.17*r,t-.22*r,.2*r) for e in(-1,1)]
        for e in(-1,1): s.cut(f+e*.27*r,z+.05*r,.115*r,.42*r)
        [s.cut(f+e*.11*r,z-.43*r,.07*r,.2*r) for e in(-1,0,1)]
        if beard: s.ell(f,z-(.72+.12*beard)*r,.5*r,(.38+.2*beard)*r,b+.12*r,d*.95,.05*r,9);s.cap((f-.2*r,z-.36*r),(f+.2*r,z-.36*r),.09*r,.09*r,t-.12*r)
        if crown:
            s.cap((x-.72*r,z+.72*r),(x+.72*r,z+.72*r),.17*r,.17*r,b+.45*r);[s.cap((x+e*.36*r,z+.75*r),(x+e*.42*r,z+1.4*r-.08*abs(e)*r),.15*r,.06*r,b+.4*r) for e in(-2,-1,0,1,2)]
        if mitre: s.ell(x,z+1.15*r,.66*r,1.1*r,b+.1*r,d*.8);s.cap((x,z+.5*r),(x,z+2.1*r),.07*r,.05*r,b+.1*r+d*.75)
    def hand(s,x,z,r,b): s.ell(x,z,r,r*1.15,b,r*.9);[s.cap((x+e*.45*r,z+.4*r),(x+e*.6*r,z+1.5*r),.24*r,.18*r,b+.2*r) for e in(-1,0,1)]
    def arm(s,p,e,h,k,b): s.cap(p,e,.05*k,.046*k,b);s.cap(e,h,.05*k,.028*k,b+.02*k);s.robe(e,(e[0]*.6+h[0]*.4,e[1]-.13*k),.045*k,.03*k,b,.05*k,3);s.hand(h[0]+.12*(h[0]-e[0]),h[1]+.12*(h[1]-e[1]),.036*k,b+.045*k)
    def fig(s,x,z,h,b,lean=0.,arms=(( -.15,.6,-.05,.62),(.15,.6,.06,.56)),mantle=1,n=5,ph=0.,feet=True,**hd):
        P=lambda a,c:(x+(a+lean*c)*h,z+c*h);D=.1*h
        if feet: [s.ell(*P(e*.055,.012),.035*h,.022*h,b,.13*h) for e in(-1,1)]
        s.robe(P(0,.62),P(0,.02),.1*h,.145*h,b,D,n,ph,.4);s.robe(P(0,.83),P(0,.55),.105*h,.1*h,b,D*1.05,4,ph+1);s.ell(*P(0,.8),.118*h,.05*h,b,D*.95);s.cap(P(-.09,.585),P(.09,.585),.014*h,.014*h,b+D*.85)
        if mantle:
            m=mantle;s.robe(P(m*.085,.84),P(-m*.085,.36),.05*h,.09*h,b+.035*h,D*.9,4,ph+.6,.5,.05*m);s.robe(P(m*.11,.8),P(m*.125,.1),.035*h,.055*h,b+.01*h,D*.9,3,ph)
        s.cap(P(0,.82),P(0,.88),.036*h,.034*h,b+.03*h)
        for sg,a in zip((-1,1),arms):
            if a: s.arm(P(sg*.105,.785),P(a[0],a[1]),P(a[2],a[3]),h,b+.045*h)
        s.head(*P(0,.925),.076*h,b+.04*h,**hd)
    def kneel(s,x,z,h,b,dr=1,ph=0.,hands=(.2,.5),**hd):
        P=lambda a,c:(x+dr*a*h,z+c*h);D=.11*h
        s.robe(P(-.08,.3),P(-.33,.02),.1*h,.075*h,b,D,4,ph);s.robe(P(-.06,.34),P(.03,.0),.12*h,.19*h,b+.015*h,D*1.1,6,ph,.5);s.cap(P(-.05,.25),P(.12,.1),.085*h,.07*h,b+.05*h);s.robe(P(0,.6),P(-.07,.24),.1*h,.125*h,b+.02*h,D*1.05,4,ph+1,.6);s.ell(*P(.0,.57),.105*h,.055*h,b+.02*h,D)
        s.arm(P(.03,.54),P(.13,.42),P(*hands),h,b+.07*h);s.cap(P(.01,.6),P(.03,.65),.036*h,.034*h,b+.05*h);s.head(*P(.045,.7),.078*h,b+.05*h,turn=dr*.8,**hd)
    def lie(s,x,z,h,b,dr=1,ph=0.,**hd):
        P=lambda a,c:(x+dr*a*h,z+c*h);s.robe(P(-.18,.2),P(.42,.05),.1*h,.09*h,b,.13*h,5,ph);s.cap(P(.1,.13),P(.28,.24),.07*h,.055*h,b+.05*h);s.cap(P(.28,.24),P(.4,.06),.055*h,.04*h,b+.05*h);s.robe(P(-.26,.3),P(0,.12),.1*h,.11*h,b+.02*h,.12*h,4,ph+1);s.arm(P(-.2,.27),P(-.07,.33),P(-.16,.47),h,b+.08*h);s.head(*P(-.29,.38),.078*h,b+.06*h,turn=dr*.6,**hd)
    def wing(s,x,z,k,ang,sd,b):
        for i in range(8):
            a=ang+sd*(i-2.)*.17;l=k*(1-.075*i);s.cap((x,z),(x+l*math.cos(a),z+l*math.sin(a)),.05*k,.075*k,b+.012*k*(8-i),.6)
        s.cap((x,z),(x+.55*k*math.cos(ang-sd*.35),z+.55*k*math.sin(ang-sd*.35)),.1*k,.06*k,b+.07*k)
    def cherub(s,x,z,r,b,turn=0.): s.wing(x+.5*r,z-.3*r,2.0*r,.5,-1,b-.02);s.wing(x-.5*r,z-.3*r,2.0*r,pi-.5,1,b-.02);s.head(x,z,r,b,turn)
    def angel(s,x,z,h,b,dr=1,**hd):
        P=lambda a,c:(x+dr*a*h,z+c*h);s.wing(*P(-.06,.1),.55*h,pi/2+dr*.75,dr,b);s.wing(*P(.02,.1),.5*h,pi/2-dr*.35,-dr,b);s.robe(P(.02,.14),P(-.55,-.12),.09*h,.16*h,b+.04*h,.11*h,5,.5,.9,.06*dr);s.robe(P(.08,.16),P(-.12,.02),.09*h,.1*h,b+.06*h,.1*h,3,1);s.arm(P(.12,.13),P(.24,.06),P(.36,.13),h,b+.09*h);s.arm(P(.06,.12),P(.08,-.02),P(.2,-.04),h,b+.1*h);s.head(*P(.16,.25),.08*h,b+.09*h,turn=dr*.7,**hd)
    def cloud(s,L,b):
        for x,z,r in L: s.ell(x,z,r,r*.72,b,r*.55,.045*r,9);s.ell(x+.5*r,z-.12*r,r*.55,r*.45,b+.04,r*.4,.04*r,8);s.ell(x-.5*r,z+.05*r,r*.5,r*.42,b+.03,r*.4,.04*r,8)
    def rays(s,x,z,r0,r1,n,b,d=.05,wav=0):
        a=np.arctan2(s.z-z,s.x-x)*n/(2*pi);r=np.hypot(s.x-x,s.z-z);k=np.floor(a+.5);q=np.abs(a-k+(wav*np.sin(r*16) if wav else 0));R=np.where(k%2==0,r1,r0+(r1-r0)*.66);w=.42*np.clip((R-r)/(R-r0*.6),0,1);s.add(b+d*(1-q/np.maximum(w,1e-6)),(q<w)&(r>r0)&(r<R))
    def curl(s,x,z,r,a0,sd,b,t=.05,turns=1.35):
        N=26;P=[(x+r*(1-.8*i/N)*math.cos(a0+sd*2*pi*turns*i/N),z+r*(1-.8*i/N)*math.sin(a0+sd*2*pi*turns*i/N)) for i in range(N+1)]
        for i in range(N): s.cap(P[i],P[i+1],t*(1-.5*i/N),t*(1-.5*(i+1)/N),b)
        s.ell(P[-1][0],P[-1][1],t*.9,t*.9,b+.02,t)
    def line(s,P,r,b,fl=1.): [s.cap(p,q,r,r,b,fl) for p,q in zip(P,P[1:])]
    def flower(s,x,z,r,b): [s.ell(x+r*.62*math.cos(i*pi/3),z+r*.62*math.sin(i*pi/3),r*.42,r*.42,b,r*.35) for i in range(6)];s.ell(x,z,r*.32,r*.32,b+.1*r,r*.5)
    def sheep(s,x,z,k,b,dr=1): [s.cap((x+e*k,z+.25*k),(x+e*k,z),.06*k,.05*k,b) for e in(-.3,-.15,.18,.32)];s.ell(x,z+.42*k,.5*k,.3*k,b,.28*k,.035*k,22);s.ell(x+dr*.52*k,z+.62*k,.2*k,.14*k,b+.08*k,.2*k,rot=-dr*.5);s.ell(x+dr*.4*k,z+.72*k,.1*k,.05*k,b+.14*k,.1*k,rot=dr*.5)
    def done(s,tris):
        rng=np.random.default_rng(3);n=blur(rng.normal(size=s.H.shape),1.6);s.H=np.where(s.H>0,s.H+n*.009,s.H);H=np.clip(s.H,0,None);k=.02/s.res
        ao=np.clip(1.02+4.2*(H-blur(H,2.5*k))+2.0*(H-blur(H,9*k)),.26,1.15)*np.where(H<.005,.7,1);nz,nx=H.shape;on=s.H>0;keep=on[:-1,:-1]|on[1:,:-1]|on[:-1,1:]|on[1:,1:]
        idx=np.arange(nz*nx).reshape(nz,nx);a=idx[:-1,:-1][keep];F=np.stack([a,a+1,a+nx+1,a+nx],1);u,inv=np.unique(F,return_inverse=True);F=inv.reshape(F.shape);V=np.stack([-s.x.ravel()[u],H.ravel()[u],s.z.ravel()[u]],1);C=ao.ravel()[u]
        me=bpy.data.meshes.new('t');me.from_pydata(V.tolist(),[],F.tolist());at=me.color_attributes.new('Color','FLOAT_COLOR','POINT');at.data.foreach_set('color',np.stack([C,C,C,np.ones_like(C)],1).ravel().astype(np.float32));ob=bpy.data.objects.new('t',me);bpy.context.scene.collection.objects.link(ob)
        tr=ob.modifiers.new('tr','TRIANGULATE');m=ob.modifiers.new('d','DECIMATE');m.ratio=min(1,tris/(2*len(F)));e=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        V=[tuple(v.co) for v in e.vertices];F=[tuple(p.vertices) for p in e.polygons];C=[d.color[0] for d in e.attributes['Color'].data];bpy.data.objects.remove(ob);return V,F,C
STEP=lambda a,b,c:lambda x:np.where(x<.28*a,b,np.where(x<.62*a,b-.3*c,b-c))   # stepped top edge
def transfiguracion():
    t=Talla(3.4,6.7);t.plate(lambda x:np.where(x<.5,6.6-x*.5,np.where(x<1.1,6.2-(x-.5)*.35,5.75)),.05,1.6)
    t.cloud([(-1.2,5.05,.42),(1.2,5.05,.42),(-.6,4.75,.4),(.6,4.75,.4),(-1.3,4.35,.36),(1.3,4.35,.36),(0,4.6,.34)],.1);t.rays(0,5.75,.25,.85,24,.08,.05)
    t.fig(0,4.55,1.7,.16,arms=((-.24,.66,-.36,.8),(.23,.64,.34,.76)),mantle=-1,feet=False,beard=2,hair=2,halo=1);t.cloud([(-.38,4.72,.3),(.38,4.7,.3),(0,4.62,.28)],.3)
    for x,z,q in((-1.12,5.4,.6),(1.12,5.4,-.6),(-1.28,4.62,.5),(1.28,4.62,-.5),(-.72,5.0,.3),(.72,5.0,-.3)): t.cherub(x,z,.135,.3,q)
    t.ell(0,4.42,.09,.16,.42,.1);t.wing(.05,4.45,.34,.35,-1,.4);t.wing(-.05,4.45,.34,pi-.35,1,.4);t.ell(0,4.3,.05,.06,.48,.06)
    t.cloud([(-1.35,3.75,.3),(1.35,3.75,.3),(-.75,4.2,.3),(.75,4.2,.3)],.06);[t.cherub(x,z,.105,.2,q) for x,z,q in((-1.42,3.95,.6),(1.42,3.95,-.6),(-.62,4.28,.4),(.62,4.28,-.4))];t.rays(0,3.62,.3,1.45,40,.09,.09);t.cloud([(-.35,2.3,.36),(.35,2.3,.36),(0,2.2,.36)],.12);t.fig(0,2.2,2.05,.2,arms=((-.2,.7,-.27,.9),(.2,.7,.27,.9)),ph=.5,beard=1,hair=2,rays=1)
    t.cloud([(-1.15,1.72,.34),(1.15,1.72,.34)],.12);t.fig(-1.05,1.72,1.95,.2,lean=.02,arms=((-.15,.6,-.07,.52),(.16,.62,.14,.76)),mantle=1,beard=2,hair=2,turn=.8,ph=1);t.fig(1.05,1.72,1.95,.2,lean=-.02,arms=((-.16,.62,-.13,.75),(.15,.6,.05,.54)),mantle=-1,beard=2,hair=2,turn=-.8,ph=2)
    for e in(-1,1): t.cap((-1.05+e*.07,3.63),(-1.05+e*.17,3.85),.03,.012,.33)
    for e in(-1,1): t.ell(-1.22+e*.085,2.82,.085,.15,.42,.05);
    t.robe((.98,2.86),(1.2,2.5),.09,.1,.42,.06,2)
    for x,z,r in((-1.2,1.35,.5),(-.4,1.5,.45),(.45,1.45,.5),(1.2,1.3,.5),(0,1.0,.5),(-.75,.9,.4),(.75,.9,.4)): t.ell(x,z,r,r*.6,.05,.17,.018,7);t.ell(x+.3*r,z+.2*r,r*.5,r*.35,.12,.14,.012,6)
    t.kneel(-1.0,.12,1.65,.2,1,.3,(.2,.62),beard=1,hair=1);t.kneel(1.05,.12,1.65,.2,-1,1.3,(.16,.66),hair=2);t.lie(.0,.1,1.5,.3,1,.7,beard=2);[t.ell(x,.06,.3,.12,.1,.2,.02,9) for x in(-1.3,-.75,-.2,.35,.85,1.35)];return t.done(34000)
def arco(t,b=.07):
    for e in(-1,1): t.cap((e*.86,.1),(e*.86,2.5),.075,.075,b);t.cap((e*.76,2.5),(e*.96,2.5),.06,.06,b+.05)
    t.line([(.86*math.cos(i*pi/14),2.5+.62*math.sin(i*pi/14)) for i in range(15)],.075,b)
def pastores():
    t=Talla(2.1,4.1);t.plate(lambda x:np.where(x<.35,4.05-x*.4,np.where(x<.7,3.85,3.6)),.05,1.0);arco(t);[t.line([(-.78,z),(.78,z)],.02,.05,.6) for z in(1.95,2.2,2.45,2.7)];[t.cap((x,1.7),(x,2.9),.03,.03,.05) for x in(-.28,.28)];t.rays(0,3.45,.15,.85,28,.06,.06);t.cloud([(-.6,3.2,.28),(.55,3.15,.28),(0,3.02,.28)],.08);t.angel(.05,3.3,1.05,.2,1);t.line([(.42,3.42),(.62,3.3),(.82,3.38),(.95,3.24)],.075,.2,.6);t.cherub(-.68,3.42,.1,.2,.5)
    t.fig(-.62,1.35,1.55,.1,mantle=1,arms=((-.14,.58,-.02,.64),(.15,.6,.04,.66)),beard=1,hair=1,turn=.8);t.cap((-.34,1.4),(-.36,2.95),.025,.025,.25)
    t.fig(.62,1.35,1.5,.1,mantle=-1,arms=((-.15,.6,-.05,.68),(.15,.58,.03,.62)),turn=-.8,ph=1);t.cap((.88,1.3),(.86,2.85),.024,.024,.24);t.line([(.86,2.85),(.8,2.97),(.7,2.95),(.7,2.85)],.024,.24)
    t.ell(.08,1.62,.17,.22,.2,.17);t.ell(.08,1.45,.115,.11,.3,.13);[t.line([(.08+e*.13,1.77),(.08+e*.25,1.82),(.08+e*.27,1.93)],.03,.26) for e in(-1,1)];[t.ell(.08+e*.2,1.72,.09,.04,.24,.06,rot=-e*.4) for e in(-1,1)];[t.cut(.08+e*.08,1.66,.022,.06) for e in(-1,1)];[t.cut(.08+e*.04,1.43,.016,.05) for e in(-1,1)]   # ox
    t.kneel(-.5,.42,1.5,.2,1,.4,(.22,.52),veil=1,hair=0,halo=1);t.kneel(.62,.38,1.45,.2,-1,1.2,(.2,.48),beard=1)
    t.robe((-.3,.62),(.36,.62),.12,.12,.25,.14,3);t.rays(.05,.88,.1,.42,18,.3,.05);t.ell(.06,.8,.2,.075,.36,.12);t.head(-.16,.88,.075,.4);[t.cap((.05+e*.24,.2),(.05-e*.12,.66),.03,.03,.24) for e in(-1,1)];t.sheep(-.55,.06,.5,.3,1);t.sheep(.5,.05,.46,.32,-1);return t.done(21000)
def guadalupe_():   # follows the relief of the east door: four apparitions in round frames, cherubs, dove, crescent and angel
    t=Talla(3.3,4.6);t.plate(lambda x:np.where(x<.35,4.48,np.where(x<.95,4.36-(x-.35)*.3,4.08)),.05,1.58)
    for e in(-1,1): t.curl(e*.2,4.24,.15,-pi/2,-e,.1,.055,1.1);t.curl(e*.56,4.17,.13,-pi/2,-e,.09,.05,1.1);t.curl(e*.9,4.06,.1,-pi/2,-e,.08,.04,1.1)
    cz=1.95;X,Z=t.x/1.16,(t.z-cz)/1.62;a=np.hypot(X,Z);n=66;q=np.arctan2(t.z-cz,t.x)*n/(2*pi);q=np.abs(q-np.floor(q+.5));t.add(.06+.085*(1-q/.36),(q<.36)&(a<1)&(a>.3))
    for i in range(40): f=i*pi/20;t.ell(1.27*math.cos(f),cz+1.72*math.sin(f),.13,.12,.04,.07)
    t.robe((-.03,2.95),(0,.97),.22,.68,.15,.2,3,.9,.3);t.robe((0,2.62),(0,.9),.2,.37,.27,.15,8,.3,.1)
    for e in(-1,1): t.line([(e*.13,2.72),(e*.25,2.42),(e*.33,1.95),(e*.41,1.45),(e*.44,1.02)],.035,.33);t.cap((e*.27,2.42),(e*.22,2.22),.1,.095,.33);t.cap((e*.22,2.22),(e*.05,2.36),.085,.05,.38);[t.robe((e*(.38+.06*i),2.1-.35*i),(e*(.5+.05*i),1.5-.25*i),.03,.1,.24,.12,2,i) for i in range(3)]
    t.cap((-.03,2.32),(-.02,2.6),.05,.025,.46);t.cap((.03,2.32),(.01,2.58),.045,.022,.45);t.robe((.0,2.24),(.03,1.95),.03,.07,.42,.05,2);t.head(-.07,2.88,.16,.3,turn=-.35,veil=1,hair=0,crown=1);[t.cap((-.07+e*.045,3.02),(-.07+e*.06,3.2),.022,.006,.42) for e in range(-3,4)]
    for i in range(26): t.ell((-1)**i*(.47+.05*((i*7)%4)-.012*i),2.35-.05*i if i<14 else 2.6-.05*i,.02,.02,.33,.05)
    P=[(.7*math.sin(q),1.32-.46*math.cos(q)) for q in np.linspace(-1.45,1.45,21)];[t.cap(P[i],P[i+1],.03+.085*math.sin(pi*i/20),.03+.085*math.sin(pi*(i+1)/20),.3) for i in range(20)]
    t.head(0,.9,.115,.42,hair=2);t.robe((0,.8),(0,.42),.15,.24,.28,.13,5);t.cap((-.13,.76),(-.42,.94),.055,.035,.36);t.cap((.13,.76),(.42,.94),.055,.035,.36);t.wing(.14,.7,.56,-.12,-1,.2);t.wing(-.14,.7,.56,pi+.12,1,.2)
    t.ell(-.05,3.66,.1,.13,.16,.12);t.ell(-.05,3.83,.055,.055,.2,.07);t.wing(.02,3.7,.5,.3,-1,.12);t.wing(-.12,3.7,.5,pi-.3,1,.12);t.cap((-.05,3.55),(-.05,3.42),.05,.09,.1)
    def mini(x,z,k): t.rays(x,z+.42*k,.12*k,.5*k,20,.1,.03);t.robe((x,z+.72*k),(x,z),.1*k,.2*k,.12,.09*k+.02,3);t.head(x,z+.8*k,.1*k,.14,veil=1,hair=0)
    for x,z,j in((-1.16,3.45,0),(1.14,3.47,1),(-1.17,.43,2),(1.18,.43,3)):
        t.ell(x,z,.39,.39,.07,.03);t.ring(x,z,.385,.385,.045,.1,.08);[t.curl(x+.4*math.cos(f),z+.4*math.sin(f),.075,f,1,.1,.03,1) for f in(.8,2.35,3.9,5.5)]
        if j==0: t.fig(x-.17,z-.27,.48,.1);mini(x+.12,z-.18,.5)
        if j==1: [t.fig(x-.2+.12*i,z-.25+.02*i,.4,.09+.01*i,arms=(None,None),turn=.6) for i in range(3)];mini(x+.18,z-.14,.48)
        if j==2: t.kneel(x-.12,z-.27,.52,.1,1);t.fig(x+.16,z-.26,.48,.1,mantle=-1,turn=-.6)
        if j==3: t.kneel(x-.14,z-.28,.5,.1,1);mini(x+.12,z-.2,.55)
    for x,sd in((-1.16,1),(1.1,-1)):   # cherubs holding the upper frames
        t.head(x,2.86,.1,.24,turn=sd*.4,hair=2);t.cap((x,2.7),(x+sd*.03,2.42),.13,.11,.16)
        for e in(-1,1): t.cap((x+e*.11,2.72),(x+e*.25,2.86),.052,.045,.2);t.cap((x+e*.25,2.86),(x+e*.27,3.08),.045,.035,.2);t.cap((x+sd*.03+e*.05,2.4),(x+sd*.05+e*.15,2.2),.075,.06,.18);t.cap((x+sd*.05+e*.15,2.2),(x+sd*.02+e*.08,1.98),.055,.035,.18);t.ell(x+sd*.02+e*.1,1.95,.055,.035,.18,.08)
        t.robe((x-.1,2.48),(x+.16,2.3),.07,.1,.24,.06,3);t.wing(x+sd*.1,2.62,.36,pi/2-sd*1.2,sd,.1)
    for x,sd in((-1.16,1),(1.16,-1)):   # winged busts over the lower frames
        t.wing(x+.1,1.02,.36,1.0,-1,.1);t.wing(x-.1,1.02,.36,pi-1.0,1,.1);t.head(x,1.28,.11,.24,turn=sd*.5,hair=2);t.cap((x,1.1),(x,.92),.14,.12,.16);[t.cap((x+e*.13,1.1),(x+e*.17,.9),.05,.045,.2) for e in(-1,1)];t.robe((x-.2,.9),(x+.2,.9),.05,.05,.2,.06,2)
    return t.done(32000)
def sanjose_():
    t=Talla(2.4,4.6);t.plate(lambda x:np.where(x<.8,4.5-x*x*.35,4.05),.05,1.12);t.rays(0,3.2,.4,1.05,28,.07,.06);t.cloud([(-.8,3.85,.26),(.8,3.85,.26),(0,.35,.4),(-.6,.3,.34),(.6,.3,.34)],.08);t.cherub(-.8,4.05,.13,.2,.5);t.cherub(.8,4.05,.13,.2,-.5);t.cherub(-.75,.62,.12,.26,.4);t.cherub(.75,.62,.12,.26,-.4)
    t.fig(0,.55,3.1,.14,mantle=-1,n=6,arms=((-.17,.62,-.24,.7),(.15,.58,.03,.6)),beard=1,hair=2,halo=1,turn=.4);t.cap((-.76,.7),(-.72,3.6),.032,.028,.42);[t.flower(-.72+x,3.6+z,.1,.42) for x,z in((0,.18),(-.13,0),(.12,.03))]
    t.robe((.3,2.72),(.34,2.02),.14,.17,.52,.16,4);t.head(.3,2.95,.125,.58,turn=-.4,rays=1);t.arm((.4,2.65),(.56,2.6),(.62,2.8),1.3,.6);t.arm((.2,2.62),(.1,2.5),(.12,2.7),1.2,.62);return t.done(16000)
def reyes():   # clouds and a twisted column above, a row of attendants with lances, the kings before the Virgin and Child
    t=Talla(2.1,4.1);t.plate(lambda x:np.where(x<.35,4.05-x*.4,np.where(x<.7,3.85,3.6)),.05,1.0);t.cloud([(0,3.62,.36),(-.42,3.42,.3),(.42,3.42,.3),(-.78,3.28,.24),(.78,3.25,.24),(.1,3.25,.28)],.1);[t.cherub(x,z,.095,.28,q) for x,z,q in((-.3,3.66,.5),(.32,3.68,-.5),(.02,3.36,.2))]
    [t.cap((-.5+.07*math.sin(i*.9),2.35+i*.05),(-.5+.07*math.sin(i*.9+.9),2.4+i*.05),.085,.085,.12) for i in range(15)];t.cap((-.64,3.14),(-.36,3.14),.05,.05,.16);t.line([(-.9+.0*i,2.3+i*.1) for i in range(6)],.05,.08);t.line([(-.9+.38*math.sin(q),2.8+.32*(1-math.cos(q))) for q in np.linspace(0,1.5,8)],.045,.08)
    for i,x in enumerate((-.08,.12,.34,.56,.78)): t.cap((x,2.2),(x+.06*math.sin(i*2.),3.02+.05*(i%2)),.017,.017,.16);t.cap((x+.06*math.sin(i*2.),3.02+.05*(i%2)),(x+.06*math.sin(i*2.),3.16+.05*(i%2)),.035,.006,.16)
    for i,x in enumerate((-.78,-.42,-.06,.3,.64,.92)): t.fig(x,1.0,1.3,.1+.02*(i%2),mantle=(-1)**i,arms=(None,None),beard=i%3,hair=1+i%2,crown=int(i in(2,4)),turn=-.5+.2*(i%2),ph=i)
    t.robe((-.55,1.28),(-.5,.32),.2,.34,.24,.2,6,.4);t.robe((-.55,1.68),(-.55,1.15),.15,.2,.27,.19,4,1.);t.cap((-.55,.75),(-.25,.62),.15,.12,.33);t.head(-.55,1.86,.108,.36,turn=.6,veil=1,hair=0,halo=1);t.robe((-.3,1.42),(-.28,1.02),.08,.09,.46,.1,3);t.head(-.28,1.55,.08,.5,turn=.6,rays=1);t.arm((-.42,1.52),(-.36,1.22),(-.24,1.14),1.4,.42);t.arm((-.24,1.38),(-.12,1.34),(-.03,1.44),.85,.5)
    t.kneel(.3,.3,1.6,.28,-1,.4,(.24,.56),beard=2,hair=2);t.cap((-.1,1.16),(-.1,1.26),.06,.085,.46);t.fig(.8,.3,1.72,.24,mantle=1,arms=((-.15,.6,-.1,.68),(.15,.58,.06,.56)),beard=1,crown=1,turn=-.7,ph=2);t.cap((.62,1.5),(.62,1.6),.05,.075,.44);t.ell(.62,1.67,.065,.055,.44,.08)
    t.ell(.0,.2,.17,.09,.3,.16);[t.cap((e*.055,.24),(e*.07,.42),.03,.015,.35) for e in(-2,-1,0,1,2)];[t.ell(x,.1,.28,.11,.1,.2,.02,9) for x in(-.75,-.3,.3,.75)];return t.done(22000)
def escudo():   # papal tiara over crossed keys, in a plain oval on a pale panel
    t=Talla(1.8,3.3);t.plate(lambda x:np.where(x<.2,3.25,np.where(x<.52,2.78+.32*np.sqrt(np.clip(1-((x-.2)/.33)**2,0,1)),2.72)),.07,.86)
    t.ell(0,1.55,.58,.98,.07,.1);t.ring(0,1.55,.57,.97,.05,.1,.1);t.ring(0,1.55,.49,.86,.018,.15,.05)
    t.ell(0,2.02,.215,.36,.17,.15);[t.line([(x,z+.05*(1-(x/.21)**2)) for x in np.linspace(-.21,.21,7)],.028,.27) for z in(1.76,1.94,2.12)];[t.ell(x,z+.07,.022,.03,.29,.04) for z in(1.8,1.98,2.16) for x in(-.13,-.045,.045,.13)];t.ell(0,2.4,.05,.05,.24,.07);t.cap((0,2.42),(0,2.6),.018,.018,.24);t.cap((-.06,2.53),(.06,2.53),.018,.018,.24)
    for e in(-1,1):
        t.cap((-e*.27,.98),(e*.25,1.5),.036,.036,.2);[t.ring(-e*.3+dx,.94+dz,.062,.062,.024,.2,.05) for dx,dz in((-e*.03,-.05),(-e*.06,.04),(e*.04,-.08))];t.cap((e*.25,1.5),(e*.37,1.4),.05,.05,.2);t.cap((e*.19,1.44),(e*.29,1.34),.035,.035,.2);t.robe((e*.12,1.68),(e*.3,1.52),.035,.06,.16,.06,2)
        t.line([(e*(.62+.12*math.sin(q)),1.55-.75*math.cos(q)) for q in np.linspace(.35,1.5,9)],.055,.09);t.curl(e*.66,1.85,.1,-pi/2,-e,.09,.04,1);t.curl(e*.5,2.5,.12,-pi/2,e,.1,.04,1);[t.cap((e*.1,.5),(e*(.22+.12*i),.44+.09*i),.06,.02,.12) for i in range(4)]
    t.cap((0,.5),(0,.26),.11,.03,.13);t.curl(0,2.78,.1,-pi/2,1,.1,.035,1);return t.done(9000)
def placa():   # Mexican arms: the eagle on the cactus with the serpent, flags, lances and laurel
    t=Talla(2.9,4.3);t.plate(lambda x:np.where(x<1.05,3.55+.62*np.clip(1-(x/1.05)**2,0,1)**.8,3.1),.08,1.4);t.line([(x,3.72+.1*math.cos(x*3.)) for x in np.linspace(-.5,.5,9)],.03,.07);t.line([(-1.1,.42),(-1.1,3.05)],.02,.07);t.line([(1.1,.42),(1.1,3.05)],.02,.07)
    for e in(-1,1):
        for i in range(3):
            q=.5+.3*i;x1,z1=e*1.0,2.95-i*.44;t.cap((e*.3,1.7),(x1,z1),.024,.024,.1);t.cap((x1,z1),(x1+e*.1*math.cos(q),z1+.17),.07,.005,.12);t.cap((x1-e*.05,z1-.04),(x1+e*.06,z1-.07),.03,.02,.13);t.robe((x1-e*.02,z1-.05),(x1-e*.25,z1-.55),.05,.17,.09,.08,3,i)
        for i in range(8): x=e*(.18+.12*i);z=.82-.16*math.sin(i*.45)+.025*i;t.ell(x,z+.08,.095,.045,.12,.08,rot=e*.7);t.ell(x,z-.07,.095,.045,.12,.08,rot=-e*.5)
        t.line([(e*(.08+.125*i),.82-.16*math.sin(i*.45)+.025*i) for i in range(9)],.022,.13);t.cap((e*.35,.62),(e*1.05,1.12),.03,.03,.1);t.robe((e*.1,.66),(e*.35,.36),.05,.09,.12,.06,2)
    t.ell(0,.74,.1,.1,.16,.1);t.ell(0,1.95,.58,.86,.1,.1);t.ring(0,1.95,.58,.86,.06,.13,.1)
    t.ell(0,1.42,.32,.12,.17,.1,.02,8);[t.ell(x,z,rx,rz,.2,.09,rot=r) for x,z,rx,rz,r in((0,1.58,.08,.15,0),(-.15,1.6,.07,.12,.5),(.15,1.6,.07,.12,-.5),(-.25,1.72,.05,.08,.3),(.25,1.72,.05,.08,-.3))]   # rock and cactus
    t.wing(.1,2.12,.46,.95,-1,.22);t.wing(-.1,2.12,.46,pi-.95,1,.22);t.ell(0,2.0,.13,.25,.26,.17,.012,16);t.cap((0,2.2),(-.05,2.36),.075,.06,.34);t.ell(-.07,2.42,.075,.065,.35,.1);t.cap((-.12,2.42),(-.21,2.38),.03,.01,.4);t.cap((.02,1.8),(.05,1.6),.09,.12,.22);[t.cap((e*.07,1.84),(e*.1,1.7),.035,.03,.36) for e in(-1,1)]
    t.line([(-.2+.05*math.sin(i*.9)-.012*i,2.4-.055*i) for i in range(12)],.026,.36);return t.done(15000)
def puerta(w,h):   # carved timber leaves with a sunburst in the arch
    t=Talla(w,h,.02);r=w/2;sp=h-r;H=np.where(t.z<sp,np.abs(t.x)<r-.01,np.hypot(t.x,t.z-sp)<r-.01);t.add(np.full(t.x.shape,.04),H)
    n=max(1,round(r/.62));cw=(r-.1)/n;m=int(sp//.82);ch=(sp-.1)/m
    for e in(-1,1):
        for i in range(n):
            for j in range(m):
                x,z=e*(.07+cw*(i+.5)),.06+ch*(j+.5);a,b=cw/2-.05,ch/2-.05;t.line([(x-a,z-b),(x+a,z-b),(x+a,z+b),(x-a,z+b),(x-a,z-b)],.03,.035);t.ell(x,z,a*.62,b*.62,.04,.06);t.ell(x,z,a*.24,b*.24,.09,.05)
    H0=t.H.copy();t.line([(-r+.03,sp),(r-.03,sp)],.055,.05);t.rays(0,sp+.03,.3*r,.93*r,36,.05,.06);t.ell(0,sp+.03,.27*r,.27*r,.05,.09,.012,14);[t.ring(0,sp,q*r,q*r,.03,.04,.05) for q in(.33,.95)];t.H=np.where(t.z<sp-.05,H0,t.H);t.cap((0,.03),(0,sp),.045,.045,.05);t.H=np.where(H,t.H,-.4);return t.done(int(1100*w*h/4))
def busto(k):
    t=Talla(1.0,1.2);t.ell(0,.6,.46,.56,.03,.05);t.ring(0,.6,.45,.55,.045,.05,.07);t.robe((0,.52),(0,.12),.17,.27,.07,.13,5,k);t.head(0,.72,.16,.1,turn=(-1)**k*.6,beard=k%3,hair=1+k%2,halo=1);return t.done(1500)
ST=[dict(mantle=1,arms=((-.17,.62,-.17,.74),(.15,.6,.05,.55)),beard=2),dict(mantle=-1,arms=((-.15,.6,-.04,.58),(.18,.62,.2,.76)),beard=1,hair=2),dict(mantle=1,arms=((-.15,.58,-.03,.66),(.15,.58,.03,.66)),beard=0,hair=2),dict(mantle=-1,arms=((-.17,.58,-.14,.44),(.15,.6,.03,.62)),beard=2,hair=2),dict(mantle=1,arms=((-.16,.6,-.05,.56),(.17,.7,.21,.9)),beard=1),dict(mantle=-1,arms=((-.17,.66,-.2,.84),(.16,.6,.08,.5)),beard=2,hair=1)]
def santo(k,h,tris=2600):
    t=Talla(.62*h,1.04*h,.0085*h);t.ell(0,.02*h,.25*h,.05*h,.0,.3*h);t.fig(0,.03*h,.97*h,.12*h,ph=k*.9,n=5+k%2,**ST[k]);b=.27*h
    if k==0: t.cap((-.17*h,.7*h),(-.13*h,.92*h),.014*h,.014*h,b);t.ring(-.17*h,.68*h,.03*h,.03*h,.01*h,b,.02*h);t.cap((-.13*h,.92*h),(-.08*h,.9*h),.016*h,.016*h,b)      # key
    if k==1: t.cap((.2*h,.05*h),(.2*h,.86*h),.014*h,.012*h,b);t.cap((.14*h,.74*h),(.26*h,.74*h),.014*h,.014*h,b)                                                               # sword
    if k==3: t.cap((-.14*h,.06*h),(-.14*h,.8*h),.014*h,.014*h,b)
    if k in(0,1,3,5): x=.05*h if k!=1 else -.05*h;t.robe((x,.62*h),(x,.5*h),.055*h,.055*h,b+.01*h,.02*h,1)                                                                      # book
    if k==4: t.cap((.21*h,.1*h),(.21*h,1.0*h),.012*h,.012*h,b);t.cap((.15*h,.92*h),(.27*h,.92*h),.012*h,.012*h,b)                                                             # cross staff
    return t.done(tris)
_C={}
def poner(b,key,fn,x,y,z,m='talla',k=1.):
    if key not in _C:_C[key]=fn()
    V,F,C=_C[key];b.mesh(m,[(x+p[0]*k,y+p[1]*k,z+p[2]*k) for p in V],F,True);b.c.setdefault(m,[]).extend(C)
