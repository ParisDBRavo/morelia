# Landmarks remodelled from reference photographs (see CREDITS.md). Viewer facing a front sees local +x on the LEFT.
exec(open('scripts/blender_base.py',encoding='utf8').read().split("def catedral():")[0])
import math
MATS.update({'relief':((.70,.55,.46),.9,0),'red':((.50,.13,.07),.8,0),'roof':((.42,.17,.12),.95,0),'cement':((.46,.42,.39),.95,0),'gris':((.60,.55,.47),.9,0),'gtrim':((.68,.63,.55),.85,0),'mamp':((.55,.43,.34),.95,0),
'cal':((.80,.68,.56),.9,0),'patina':((.15,.17,.16),.5,.3),'gal':((.30,.235,.19),1,0),'orange':((.42,.20,.06),.6,0),'awning':((.30,.02,.05),.9,0),'cream':((.72,.62,.48),.9,0),'hedge':((.07,.19,.04),1,0),'dial':((.88,.80,.68),.4,0),'jet':((.9,.95,1),.3,0)})
B.at2=B.at;MATS.update({'talla':((.72,.57,.48),.9,0),'tallac':((.86,.76,.63),.9,0),'puerta':((.42,.19,.065),.6,0)})
sys.path.insert(0,__import__('os').path.join(__import__('os').getcwd(),'scripts'));import cathedral_reliefs as TA;from cathedral_reliefs import poner
def nicho(b,x,z,h,k,y=.0):   # saint in a round-headed niche
    w=.36*h;P=[(x+w,y+.03,z)]+[(x+w*math.cos(pi*i/12),y+.03,z+.8*h+w*math.sin(pi*i/12)) for i in range(13)]+[(x-w,y+.03,z)];b.poly('gal',P);ring(b,'trim',x,z+.8*h,w,w,.16,y,y+.24,12,True);[b.box('trim',x+e*(w+.08),y+.1,z,.16,.28,.8*h) for e in(-1,1)];b.box('trim',x,y+.25,z-.2,w*2.6,.8,.2);b.box('trim',x,y+.18,z-.4,w*1.9,.55,.2);poner(b,('s',k,h),lambda:TA.santo(k,h),x,y+.05,z)
def medalla(b,x,z,k,y=.02): poner(b,('b',k%3),lambda:TA.busto(k%3),x,y,z-.6)
def disc(b,m,x,z,rx,rz,y,n=20,z0=0,top=False):
    k=n; P=[(x+rx*math.cos((pi if top else 2*pi)*i/k),y,z+rz*math.sin((pi if top else 2*pi)*i/k)) for i in range(k+(1 if top else 0))];b.poly(m,P)
def ring(b,m,x,z,rx,rz,w,y0,y1,n=20,top=False):
    A=pi if top else 2*pi
    for i in range(n):
        a,c=A*i/n,A*(i+1)/n;p=lambda t,k,y:(x+(rx+k)*math.cos(t),y,z+(rz+k)*math.sin(t))
        b.poly(m,[p(a,0,y1),p(a,w,y1),p(c,w,y1),p(c,0,y1)]);b.poly(m,[p(a,0,y0),p(a,0,y1),p(c,0,y1),p(c,0,y0)]);b.poly(m,[p(a,w,y1),p(a,w,y0),p(c,w,y0),p(c,w,y1)])
def oval(b,x,z,rx,rz,m='trim'): disc(b,'shade',x,z,rx,rz,.05);ring(b,m,x,z,rx,rz,.35,0,.28)
def relief(b,x,z,w,h,seed=1,m='relief',d=.38,oval_=False,y=.12):
    R=random.Random(seed);N=[(R.uniform(-.42,.42)*w,R.uniform(.06,.94)*h,R.uniform(.025,.06)*min(w,h)+.05,R.uniform(.45,1)) for _ in range(int(26+14*w*h**.5))];N=[(p*g,q,e,t) for p,q,e,t in N for g in(-1,1)];nx=max(10,int(w/.13));nz=max(10,int(h/.13));V=[];F=[]
    for j in range(nz+1):
        for i in range(nx+1):
            u,v=-w/2+w*i/nx,h*j/nz
            if oval_: a=2*u/w;c=2*v/h-1;k=math.sqrt(max(0,1-c*c*.96));u*=k
            q=min(1,sum(s*math.exp(-((u-p)**2+(v-r)**2)/(2*e*e)) for p,r,e,s in N));V.append((x+u,y+(0 if i in(0,nx) or j in(0,nz) else d*q),z+v))
    for j in range(nz):
        for i in range(nx): a=j*(nx+1)+i;F.append((a+1,a,a+nx+1,a+nx+2))
    b.mesh(m,V,F,True)
def statue(b,x,z,h,m='relief'):
    with b.at(x,.3,z): b.box('trim',0,-.1,-.25,h*.45,.6,.25);b.lathe(m,0,0,[(h*.16,0),(h*.13,h*.3),(h*.11,h*.5),(h*.15,h*.68),(h*.06,h*.8),(h*.085,h*.9),(.01,h)],8)
def balcony(b,x,z,w,d=.9,m='trim'):
    b.box(m,x,d/2,z-.32,w,d,.2);b.box(m,x,d*.4,z-.5,w*.86,d*.7,.18)
    for zz in(.08,.98): b.box('iron',x,d-.06,z+zz,w,.06,.06);[b.box('iron',x+s*(w/2-.03),d/2,z+zz,.06,d,.06) for s in(-1,1)]
    n=max(4,int(w/.24))
    for i in range(n+1): b.box('iron',x-w/2+.03+(w-.06)*i/n,d-.06,z-.1,.035,.035,1.1)
def vent(b,x,z,w,h,top='lintel',bal=0,bars=False,m='trim',fr=.32,wood='orange',awn=False,arc=False):
    """window or French window; top: lintel | ped | arc | canopy | none"""
    zt=z+h
    if fr:
        for s in(-1,1): b.box(m,x+s*(w/2+fr/2),.1,z-.1,fr,.3,h+.1)
        b.box(m,x,.1,zt,w+2*fr,.3,fr)
        if not bal: b.box(m,x,.16,z-.35,w+2*fr+.2,.5,.25)
    b.poly('shade' if bars else 'glass',[(x+w/2,.05,z),(x-w/2,.05,z),(x-w/2,.05,zt),(x+w/2,.05,zt)])
    if bars:
        n=max(3,int(w/.28))
        for i in range(1,n): b.box('iron',x-w/2+w*i/n,.1,z,.045,.045,h)
        for i in range(1,max(3,int(h/.45))): b.box('iron',x,.1,z+h*i/max(3,int(h/.45)),w,.045,.045)
    else:
        for e,ww in((-w/2+.07,.14),(0,.12),(w/2-.07,.14)): b.box(wood,x+e,.09,z,ww,.08,h)
        for f in(.0,.72,.955): b.box(wood,x,.09,z+h*f,w,.08,.13)
        b.box(wood,x,.08,z,w,.07,h*.24)
    if top=='lintel': b.box(m,x,.22,zt+fr+.25,w+2*fr+.6,.6,.2);b.box(m,x,.15,zt+fr,w+2*fr+.2,.4,.25)
    if top=='canopy': b.box(m,x,.5,zt+fr+.7,w+2.4,1.3,.28);b.box(m,x,.35,zt+fr+.4,w+1.9,.9,.3);b.box(m,x,.2,zt+fr,w+.9,.5,.4)
    if top in('ped','arc'):
        W=w/2+fr+.4;zz=zt+fr+.1;b.box(m,x,.25,zz,2*W,.6,.18);zz+=.18
        P=[(-W,0),(0,W*.55),(W,0)] if top=='ped' else [(-W*math.cos(pi*i/10),W*.6*math.sin(pi*i/10)) for i in range(11)]
        b.poly(m,[(x+p[0],.3,zz+p[1]) for p in P[::-1]])
        for p,q in zip(P,P[1:]): b.poly(m,[(x+p[0],.58,zz+p[1]+.16),(x+q[0],.58,zz+q[1]+.16),(x+q[0],0,zz+q[1]+.16),(x+p[0],0,zz+p[1]+.16)]);b.poly(m,[(x+p[0],.58,zz+p[1]-.05),(x+q[0],.58,zz+q[1]-.05),(x+q[0],.58,zz+q[1]+.16),(x+p[0],.58,zz+p[1]+.16)])
    if awn: b.poly('awning',[(x+w/2+.25,.1,zt+.35),(x-w/2-.25,.1,zt+.35),(x-w/2-.25,1.15,zt-.55),(x+w/2+.25,1.15,zt-.55)]);[b.poly('awning',[(x+s*(w/2+.25),.1,zt+.35),(x+s*(w/2+.25),1.15,zt-.55),(x+s*(w/2+.25),.1,zt-.55)]) for s in(-1,1)]
    if bal: balcony(b,x,z,bal)
def portal(b,x,w,h,z=0,m='trim',wood='wood'):
    with b.at(x,0,0): door(b,w,h,z)
def arcwin(b,x,z,w,h,m='trim',bal=0):
    sp=h-w/2;C=[(x+w/2,.05,z)]+[(x+w/2*math.cos(pi*i/12),.05,z+sp+w/2*math.sin(pi*i/12)) for i in range(13)]+[(x-w/2,.05,z)];b.poly('glass',C);ring(b,m,x,z+sp,w/2,w/2,.35,0,.3,12,True)
    for s in(-1,1): b.box(m,x+s*(w/2+.175),.12,z,.35,.32,sp)
    for e in(-w/6,w/6): b.box('iron',x+e,.08,z,.06,.05,h*.92)
    for i in range(1,4): b.box('iron',x,.08,z+sp*i/3.3,w,.05,.06)
    b.box(m,x,.2,z-.3,w+1.1,.6,.3)
    if bal: balcony(b,x,z,bal)
def pils(b,xs,z,h,w=.6,d=.42,m='trim',mm=None):
    for x in xs: b.box(m,x,d/2,z,w,d,h);b.box(m,x,d/2,z,w*1.35,d*1.5,h*.09);b.box(m,x,d/2,z+h*.93,w*1.4,d*1.6,h*.07);[b.box(m,x+e*w*.3,d+.02,z+h*.12,w*.14,.08,h*.78) for e in(-1,1)]
def band(b,x,z,w,k=1,m='trim'): b.box(m,x,.2*k,z,w,.5*k,.22*k);b.box(m,x,.32*k,z+.22*k,w+.3*k,.78*k,.24*k);b.box(m,x,.42*k,z+.46*k,w+.6*k,1.0*k,.16*k);return z+.62*k
def gable(b,x,P,z,m='cantera',d=.9,t='trim'):
    """gable from a silhouette [(x,z)...] going from local -x to +x"""
    b.poly(m,[(x+p[0],0,z+p[1]) for p in P[::-1]]);b.poly(m,[(x+p[0],-d,z+p[1]) for p in P])
    for p,q in zip(P,P[1:]):
        v=lambda c,y,e:(x+c[0],y,z+c[1]+e);b.poly(t,[v(p,.38,.22),v(q,.38,.22),v(q,-d-.1,.22),v(p,-d-.1,.22)]);b.poly(t,[v(p,.38,-.14),v(q,.38,-.14),v(q,.38,.22),v(p,.38,.22)]);b.poly(t,[v(p,0,-.14),v(q,0,-.14),v(q,.38,-.14),v(p,.38,-.14)])
def rl(b,x0,y0,x1,y1,z,pinh=0,step=5,k=1.):
    L=math.dist((x0,y0),(x1,y1));a=math.atan2(y1-y0,x1-x0)
    with b.at(x0,y0,z,a):
        b.box('trim',L/2,0,0,L,.4*k,.18*k);b.box('trim',L/2,0,.95*k,L,.42*k,.16*k);n=max(2,int(L/(.72*k)))
        for i in range(n): b.lathe('trim',L*(i+.5)/n,0,[(.08*k,.18*k),(.15*k,.4*k),(.07*k,.75*k),(.1*k,.95*k)],5)
        if pinh:
            m=max(1,round(L/step))
            for i in range(m+1): b.box('trim',L*i/m,0,0,.6*k,.6*k,1.15*k);b.pin(L*i/m,0,1.1*k,pinh)
def stage(b,x,y,z,w,h,sides=4,nop=1,aw=.5,z0=.06,sp=None,m='cantera',t='trim',k=.6,rect=False,rail_=True,bell=True,pins=1.8,fp=0,rot=0):
    """bell stage: arched (or square-headed) openings through each side; w across flats"""
    fw=w if sides==4 else w*math.tan(pi/sides);pw=fw/nop;o=pw*aw;hb=h*z0;H=h-hb;s=sp or (H*.8-o/2)
    for i in range(sides):
        a=rot+i*2*pi/sides;n=(math.cos(a),math.sin(a))
        with b.at(x+n[0]*w/2,y+n[1]*w/2,z,a-pi/2):
            if hb: b.box(m,0,-.25,0,fw,.5,hb)
            for j in range(nop):
                cx=-fw/2+pw*(j+.5)
                with b.at(cx,0,hb):
                    b.arch(m,pw,H,o,(H*.86 if rect else s),.12*w,None,10,rise=(.02 if rect else None))
                    if rect: b.box(t,0,.08,H*.87,o*1.35,.3,.22*k+.1)
                    else: ring(b,t,0,s,o/2,o/2,.16*k+.08,0,.16,10,True)
                    for e in(-1,1): b.box(t,e*(o/2+.09),.05,0,.18,.2,s if not rect else H*.86)
                    if rail_: b.box('trim',0,.05,.75*k+.1,o*1.05,.16,.12);[b.box('trim',-o/2+o*(q+.5)/5,.03,0,.09,.09,.8*k) for q in range(5)]
            es=[-fw/2+pw*j for j in range(nop+1)]
            for e in es: e=max(-fw/2+.26*k,min(fw/2-.26*k,e));b.box(t,e,.12,0,.55*k,.34*k+.1,h);b.box(t,e,.14,h*.9,.75*k,.5*k+.1,h*.1);b.box(t,e,.14,0,.75*k,.5*k+.1,h*.06)
            if fp: b.poly(t,[(fp*math.cos(pi*q/8),.45*k+.2,h+.8*k+fp*.45*math.sin(pi*q/8)) for q in range(9)]);[b.poly(t,[(fp*math.cos(pi*q/8),.45*k+.2,h+.8*k+fp*.45*math.sin(pi*q/8)),(fp*math.cos(pi*(q+1)/8),.45*k+.2,h+.8*k+fp*.45*math.sin(pi*(q+1)/8)),(fp*math.cos(pi*(q+1)/8),-.6,h+.8*k+fp*.45*math.sin(pi*(q+1)/8)),(fp*math.cos(pi*q/8),-.6,h+.8*k+fp*.45*math.sin(pi*q/8))]) for q in range(8)]
    c=1/math.cos(pi/sides);R=w/2*c;ro=rot+pi/sides
    b.lathe('shade',x,y,[(R*.8,z+.05),(.01,z+.05)],sides,ro,False);b.lathe(m,x,y,[(R*.99,z+h-.3),(.01,z+h-.3)],sides,ro,False)
    if bell: r=min(1.1,o*.42);zb=z+hb+s*.42;b.lathe('bronze',x,y,[(r,zb),(r*.8,zb+r*.35),(r*.6,zb+r*1.1),(r*.35,zb+r*1.5),(.02,zb+r*1.6)],12);b.box('wood',x,y,zb+r*1.55,.14,w*.8,.14)
    z1=z+h;b.lathe(t,x,y,[(R,z1),(R+.3*k,z1),(R+.3*k,z1+.28*k),(R+.75*k,z1+.32*k),(R+.75*k,z1+.62*k),(R+1.0*k,z1+.66*k),(R+1.0*k,z1+.85*k),(.01,z1+.86*k)],sides,ro,False)
    if pins:
        for i in range(sides): a=ro+i*2*pi/sides;b.pin(x+(R+.25*k)*math.cos(a),y+(R+.25*k)*math.sin(a),z1+.85*k,pins)
    return z1+.86*k
def tbase(b,x,y,w,h,m='cantera',bands=(),wins=(),k=1.,z0=-3):
    b.box(m,x,y,z0,w,w,h-z0);b.box('trim' if m=='cantera' else m,x,y,z0,w+.4,w+.4,-z0+1)
    for z in bands: b.box('trim',x,y,z,w+.5,w+.5,.3);b.box('trim',x,y,z+.3,w+.8,w+.8,.22)
    for i,(dx,dy,a) in enumerate(FACES):
        with b.at(x+dx*w/2,y+dy*w/2,0,a):
            for wx,wz,ww,wh in wins: b.box('trim',wx,.02,wz-.15,ww+.35,.12,wh+.3);b.poly('shade',[(wx+ww/2,.1,wz),(wx-ww/2,.1,wz),(wx-ww/2,.1,wz+wh),(wx+ww/2,.1,wz+wh)])
    return b.cornice(x,y,h,w,w,k=k)
def cap(b,x,y,z,r,m,top,h=None,n=8,lan=True,ribs=False,pins=0):
    h=h or r;b.dome(m,x,y,z,r,h,24 if n>8 else 8,pi/8 if n<=8 else 0,n>8);zt=z+h*.97;l=r*.22
    if ribs:
        for i in range(8):
            a=i*pi/4+pi/8
            for t in range(8): p,q=t*pi/18,(t+1)*pi/18;limb(b,'trim',(x+r*1.01*math.cos(p)*math.cos(a),y+r*1.01*math.cos(p)*math.sin(a),z+h*1.01*math.sin(p)),(x+r*1.01*math.cos(q)*math.cos(a),y+r*1.01*math.cos(q)*math.sin(a),z+h*1.01*math.sin(q)),.13,.13,4)
    if lan: b.lathe('trim',x,y,[(l*1.3,zt-.1),(l*1.3,zt+l*.5),(l*.85,zt+l*.6),(l*.8,zt+l*2),(l*1.3,zt+l*2.1),(l*1.2,zt+l*2.4),(l*.5,zt+l*3),(.03,zt+l*3.9)],8);zt+=l*3.6
    b.cross(x,y,zt,1.7,'iron','y')
exec(open('scripts/blender_base.py',encoding='utf8').read().split("def ball(")[1].split("def tarascas")[0].join(['def ball(','']))
def cupola(b,x,y,z,r,dh,m,top,win='sq',base='cantera',ribs=False,pins=1.6,lm='trim',lr=.2,lh=2.4,lcap=None,flat=.92):
    """octagonal drum, dome, lantern"""
    R=r/math.cos(pi/8);b.lathe(base,x,y,[(R,z-1),(R,z+dh)],8,pi/8,False);b.lathe('trim',x,y,[(R,z+dh),(R+.35,z+dh+.05),(R+.35,z+dh+.35),(R+.75,z+dh+.4),(R+.75,z+dh+.7),(r*.9,z+dh+.72)],8,pi/8,False)
    fw=2*r*math.tan(pi/8)
    for i in range(8):
        a=i*pi/4
        with b.at(x+r*math.cos(a),y+r*math.sin(a),z,a-pi/2):
            for e in(-1,1): b.box('trim',e*(fw/2-.2),.08,0,.42,.26,dh)
            if win=='sq': w=fw*.36;h=dh*.52;b.box('trim',0,.05,dh*.24,w+.6,.2,h+.5);b.poly('shade',[(w/2,.17,dh*.29),(-w/2,.17,dh*.29),(-w/2,.17,dh*.29+h),(w/2,.17,dh*.29+h)])
            elif win=='ov': oval(b,0,dh*.52,fw*.24,dh*.22)
        a+=pi/8
        if pins: b.pin(x+(R+.1)*math.cos(a),y+(R+.1)*math.sin(a),z+dh+.7,pins)
    z0=z+dh+.7;b.dome(m,x,y,z0,r*.95,r*flat,32,0,True,10)
    if ribs:
        for i in range(8):
            a=i*pi/4+pi/8;f=lambda t:(x+r*.96*math.cos(t)*math.cos(a),y+r*.96*math.cos(t)*math.sin(a),z0+r*flat*1.01*math.sin(t))
            for t in range(8): limb(b,'trim',f(t*pi/18),f((t+1)*pi/18),.16,.16,4)
    zt=z0+r*flat*.97;l=r*lr;hh=l*lh
    b.lathe('trim',x,y,[(l*1.4,zt-.2),(l*1.4,zt+.35)],8,pi/8,False);stage(b,x,y,zt+.35,l*1.8,hh,8,1,.55,0,m='cantera' if lm=='trim' else lm,k=.22,rail_=False,bell=False,pins=.0)
    zz=zt+.35+hh+.2;b.dome(lcap or m,x,y,zz,l*1.0,l*1.05,12);b.lathe('trim',x,y,[(l*.2,zz+l),(l*.28,zz+l*1.25),(.03,zz+l*1.6)],8);b.cross(x,y,zz+l*1.5,1.7,'iron','y');return zz
def buttress(b,x,y,h,w=1.2,d=1.4,m='cantera'): b.box(m,x,y,-3,w,d,h+3);b.pin(x,y,h,1.9)
def urn(b,x,y,z,h): b.box('trim',x,y,z,h*.42,h*.42,h*.2);b.lathe('trim',x,y,[(h*.1,z+h*.2),(h*.24,z+h*.36),(h*.26,z+h*.5),(h*.13,z+h*.62),(h*.18,z+h*.7),(h*.06,z+h*.8),(.01,z+h)],8)
def gate(b,w,h=6.2,open_=True):
    for s in(-1,1):
        x=s*(w/2+.75);b.box('trim',x,0,-1,1.9,1.9,2.2);b.box('cantera',x,0,1.2,1.45,1.45,h-1.9);b.cornice(x,0,h-.7,1.45,1.45,k=.55)
        for e in(-.42,-.14,.14,.42):
            for y in(-.75,.75): b.box('trim',x+e,y,1.6,.13,.08,h-2.7)
        urn(b,x,0,h-.25,2.0)
    H=h-1.5;b.box('iron',0,0,H,w,.12,.12)
    for r in(.35,.68,1): 
        for i in range(14): a,c=pi*i/14,pi*(i+1)/14;R=w/2*r;limb(b,'iron',(R*math.cos(a),0,H+R*math.sin(a)*1.05),(R*math.cos(c),0,H+R*math.sin(c)*1.05),.05,.05,4)
    for i in range(1,16): a=pi*i/16;limb(b,'iron',(.15*w*math.cos(a),0,H+.15*w*math.sin(a)),(w/2*math.cos(a),0,H+w/2*math.sin(a)*1.05),.03,.03,4)
    zt=H+w/2*1.05
    for i in range(12): a,c=2*pi*i/12,2*pi*(i+1)/12;limb(b,'iron',(.42*math.cos(a),0,zt+.8+.8*math.sin(a)),(.42*math.cos(c),0,zt+.8+.8*math.sin(c)),.05,.05,4)
    b.cross(0,0,zt+1.5,.9,'iron')
    if open_:
        for s in(-1,1):
            for i in range(8): b.box('iron',s*(w/2-.05),-.2-w/2*i/8,.1,.05,.05,H-.1)
def catedral():
    b=B();C='cantera'
    b.box(C,0,-3,-1.5,57,84,1.6)
    b.box(C,0,-8,0,29.4,54,13.2);b.cornice(0,-8,13.2,29.4,54,k=.6);b.box(C,0,-7,0,14.4,72.6,19.6);b.cornice(0,-7,19.6,14.4,72.6,k=.7);b.box(C,0,-5.6,0,30.4,13.8,20);b.cornice(0,-5.6,20,30.4,13.8,k=.7)
    for sx in(-1,1):
        x=sx*14.7;rl(b,x,19,x,1.6,13.7,1.9,4.4);rl(b,x,-12.8,x,-35,13.7,1.9,4.4);x=sx*7.3;rl(b,x,24,x,1.6,20.2,2.2,5.5);rl(b,x,-12.8,x,-43,20.2,2.2,5.5)
        for y in(20,15,10,5,-16,-22,-28,-34): b.box(C,sx*8,y,13.2,1.7,1.2,6)
        for y in(17.5,12.5,7.5,-19,-25,-31):
            with b.at(sx*7.2,y,0,-sx*pi/2): b.box('trim',0,.02,15,2.4,.2,2.4);b.poly('shade',[(.85,.14,15.3),(-.85,.14,15.3),(-.85,.14,17),(.85,.14,17)])
        for y in(-17,-23,-30):
            with b.at(sx*14.7,y,0,-sx*pi/2): b.poly('shade',[(.8,.05,10.4),(-.8,.05,10.4),(-.8,.05,11.9),(.8,.05,11.9)]);b.box('trim',0,.04,10.1,2.2,.2,.3)
        # transept portal
        with b.at(sx*15.2,-5.6,0,-sx*pi/2):
            for e in(-1,1): b.box(C,e*5.75,.35,0,2.3,.9,20.9);b.box('trim',e*5.75,.35,20.9,2.8,1.3,.6);urn(b,e*5.75,.2,21.4,2.8);b.box('trim',e*6.6,.55,0,.3,.7,20.9);b.box('trim',e*4.9,.55,0,.3,.7,20.9)
            portal(b,0,3.3,6.6);poner(b,('D',2),lambda:TA.puerta(3.3,6.6),0,.045,0,'puerta');pils(b,(-4,-2.7,2.7,4),0,7.7);band(b,0,7.9,9.2);pils(b,(-3.9,-2.2,2.2,3.9),8.7,6.2,.5);poner(b,('tr',sx),TA.guadalupe_ if sx>0 else TA.sanjose_,0,.05,9.5,'tallac');[b.box('trim',e*3.05,.08,z0,.75,.1,h0) for e in(-1,1) for z0,h0 in((9.6,2.2),(12.1,2.2),(2.2,2.2),(4.8,2.2))];oval(b,0,16.1,1.45,.9);band(b,0,14.9,9.0,.6);poner(b,('P',),TA.placa,0,.14,17.45,'tallac',.8);pils(b,(-3.6,-2.2,2.2,3.6),17.4,2.6,.45)
            gable(b,0,[(-4.5,0),(-4,1.1),(-2.4,1.5),(-1.6,2.7),(0,3.3),(1.6,2.7),(2.4,1.5),(4,1.1),(4.5,0)],20.6);urn(b,0,-.2,24.1,2.3)
        # side chapels with their tiled domes, and the lower annexes
        b.box(C,sx*20.8,12.5,0,12.4,17,9.4);b.cornice(sx*20.8,12.5,9.4,12.4,17,k=.55);cupola(b,sx*20.8,14.6,9.8,4.1,3.2,'azul',22.4,'ov',pins=1.3,lr=.22)
        with b.at(sx*27,12.5,0,-sx*pi/2):
            for x in(-5.6,0,5.6): vent(b,x,5.2,1.3,2.2,'none',0,x!=0,fr=.2)
        rl(b,sx*27,4.2,sx*15.2,4.2,10,1.5,5)
    for x0,x1,h in((-25,-14.7,9.6),(14.7,17.4,9.6)): b.box(C,(x0+x1)/2,-31.4,0,x1-x0,24,h);b.cornice((x0+x1)/2,-31.4,h,x1-x0,24,k=.5)
    with b.at(-25,-31.4,0,pi/2):
        for x in(-9,-5.4,-1.8,1.8,5.4,9): vent(b,x,5.2,1.3,2.5,'lintel',1.9);vent(b,x,1.3,1.1,1.6,'none',0,True,fr=.2)
    rl(b,-25,-19.6,-25,-43.2,10,1.5,5);b.box(C,0,-43.3,0,40,.6,10)
    cupola(b,0,-5.6,20.4,7.1,5.2,'azul',40,'sq',pins=2.1,lr=.2,lh=2.2,flat=.82)
    # main front between the towers
    b.box(C,0,29,0,19.4,10.2,21.2);b.box(C,0,29,19,10.4,9,4.6)
    with b.at(0,34.1,0):
        for s in(-1,1):   # great square piers
            b.box(C,s*5.05,.45,-1,1.5,1.6,25.1);b.box('trim',s*5.05,.45,-1,2,2.1,2.4);b.cornice(s*5.05,.45,24,1.5,1.6,k=.45);urn(b,s*5.05,.4,24.3,3.4)
            for z in(8.4,17.7): b.box('trim',s*5.05,.45,z,1.9,2,.45)
            for e in(-.45,.45): b.box('trim',s*5.05+e,1.28,1.8,.16,.1,6.2);b.box('trim',s*5.05+e,1.28,9.6,.16,.1,7.8);b.box('trim',s*5.05+e,1.28,18.6,.16,.1,5)
        portal(b,0,3.8,7.1);poner(b,('D',0),lambda:TA.puerta(3.8,7.1),0,.045,0,'puerta');pils(b,(-3.95,3.95),0,7.7,.32);[nicho(b,s*3.12,2.5,2.0,(4+s)%6) for s in(-1,1)];[medalla(b,s*3.12,6.2,s+1) for s in(-1,1)];band(b,0,8,8.7);b.box('trim',0,.12,7.45,8,.3,.5)
        poner(b,('T',),TA.transfiguracion,0,.06,9.9);pils(b,(-3.8,-2.2,2.2,3.8),9.2,7.7,.42)
        for s in(-1,1): nicho(b,s*3,10.5,2.4,1+s);medalla(b,s*3,14.9,s+2);nicho(b,s*3,19.3,2.2,4+s)
        band(b,0,17.3,8.7,.8);disc(b,'gal',0,19.0,1.15,1.15,.06,28);ring(b,'trim',0,19.0,1.15,1.15,.3,0,.42,28);ring(b,'trim',0,19.0,1.45,1.45,.12,0,.26,28);b.box('trim',0,.12,18.0,.24,.1,1.9);b.box('trim',0,.12,19.1,1.0,.1,.24);b.box('trim',0,.3,18.0,.6,.45,.14);poner(b,('b',1),lambda:TA.busto(1),0,.16,18.1);pils(b,(-3.95,-1.95,1.95,3.95),17.9,5.2,.3);poner(b,('P',),TA.placa,0,.08,20.45,'tallac')
        gable(b,0,[(-4.3,0),(-4.1,.9),(-3,1.1),(-2.2,.7),(-1.9,2.1),(-1.2,2.9),(0,3.3),(1.2,2.9),(1.9,2.1),(2.2,.7),(3,1.1),(4.1,.9),(4.3,0)],23.4,d=1.2);urn(b,0,-.2,26.9,2.9)
        for s in(-1,1):
            x=s*7.75;portal(b,x,2.5,5.7);poner(b,('D',1),lambda:TA.puerta(2.5,5.7),x,.045,0,'puerta');pils(b,(x-1.75,x+1.75),0,6.4,.42);band(b,x,8,3.9,.8);b.box('trim',x,.12,6.6,3.6,.4,.3);poner(b,('A',s),TA.pastores if s>0 else TA.reyes,x,.06,8.75);oval(b,x,14.35,.85,1.2);ring(b,'trim',x,14.35,1.2,1.55,.12,0,.18);pils(b,(x-1.75,x+1.75),8.75,7.3,.36);band(b,x,16.2,3.9,.8);poner(b,('e',),TA.escudo,x,.05,16.95,'tallac');pils(b,(x-1.75,x+1.75),16.9,3.5,.32);band(b,x,20.4,3.9,.7)
            gable(b,x,[(-1.9,0),(-1.6,.8),(-.9,1),(-.7,1.9),(0,2.3),(.7,1.9),(.9,1),(1.6,.8),(1.9,0)],21.1);urn(b,x,-.2,23.5,1.9);poner(b,('b',1),lambda:TA.busto(1),x,.42,21.35);[urn(b,x+e*1.9,-.1,21.1,1.4) for e in(-1,1)]
    for sx in(-1,1):
        x,y,w=sx*16.2,27.9,13.2
        z=tbase(b,x,y,w,26.6,bands=(11,),wins=((-2.6,4.6,.75,1.0),(-2.6,15,.75,1.0),(3.6,21.6,.7,.9)),k=1.25)
        # clock stage
        w1=11.4;b.box('trim',x,y,z,w1+.8,w1+.8,.7);b.box(C,x,y,z,w1,w1,6.2);b.box('trim',x,y,z+4.9,w1+.5,w1+.5,.35)
        for dx,dy,a in FACES:
            with b.at(x+dx*w1/2,y+dy*w1/2,z,a):
                disc(b,'shade',0,3,1.02,1.02,.2,24);disc(b,'dial',0,3,.62,.62,.23,24);[limb(b,'gold',(.7*math.cos(t*pi/6),.24,3+.7*math.sin(t*pi/6)),(.93*math.cos(t*pi/6),.24,3+.93*math.sin(t*pi/6)),.035,.035,4) for t in range(12)];ring(b,'trim',0,3,1.0,1.0,.3,0,.4,24);limb(b,'iron',(0,.3,3),(.05,.3,3.75),.05,.03,4);limb(b,'iron',(0,.3,3),(-.5,.3,2.75),.05,.03,4)
                for i in range(16):
                    t=i*pi/8;q=(2.25,1.95)[i%2];P=[(rr*math.cos(t+(.07*math.sin(j*2.1) if i%2 else 0)),.14,3+rr*math.sin(t+(.07*math.sin(j*2.1) if i%2 else 0))) for j,rr in enumerate((1.3,1.3+(q-1.3)*.33,1.3+(q-1.3)*.66,q))];[limb(b,'trim',P[j],P[j+1],.17-.05*j,.12-.045*j+.01,4) for j in range(3)]
                for e in(-1,1): b.box('trim',e*(w1/2-.8),.1,.7,1.5,.35,4.2);b.box('trim',e*3,.1,.7,.6,.3,4.2)
        z=b.cornice(x,y,z+6.2,w1,w1,k=.6)
        w2=10.2;h2=11.3;z=stage(b,x,y,z,w2,h2,4,1,.31,.05,sp=5.6,k=1.05,pins=2.6,fp=2.1,rail_=True)
        zb=z-h2-.9
        for dx,dy,a in FACES:
            with b.at(x+dx*w2/2,y+dy*w2/2,zb,a):
                for e in(-1,1): pils(b,(e*2.5,),.4,h2-.6,.55,.4);[poner(b,('t',k),lambda k=k:TA.santo(k,1.7,700),e*3.55,.12,zz) for zz,k in((.75,((e+1)//2+2*(dx!=0))%6),(6.9,((e+1)//2+3+(dy<0))%6))];[b.box('trim',e*3.55,.2,zz-.22,1.2,.6,.22) for zz in(.75,6.9)];disc(b,'shade',e*3.55,4.9,.48,.48,.06,10,0,True);b.poly('shade',[(e*3.55+.48,.06,3.7),(e*3.55-.48,.06,3.7),(e*3.55-.48,.06,4.9),(e*3.55+.48,.06,4.9)]);balcony(b,e*3.55,3.75,1.5,.5);pass
                balcony(b,0,.5,4.2,1.0);b.box('trim',0,.25,9,3.6,.6,.35)
        z=stage(b,x,y,z,7.6,7.6,8,1,.5,.08,k=.62,pins=1.7,fp=.0)
        b.lathe(C,x,y,[(3.4,z),(3.4,z+.9),(2.9,z+1)],8,pi/8,False);z=stage(b,x,y,z+1,4.9,3.3,8,1,.42,.12,k=.42,pins=1.0,bell=False)
        b.dome('trim',x,y,z,2.35,2.2,8,pi/8,False);b.lathe('trim',x,y,[(.62,z+2.1),(.5,z+2.7),(.8,z+2.9),(.5,z+3.3),(.05,z+4)],8);b.lathe('gold',x,y,[(.02,z+3.9),(.3,z+4.2),(.02,z+4.5)],10);b.cross(x,y,z+4.4,66.8-z-4.4,'iron');print('tower top before cross',z+4.4)
    X0,X1,Y0,Y1=-46,46,-51,45
    def fence(ax,ay,bx,by,gates):
        L=math.dist((ax,ay),(bx,by));a=math.atan2(by-ay,bx-ax)
        with b.at(ax,ay,0,a):
            cuts=[0]
            for g in gates:
                with b.at(g,0,0,pi): gate(b,4.4)
                cuts+=[g-3.9,g+3.9]
            cuts.append(L)
            for x0,x1 in zip(cuts[::2],cuts[1::2]):
                if x1-x0<1: continue
                n=max(1,round((x1-x0)/4.8));m=(x1-x0)/n
                for i in range(n+1): b.box('trim',x0+m*i,0,-1,.8,.8,4);b.box('trim',x0+m*i,0,3,1.05,1.05,.25);urn(b,x0+m*i,0,3.2,1.2)
                for i in range(n):
                    x=x0+m*(i+.5);b.box(C,x,0,-1,m,.5,1.7);[b.box('iron',x,0,z,m,.05,.06) for z in(.95,2.6)]
                    for j in range(1,13): b.box('iron',x0+m*i+m*j/13,0,.7,.035,.035,2.2)
    fence(X0,Y1,X1,Y1,(33.4,46,58.6));fence(X1,Y0,X0,Y0,());fence(X1,Y1,X1,Y0,(50.6,));fence(X0,Y0,X0,Y1,(45.4,))
    return b
def nave(b,L,W,H,m='cantera',dome=None,wins=True,skip=0,butt=True):
    b.box(m,0,0,-3,W,L,H+3);b.cornice(0,0,H,W,L,k=.55);n=max(2,int(L/8))
    for s in(-1,1):
        for i in range(skip,n+1):
            if butt: b.box(m,s*(W/2+.35),L/2-1-(L-2)*i/n,-3,1.1,1.5,H*.9+3);b.pin(s*(W/2-.2),L/2-1-(L-2)*i/n,H+.45,1.7)
        for i in range(skip,n):
            with b.at(s*W/2,L/2-1-(L-2)*(i+.5)/n,0,-s*pi/2): b.box('trim',0,.03,H*.6,2.3,.2,3.1);b.poly('glass',[(.8,.15,H*.6+.3),(-.8,.15,H*.6+.3),(-.8,.15,H*.6+2.7),(.8,.15,H*.6+2.7)])
def mask(b,x0,x1,H,m,fn,d=.45,z0=-3):
    """a photo-based front laid over a plain neighbouring building"""
    with b.at((x0+x1)/2,0,0): b.box(m,0,-d/2+.02,z0,x1-x0,d,H-z0);fn(b,x1-x0,H);band(b,0,H,x1-x0,.6)
def sanagustin():
    b=B();M='mamp';L=37.4
    with b.at(0,0,0,pi/2):
        nave(b,L-1,14.6,13,M,skip=1);cupola(b,0,-10,13.2,4.4,2.8,'red',24,'sq',M,pins=0)
        with b.at(0,L/2,0):
            gable(b,0,[(-7.4,0),(-7.4,.2),(-6.2,1),(0,6.2),(6.2,1),(7.4,.2),(7.4,0)],13,M,1);b.box(M,0,-.52,-3,14.8,1,16)
            for s in(-1,1): b.box(M,s*6.9,.45,-3,1.3,1.4,13.4+3);b.lathe('trim',s*6.9,.45,[(.75,13.4),(.6,13.9),(.02,14.5)],8)
            portal(b,0,3.2,5.4,wood='orange')
            for s in(-1,1):
                for x in(2.35,4.1): b.lathe('trim',s*x,.4,[(.42,0),(.42,.7),(.3,.8),(.28,5.2),(.42,5.5),(.42,5.8)],10)
                statue(b,s*3.22,2,1.8);oval(b,s*3.22,4.7,.45,.6)
            band(b,0,5.9,9.6,.9);[urn(b,s*4.1,.4,6.5,1.7) for s in(-1,1)]
            arcwin(b,0,8,1.7,3.1);pils(b,(-1.7,1.7),7.8,3.8,.4);band(b,0,11.8,4.6,.7);niche(b,0,12.9,2.1);b.box('trim',-1.1,.12,12.7,.35,.4,2.9);b.box('trim',1.1,.12,12.7,.35,.4,2.9);gable(b,0,[(-1.6,0),(0,1.1),(1.6,0)],15.6,d=.3)
        # tall bell tower (north) and the small belfry (south)
        x,y=11.3,L/2-4.1;z=tbase(b,x,y,8.2,14.2,M,(),((0,8,.7,1.1),),.75);b.box('cantera',x,y,z,7.4,7.4,2);z=b.cornice(x,y,z+2,7.4,7.4,k=.4)
        z=stage(b,x,y,z,7,6.2,4,2,.42,.04,k=.6,pins=0);b.box('cantera',x,y,z,6.5,6.5,1.1);z=stage(b,x,y,z+1.1,6.2,4.4,4,1,.32,.05,rect=True,k=.5,pins=1.2)
        z=stage(b,x,y,z,4.9,3.4,8,1,.5,.1,k=.4,pins=.8,bell=False);cap(b,x,y,z,2.2,'red',41,1.9,ribs=True)
        x,y=-6.6,L/2-2.7;b.box(M,x,y,-3,5,5,20);z=b.cornice(x,y,17,5,5,k=.35);z=stage(b,x,y,z,4.6,4.2,4,1,.46,.05,m=M,k=.45,pins=1.1);b.box('trim',x,y,z,1.2,.6,1.2);urn(b,x,y,z+1.1,1.1)
        def conv(b,L,H):
            n=9;p=L/n
            for i in range(n+1): b.lathe('trim',-L/2+p*i if 0<i<n else (-L/2+.4 if i==0 else L/2-.4),.55,[(.42,-1),(.42,.6),(.28,.7),(.26,4.2),(.42,4.5)],8)
            b.box('trim',0,.5,4.5,L,1.1,.5);b.box('trim',0,.6,5,L,1.4,.25)
            for i in range(n):
                x=-L/2+p*(i+.5);portal(b,x,2.1,3.7);b.box('trim',x,.05,8,1.5,.2,1.7);b.poly('shade',[(x+.5,.17,8.3),(x-.5,.17,8.3),(x-.5,.17,9.4),(x+.5,.17,9.4)])
        with b.at(0,L/2-.2,0): mask(b,-42.4,-9.2,12.2,M,conv)
    return b
def sanfrancisco():
    b=B();L=50
    with b.at(0,0,0,pi/2):
        nave(b,L-1,14.4,15.2,'mamp',skip=1);cupola(b,0,-13,15.4,4.9,2.6,'blanco',29,'none','mamp',pins=0,lr=.2)
        with b.at(0,L/2,0):
            b.box('cantera',0,-.52,-3,14.6,1,18.2);band(b,0,15.2,14.6,.7);b.box('trim',0,.1,7.6,14.4,.35,.35)
            portal(b,0,3.2,5.2);ring(b,'relief',0,3.6,2.0,2.0,.7,0,.35,16,True)
            for x in(-5.2,-3.5,3.5,5.2): b.lathe('trim',x,.5,[(.5,0),(.5,1),(.34,1.1),(.3,2.2),(.38,3),(.28,5.2),(.46,5.6),(.46,5.9)],10)
            for s in(-1,1): statue(b,s*4.35,2,1.9);relief(b,s*4.35,6.9,1.4,.8,4);disc(b,'relief',s*2.6,5.6,.5,.5,.25)
            band(b,0,5.9,12,.8);vent(b,0,9.4,2.1,2.9,'none',fr=.4);pils(b,(-1.95,1.95),9,3.9,.4);band(b,0,13,5.2,.55)
            ring(b,'trim',0,13.4,1.9,1.3,.3,0,.35,14,True);disc(b,'relief',0,13.4,1.9,1.3,.15,14,top=True)
        x,y=12.4,L/2-5.2;z=tbase(b,x,y,10,17.4,'cantera',(7.6,),((0,12,.7,1.3),(0,3,1,2)),.8)
        b.box('cantera',x,y,z,8.6,8.6,1.2);z=stage(b,x,y,z+1.2,8.2,6.4,4,1,.32,.06,k=.75,pins=1.9);z=stage(b,x,y,z,6.7,6.2,8,1,.52,.1,k=.55,pins=1.5);cap(b,x,y,z,2.9,'cement',40,2.6,ribs=True)
    return b
def sanjose():
    b=B();L=47
    with b.at(0,0,0,pi/2+.06):
        nave(b,L-1,16,17,skip=1);b.box('cantera',0,-9.6,-3,25,14,18.5);b.cornice(0,-9.6,15.5,25,14,k=.5);cupola(b,0,-9.6,17.2,6,3.6,'azul',35,'sq',pins=1.6)
        with b.at(0,L/2,0):
            b.box('cantera',0,-.52,-3,14.2,1,21.8)
            portal(b,0,3.8,7.2);pils(b,(-6.2,-5.1,-3.9,-2.8,2.8,3.9,5.1,6.2),0,8.4,.55,.55);band(b,0,8.7,14,1)
            arcwin(b,0,10.4,2.4,4);pils(b,(-6.1,-5,-3.7,-2.6,2.6,3.7,5,6.1),9.5,4.9,.5,.45);band(b,0,14.6,14,.9)
            relief(b,0,15.4,2.2,2.8,31);pils(b,(-5.9,-4.7,-3.3,-2.1,2.1,3.3,4.7,5.9),15.3,3.2,.42,.4);band(b,0,18.6,14,.8)
            gable(b,0,[(-2.6,0),(-2.2,1),(-1.5,1.3),(-1.3,2.7),(0,3.5),(1.3,2.7),(1.5,1.3),(2.2,1),(2.6,0)],19.2);disc(b,'dial',0,21,.85,.85,.2);ring(b,'trim',0,21,.85,.85,.22,0,.35);urn(b,0,-.2,22.9,2)
            for x in(-6.2,-4.7,-3.3,3.3,4.7,6.2): urn(b,x,0,19.2,1.7)
        for s in(-1,1):
            x,y=s*12.2,L/2-5.2;z=tbase(b,x,y,10.6,17.6,'cantera',(8.7,),((0,3.6,1,1.6),),1.0)
            b.box('cantera',x,y,z,9,9,.8);z=stage(b,x,y,z+.8,8.6,5.6,4,2,.4,.08,k=.62,pins=0);z=stage(b,x,y,z,7.7,5.2,4,2,.4,.1,k=.56,pins=0);z=stage(b,x,y,z,6.8,4.5,4,2,.38,.1,k=.5,pins=1.5,fp=1.1);cap(b,x,y,z,2.6,'cantera',45,1.9,16)
        for i in range(8): b.box('trim',0,L/2+1.5+(7-i)*.5-1.75+.0,-1.6+.2*i-.1,36,3.5+(7-i)*1.0,.2)
    return b
def compania():
    b=B();L=43
    with b.at(0,0,0,-pi/2):
        nave(b,L-1,15.6,13.4,'mamp',skip=1);cupola(b,-1.5,-9,13.6,6.2,3.4,'red',30,'ov','mamp',pins=0,lr=.24,lh=3.2,lcap='red',flat=.8)
        with b.at(0,L/2,0):
            b.box('cantera',0,-.52,-3,8.2,1,17);gable(b,0,[(-4.1,0),(-3.6,.8),(0,6.6),(3.6,.8),(4.1,0)],14,d=1);relief(b,0,14.5,3.2,3.9,41,'relief',.45,True);relief(b,0,14.3,5.2,.9,43,'relief',.3);oval(b,0,17.2,.55,.65)
            portal(b,0,2.9,5.4,wood='orange');pils(b,(-3.1,-2.1,2.1,3.1),0,6.2,.45);band(b,0,6.4,7.4,.8);arcwin(b,0,8.2,1.9,3.4);pils(b,(-3,-1.9,1.9,3),7.2,5.2,.42);band(b,0,12.6,7.4,.8);urn(b,0,-.2,20.8,1.6)
        for s in(-1,1):
            x,y=s*7.4,L/2-3.4;z=tbase(b,x,y,6.8,15,'mamp',(8.6,),((0,11,.6,.6),),.6);b.box('cantera',x,y,z,6.4,6.4,1);z=b.cornice(x,y,z+1,6.4,6.4,k=.35)
            z=stage(b,x,y,z,6.1,5.4,4,2,.44,.03,k=.5,pins=1.5);z=stage(b,x,y,z,5,3.8,8,1,.5,.08,k=.42,pins=1.1);b.lathe('red',x,y,[(2.7,z),(1.7,z+1.3),(.6,z+2.2),(.3,z+2.5)],8,pi/8,False);b.lathe('trim',x,y,[(.35,z+2.4),(.5,z+2.8),(.03,z+3.4)],8);b.cross(x,y,z+3.3,1.9,'iron','y')
    return b
def monjas():   # long side faces Av. Madero (south); tower at the west end
    b=B();W=16;L=69
    with b.at(0,0,0,pi):   # local +x = west
        b.box('cantera',-4.5,-W/2,-3,L,W,17.4);b.cornice(-4.5,-W/2,14.4,L,W,k=.6)
        cupola(b,-21,-W/2,14.6,5.4,4.6,'blanco',33,'sq',pins=1.9,lr=.24,lh=2.8,lm='trim')
        for x in(23,-3.4,-17,-30,-38): b.box('cantera',x,.3,-3,1.5,1.3,17.2);b.box('trim',x,.3,14.2,1.9,1.7,.3)
        for x,z in((-10,8.6),(-24,8.6),(20,9),(-34,8.6)): b.box('trim',x,.02,z-.3,3,.16,4);b.poly('shade',[(x+1.1,.14,z),(x-1.1,.14,z),(x-1.1,.14,z+3.4),(x+1.1,.14,z+3.4)])
        for i,x in enumerate((11,.9)):
            w=8;b.box('cantera',x,.25,-3,w,.7,17.4)
            with b.at(x,.6,0):
                gable(b,0,[(-4,0),(-4,2.1),(-3,3.3),(-1.4,4.9),(1.4,4.9),(3,3.3),(4,2.1),(4,0)],14.4,d=1.4)
                portal(b,0,2.7,5.2);pils(b,(-3.3,-2.2,2.2,3.3),0,6,.5,.5);relief(b,0,6.2,5.6,.8,50+i);band(b,0,7.1,7.6,.85)
                vent(b,0,8.6,1.9,2.7,'none',fr=.45);pils(b,(-3.2,-2,2,3.2),7.8,5,.45,.45);band(b,0,13,7.6,.85);niche(b,0,14.4,2.4);pils(b,(-2.6,-1.5,1.5,2.6),13.7,3,.36);b.box('trim',0,.2,17.1,4.6,.6,.25);disc(b,'relief',0,18.1,.7,.6,.2)
        for s in range(5): b.box('trim',6,1.4+(4-s)*.22,-1+s*.2,24,2.4+(4-s)*.45,.2)
        x,y=34.5,-4.8;z=tbase(b,x,y,8.6,17.2,'cantera',(9.6,),((0,12.5,.6,.9),),.7);b.box('cantera',x,y,z,7.8,7.8,1.4);z=b.cornice(x,y,z+1.4,7.8,7.8,k=.4)
        z=stage(b,x,y,z,7.2,5.8,4,2,.42,.08,k=.55,pins=1.2);z=stage(b,x,y,z,6.5,5.2,4,2,.4,.08,rect=True,k=.52,pins=1.8)
        b.lathe('cantera',x,y,[(2.7,z),(2.7,z+1.2),(2.2,z+1.3),(1.5,z+3.4),(1.7,z+3.6),(1.1,z+4),(.6,z+6.6),(.75,z+6.8),(.1,z+8)],8,pi/8,False)
        for i in range(8): a=i*pi/4+pi/8;b.pin(x+2.1*math.cos(a),y+2.1*math.sin(a),z+1.3,1.7);b.pin(x+1.35*math.cos(a),y+1.35*math.sin(a),z+3.6,1.3)
        b.cross(x,y,z+7.9,1.2,'iron')
    return b
def santarosa():   # twin portals face the garden (south)
    b=B();W=12;L=44.4;H=12.6
    with b.at(0,0,0,pi):
        b.box('mamp',14.6,-W/2,-3,15.2,W,H+3);b.box('cantera',-7.6,-W/2,-3,29.2,W,H+3);b.cornice(0,-W/2,H,L,W,k=.55)
        for x in(7.9,-7.2,-17.6): b.box('cantera',x,.35,-3,1.5,1.4,H+3.3);b.cornice(x,.35,H+.3,1.5,1.4,k=.3);urn(b,x,.35,H+.5,2.6)
        for x,z in((15,5.8),(-19.8,7)): b.box('trim',x,.02,z-.4,2.7,.16,3.8);b.poly('glass',[(x+.95,.14,z),(x-.95,.14,z),(x-.95,.14,z+3),(x+.95,.14,z+3)])
        cupola(b,-12.4,-W/2,H+.2,4.9,4.2,'blanco',29,'sq',ribs=True,pins=2,lr=.26,lh=2.2,lm='trim',flat=.86)
        with b.at(.3,.25,0):
            b.box('cantera',0,-.37,-3,13.8,.7,H+3)
            for s in(-1,1):
                x=s*3.6;portal(b,x,2.7,5.0,wood='orange');pils(b,(x-2.35,x+2.35),0,5.6,.6,.5);relief(b,x,5.75,4.6,.55,60+s,d=.2);band(b,x,6.3,6.2,.75);relief(b,x,7,3,.95,62+s,d=.3)
                vent(b,x,8.6,1.7,2.3,'none',fr=.4);pils(b,(x-2.5,x-1.75,x+1.75,x+2.5),7,4.9,.42,.42);[relief(b,x+e*1.22,8.4,.35,2.6,64+s,d=.15) for e in(-1,1)];band(b,x,H-.4,6.4,.7)
                gable(b,x,[(-3.1,0),(-3.1,.9),(-2.3,1.2),(-1.5,2.4),(-.9,3.4),(0,3.7),(.9,3.4),(1.5,2.4),(2.3,1.2),(3.1,.9),(3.1,0)],H+.1);relief(b,x,H+.35,4.4,2.6,66+s,d=.25)
                for e in(-1,1): ring(b,'relief',x+e*1.05,H+1.35,.72,.8,.2,.2,.5,16);statue(b,x+e*1.05,H+.8,1.1)
                urn(b,x,-.2,H+4,2.2)
            b.box('cantera',0,.45,-3,1.3,1.3,H+3.6);b.cornice(0,.45,H+.6,1.3,1.3,k=.3);statue(b,0,H+1.1,2.6,'trim')
    return b
def guadalupe():
    b=B();L=62
    with b.at(0,0,0,pi/2):
        nave(b,L-1,15.6,14.6,skip=1);cupola(b,0,-19,14.8,6.2,4.6,'red',34,'sq',pins=1.7,lr=.22)
        with b.at(0,L/2,0):
            b.box('cantera',0,-.52,-3,16.4,1,17.6);gable(b,0,[(-4.6,0),(-1.5,5.3),(-1.4,6.6),(1.4,6.6),(1.5,5.3),(6.2,.3),(8.2,.2),(8.2,0)],14.6,d=1.1);urn(b,0,-.2,21.3,2.2);urn(b,7.6,-.2,14.9,1.9)
            portal(b,0,3.4,5.8);pils(b,(-3.3,-2.4,2.4,3.3),0,6.6,.5,.5);band(b,0,6.9,8,.8)
            arcwin(b,0,8.9,1.9,3.5);pils(b,(-1.8,1.8),8.3,4.7,.4);band(b,0,8.2,5.4,.5);[(relief(b,s*2.9,8.9,1.3,2.6,70+s,oval_=True),urn(b,s*2.9,.3,7.6,1.4)) for s in(-1,1)];band(b,0,13.2,5.2,.6)
            niche(b,0,15.4,1.9);[relief(b,s*1.75,15.1,1.4,2.1,72+s) for s in(-1,1)];b.box('trim',0,.2,14.7,5.4,.6,.25);b.box('trim',0,.15,18.2,2.9,.5,.25);relief(b,0,18.9,1.9,1.6,75)
        x,y=-11.1,L/2-3.6;z=tbase(b,x,y,7.2,14.6,'cantera',(),((0,2.6,1,1.5),(1.2,9.6,.5,.6)),.6);b.box('cantera',x,y,z,6.6,6.6,2.4);z=b.cornice(x,y,z+2.4,6.6,6.6,k=.3)
        z=stage(b,x,y,z,6.3,4.6,4,2,.42,.03,k=.5,pins=0);rail(b,x,y,z,6.8,.95);z=stage(b,x,y,z,5.1,3.5,8,1,.42,.06,k=.42,pins=0,rail_=False)
        cap(b,x,y,z,2.4,'cantera',37,2.1,lan=False)
        for i in range(8): a=i*pi/4+pi/8;b.pin(x+2.6*math.cos(a),y+2.6*math.sin(a),z,1.2)
        def esc(b,L,H):
            n=7;p=L/n
            for i in range(n): x=-L/2+p*(i+.5);vent(b,x,1.6,1.4,3,'none',m='gtrim',wood='wood');vent(b,x,7,1.4,3,'lintel',m='gtrim',wood='wood')
            pils(b,[-L/2+p*i+(.5 if i==0 else -.5 if i==n else 0) for i in range(n+1)],0,H,.6,.3,'gtrim');b.box('gtrim',0,.2,5.8,L,.5,.4)
        with b.at(0,L/2-.6,0): mask(b,-52,-14.8,11.6,'gris',esc)
    return b
# ---------- palaces on their real plots
PAL=json.load(open('data/pal.json'))
def shell(k,H,wall='cantera',roof='roof',fr={},patio=None,zf=None,side=True,cop='trim',par=.9):
    from mathutils.geometry import tessellate_polygon
    b=B();R=PAL[k]['rings'];zf=max(PAL[k]['dz'])*.5+.05 if zf is None else zf
    V=[[Vector((x,y,0)) for x,y in r] for r in R];T=tessellate_polygon(V);P=[(p.x,p.y,H-par) for r in V for p in r];b.mesh(roof,P,[t if (Vector(P[t[1]])-Vector(P[t[0]])).cross(Vector(P[t[2]])-Vector(P[t[0]])).z>0 else t[::-1] for t in T])
    for ri,r in enumerate(R):
        for i in range(len(r)):
            p,q=r[i],r[(i+1)%len(r)];L=math.dist(p,q)
            if L<.4: continue
            a=math.atan2(p[1]-q[1],p[0]-q[0]);n=(-math.sin(a),math.cos(a));d=('N' if n[1]>.7 else 'S' if n[1]<-.7 else 'E' if n[0]>.7 else 'W')
            with b.at((p[0]+q[0])/2,(p[1]+q[1])/2,0,a):
                if ri and patio and L>5: patio(b,L,H,zf)
                elif not getattr(fr.get(d),'open',False) or ri or L<14: b.poly(wall,[(L/2,0,-6),(-L/2,0,-6),(-L/2,0,H),(L/2,0,H)])
                b.box(cop,0,-.1,H-.05,L+.3,.75,.25)
                if not ri:
                    f=fr.get(d)
                    if f and L>14: f(b,L,H)
                    elif side and L>9:
                        m=max(1,round(L/6.5))
                        for j in range(m): x=-L/2+L*(j+.5)/m;vent(b,x,1.9,1.2,2,'none',0,True,fr=.25);vent(b,x,H*.58,1.2,2.1,'none',fr=.25)
        if ri: b.poly('cement',[(x,y,zf) for x,y in (r if sum(a[0]*c[1]-c[0]*a[1] for a,c in zip(r,r[1:]+r[:1]))>0 else r[::-1])])
    return b
def arcade(n1=1,m='cantera',back='gal',pw=3.7,up=True,upwin=False,f1=.47):
    def f(b,L,H,zf):
        n=max(2,round(L/pw));w=L/n;h1=(H-zf)*f1
        for i in range(n):
            x=-L/2+w*(i+.5)
            with b.at(x,0,zf): b.arch(m,w,h1,w*.8,h1*.86-w*.4,1.9,back,10);ring(b,'trim',0,h1*.86-w*.4,w*.4,w*.4,.18,0,.12,10,True);b.box('wood',0,-1.85,0,1.2,.1,2.6)
            if up:
                with b.at(x,0,zf+h1): b.arch(m,w,H-zf-h1,w*.8,h1*.78-w*.4,1.9,back,10);ring(b,'trim',0,h1*.78-w*.4,w*.4,w*.4,.16,0,.12,10,True);b.box('iron',0,-.2,.95,w*.8,.05,.07);[b.box('iron',-w*.4+w*.8*(q+.5)/9,-.2,0,.035,.035,.95) for q in range(9)]
            else: b.poly(m,[(x+w/2,0,zf+h1),(x-w/2,0,zf+h1),(x-w/2,0,H),(x+w/2,0,H)]);vent(b,x,zf+h1+1.9,1.3,1.9,'lintel',fr=.25)
        b.box('trim',0,.1,zf+h1-.12,L,.35,.3)
        for i in range(n+1): x=max(-L/2+.2,min(L/2-.2,-L/2+w*i));b.box('trim',x,.05,zf+h1*.86-w*.4-.2,w*.26,.3,.25)
    return f
def corner(b,x,y,z,k=1.):   # little open turret with a scrolled crown (Palacio de Gobierno)
    for ex in(-1,1):
        for ey in(-1,1): b.box('trim',x+ex*.8*k,y+ey*.8*k,z,.55*k,.55*k,2.2*k)
    b.box('trim',x,y,z,2.5*k,2.5*k,.3*k);b.box('trim',x,y,z+2.2*k,2.6*k,2.6*k,.35*k);b.lathe('trim',x,y,[(1.2*k,z+2.5*k),(1.75*k,z+3.2*k),(1.7*k,z+3.7*k),(1.0*k,z+4.1*k),(.45*k,z+4.3*k),(.3*k,z+4.9*k),(.45*k,z+5.1*k),(.02,z+5.8*k)],8,pi/8)
def gobierno():
    H=12.4
    def S(b,L,H):
        b.box('trim',0,.1,-2,L+.2,.35,3.6);b.box('trim',0,.15,6.25,L+.3,.5,.4);n=7;p=(L-3)/n;X=[-L/2+1.5+p*(i+.5) for i in range(n)]
        for i,x in enumerate(X):
            if i==3: continue
            vent(b,x,1.5,1.6,2.9,'lintel',2.5);vent(b,x,7.1,1.7,3.0,'lintel',3.3)
        for i in range(n+1):
            x=-L/2+1.5+p*i
            for e in(-.75,.75):
                if abs(x+e)<L/2: b.box('trim',x+e,.14,1.6,.75,.34,4.6);b.box('trim',x+e,.14,6.65,.75,.34,H-6.7);b.box('cantera',x+e,.3,2,.4,.1,3.8);b.box('cantera',x+e,.3,7,.4,.1,H-7.4);urn(b,x+e,-.1,H+.55,2.2)
        band(b,0,H,L+.4,.9)
        b.box('wood',0,.1,-.5,3,.2,5.3)
        for s in(-1,1): b.box('trim',s*1.85,.2,-1,.7,.5,6)
        b.box('trim',0,.25,4.8,4.6,.7,.5)
        for i in range(5):
            for j in range(8): b.box('orange',-1.2+.6*i,.22,.1+.58*j,.42,.08,.4)
        b.box('cal',0,-.05,6.7,6.4,.13,H-6.7);vent(b,0,7.1,1.8,3.1,'arc',5.6,wood='orange');gable(b,0,[(-3.3,0),(-3.1,1.2),(-2.3,1.8),(-1.5,3),(-.7,3.7),(0,3.9),(.7,3.7),(1.5,3),(2.3,1.8),(3.1,1.2),(3.3,0)],H+.4,'cal');relief(b,0,H+1.1,1.6,2.1,81,oval_=True);[ring(b,'trim',s*2.1,H-.6,.55,.55,.2,.2,.45) for s in(-1,1)];urn(b,0,-.2,H+4.5,2.4);b.box('iron',.9,-.6,H,.08,.08,9)
        for s in(-1,1): corner(b,s*(L/2-1.2),-1.2,H+.4)
    return shell('gobierno',H,fr={'S':S},patio=arcade(),roof='cement')
def clavijero():
    H=12.6
    def E_(b,L,H):
        b.box('trim',0,.12,-6,L+.2,.4,6.9);b.box('trim',0,.12,6.6,L+.2,.45,.35);band(b,0,H,L,.7);c=-(34.4-32.2)+0
        xc=-L/2+98.9 # portal is 98.9 m from the north end; local +x runs south
        p=5.1;i=-19
        while i<20:
            x=xc+p*i;i+=1
            if abs(x)>L/2-2: continue
            if i-1==0: continue
            if x<L/2-8: urn(b,x+p/2,-.1,H+.4,1.9);limb(b,'trim',(x,.2,H-.2),(x,1.9,H-.05),.13,.11,6)
            b.poly('shade',[(x+.7,.06,2.3),(x-.7,.06,2.3),(x-.7,.06,4.6),(x+.7,.06,4.6)]);[b.box('iron',x-.7+.28*q,.1,2.3,.05,.05,2.3) for q in range(1,5)];[b.box('iron',x,.1,2.3+.46*q,1.4,.05,.05) for q in range(1,5)];b.box('trim',x,.12,2.05,1.9,.4,.22)
            vent(b,x,8.1,1.3,2.3,'lintel',wood='blanco',fr=.3);disc(b,'trim',x,7.72,1.0,-.75,.22,10,top=True)
        with b.at(xc,0,0):
            b.poly('shade',[(1.35,.08,-1),(-1.35,.08,-1),(-1.35,.08,5.2),(1.35,.08,5.2)])
            for s in(-1,1): b.box('trim',s*1.65,.25,-2,.6,.6,7.2);b.box('trim',s*2.25,.18,-2,.5,.4,7.6);b.box('trim',s*1.9,.18,6.6,.6,.45,6.4)
            b.box('trim',0,.25,5.2,3.9,.6,.6);b.box('trim',0,.5,5.9,5.4,1.1,.4);vent(b,0,8.1,1.3,2.5,'arc',wood='blanco');gable(b,0,[(-2.6,0),(-2.3,1),(-1.6,1.4),(-1.3,3),(-.6,3.4),(0,3.5),(.6,3.4),(1.3,3),(1.6,1.4),(2.3,1),(2.6,0)],H+.4);relief(b,0,H+.8,1.7,2.3,83,oval_=True);b.box('iron',0,-.6,H,.08,.08,8)
    b=shell('clavijero',H,fr={'E':E_},patio=arcade(up=False,pw=4.7),roof='cement')
    x,y=-3.5,-31;b.box('cantera',x,y,-3,6.6,6.6,H+3.4);z=b.cornice(x,y,H+.4,6.6,6.6,k=.5);z=stage(b,x,y,z,4.9,5,4,1,.4,.06,k=.55,pins=1.2);z=stage(b,x,y,z,4.1,4.1,4,1,.38,.08,k=.48,pins=1);cap(b,x,y,z,1.7,'cantera',31,1.5)
    x,y=-22.9+0,-2.8;zf=.5;b.lathe('trim',x,y,[(4.4,zf-.3),(4.4,zf+1),(4.6,zf+1.1),(4.0,zf+1.1),(4,zf+.3)],8,pi/8,False);b.lathe('water',x,y,[(4,zf+.8),(.01,zf+.8)],8,pi/8);b.lathe('trim',x,y,[(.6,zf),(.4,zf+1.8),(1.5,zf+2.3),(1.5,zf+2.4),(.3,zf+2.4),(.25,zf+3.3),(.8,zf+3.6),(.2,zf+3.6),(.02,zf+4.6)],12);return b
def virrey():
    H=14.2
    def fa(b,L,H):
        b.box('trim',0,.1,-2,L+.1,.3,2.9);b.box('trim',0,.14,5.1,L+.2,.4,.35);b.box('trim',0,.1,9.9,L+.1,.3,.28);band(b,0,H,L,.8);n=max(5,round(L/4.6));p=L/n
        for i in range(n):
            x=-L/2+p*(i+.5);big=i==n//2
            vent(b,x,.1,2.2 if big else 1.4,3.7 if big else 3,'none',wood='wood',awn=big);vent(b,x,5.9,1.3,2.8,'lintel',2.3,awn=True,wood='wood');vent(b,x,10.7,1.2,1.7,'none',awn=True,wood='wood',fr=.25)
        for s in(-1,1): b.box('trim',s*(L/2-.5),.12,.8,1,.35,H-.8)
    return shell('virrey',H,fr={'N':fa,'E':fa},side=False)
def museo():
    H=11.2
    def fa(b,L,H):
        b.box('trim',0,.1,-3,L+.1,.3,3.5);b.box('trim',0,.14,5.3,L+.2,.45,.3);band(b,0,H,L,.9);n=max(4,round(L/4.6));p=L/n
        for i in range(n):
            x=-L/2+p*(i+.5);c=i==n//2;vent(b,x,.1,2.1 if c else 1.4,3.9 if c else 3.2,'none',wood='wood',fr=.42);vent(b,x,6,1.4,2.9,'canopy',2.9,wood='wood')
            limb(b,'trim',(x+p/2,.2,H-.1),(x+p/2,1.7,H+.05),.12,.1,6);b.box('trim',x,.15,4.4,1.8,.35,.6)
            if c: gable(b,x,[(-2.4,0),(-2,1.1),(-1.2,1.6),(-.8,2.6),(0,3),(.8,2.6),(1.2,1.6),(2,1.1),(2.4,0)],H+.5);relief(b,x,H+.8,1.6,1.7,85)
        for s in(-1,1): pils(b,(s*(L/2-.6),),-1,H+1,1.0,.5)
    return shell('museo',H,fr={'N':fa,'E':fa},patio=arcade(pw=3),side=False)
def justicia():
    H=12.6
    def N(b,L,H):
        p=3.15;n=5;Wc=n*p
        for i in range(n):
            x=-Wc/2+p*(i+.5);b.box('gris',x,0,5,p,.7,.8)
            with b.at(x,.6,-.4): b.arch('gris',p,5.6,p*.68,3.4,3.2,'gal',10,rise=p*.26)
            with b.at(x,.6,0): b.box('gtrim',-p/2,.1,-1,.9,.5,4.2);b.box('gtrim',-p/2,.15,3.1,1.2,.7,.4);b.box('gtrim',-p/2,.1,3.5,.7,.5,1.3)
            with b.at(x,.55,0): arcwin(b,0,6.6,1.6,3.6,'gtrim');ring(b,'gtrim',0,9.4,1.25,1.25,.25,0,.35,12,True)
        b.box('gris',0,.25,5.2,Wc,.6,H-5.2)
        with b.at(0,.6,0): b.box('gtrim',Wc/2,.1,-1,.9,.5,5.8)
        e=(L-Wc)/2
        for s in(-1,1):
            x=s*(Wc/2+e/2);b.box('gris',x,.3,-2,e,.6,H+2)
            with b.at(x,.6,0): b.poly('shade',[(1.8*math.cos(pi*q/10),.04,2.6+1.5*math.sin(pi*q/10)) for q in range(11)]+[(-1.8,.04,-.5),(1.8,.04,-.5)]);ring(b,'gtrim',0,2.6,1.8,1.5,.4,0,.3,12,True);vent(b,0,6.9,1.7,2.9,'arc',m='gtrim');pils(b,(-e/2+.45,e/2-.45),5.8,H-6.2,.6,.35,'gtrim');b.box('gtrim',0,.25,6.1,2.6,.6,.5)
        with b.at(0,.6,0):
            band(b,0,5.2,L,.7,'gtrim');b.box('gtrim',0,.12,H-1.5,L,.3,.2);band(b,0,H,L,1,'gtrim');rl(b,-L/2+.4,-.1,-3.4,-.1,H+.6,0,4,.9);rl(b,3.4,-.1,L/2-.4,-.1,H+.6,0,4,.9)
            for x in(-L/2+1,-L/2+2.2,-L/2+6.6,-L/2+7.8,-4.6,4.6,L/2-7.8,L/2-6.6,L/2-2.2,L/2-1): b.box('gtrim',x,-.1,H+.6,.7,.7,1.1);urn(b,x,-.1,H+1.6,1.6)
            gable(b,0,[(-3.3,0),(-3,1.3),(-2.4,1.6),(-2.2,3.4),(-1.6,4.4),(-.7,5),(0,5.2),(.7,5),(1.6,4.4),(2.2,3.4),(2.4,1.6),(3,1.3),(3.3,0)],H+.6,'gris',.9,'gtrim');ring(b,'gtrim',0,H+3.3,1.25,1.25,.3,0,.35);relief(b,0,H+2.3,1.7,2,87,'gtrim');b.box('iron',0,-.5,H+5,.07,.07,6)
    N.open=True
    return shell('justicia',H,'gris',fr={'N':N},patio=arcade(m='gris',pw=3.2),roof='cement',cop='gtrim',side=False)
def nicolas():
    H=12
    def fa(b,L,H):
        b.box('trim',0,.1,-4,L+.1,.3,4.7);b.box('trim',0,.16,5.6,L+.2,.5,.4);band(b,0,H,L,.9);n=max(5,round(L/4.7));n+=1-n%2;p=L/n
        for i in range(n):
            x=-L/2+p*(i+.5);c=i==n//2;vent(b,x,.3,2.3 if c else 1.5,4.1 if c else 3.4,'none',0,not c,wood='wood',fr=.55);vent(b,x,6.4,1.5,2.9,'ped',p*.95 if c else 2.9,wood='orange',fr=.4)
            if c: gable(b,x,[(-3,0),(-2.8,1.2),(-1.9,1.7),(-1.3,2.7),(0,3.2),(1.3,2.7),(1.9,1.7),(2.8,1.2),(3,0)],H+.5);relief(b,x,H+.8,1.8,1.9,89);urn(b,x,-.2,H+3.8,2);b.box('iron',x+.6,-.5,H,.07,.07,8)
        pils(b,[max(-L/2+.4,min(L/2-.4,-L/2+p*i)) for i in range(n+1)],.7,4.9,.6,.3);pils(b,[max(-L/2+.4,min(L/2-.4,-L/2+p*i)) for i in range(n+1)],6,H-6,.6,.3)
    return shell('nicolas',H,'mamp',fr={'S':fa,'W':fa},patio=arcade(pw=3.1),roof='cement',side=False)
def federal():
    H=13.4;m='gtrim'
    def S(b,L,H):
        b.box(m,0,.12,-3,L+.2,.4,4.3);b.box(m,0,.16,6.6,L+.3,.55,.35);b.box(m,0,.12,7.3,L+.2,.4,.22);b.box(m,0,.1,H-1.1,L+.1,.35,.25);band(b,0,H,L,1.15,m);n=13;p=L/n
        for i in range(n):
            x=-L/2+p*(i+.5);D=i in(0,6,12)
            if D: b.box('wood',x,.1,-.4,2.4,.2,5);[b.box(m,x+s*1.45,.2,-1,.6,.5,5.9) for s in(-1,1)];b.box(m,x,.25,4.7,3.8,.6,.5)
            else: vent(b,x,1.7,1.3,2.8,'lintel',m=m,fr=.35)
            arcwin(b,x,7.9,1.5,3,m,4.2 if D else 2.7);b.poly(m,[(x+1.5,.3,11.1),(x-1.5,.3,11.1),(x-1.1,.3,11.5),(x,.3,12.1),(x+1.1,.3,11.5)]);b.box(m,x,.3,11,3.2,.7,.2)
            for s in(-1,1): b.box(m,x+s*1.25,.15,7.9,.35,.35,3.1)
        for i in range(n+1):
            for e in((-.5,.5) if i in(0,1,6,7,12,13) else (0,)):
                x=max(-L/2+.4,min(L/2-.4,-L/2+p*i+e));b.box(m,x,.16,1.3,.65,.4,5.3);b.box(m,x,.16,7.5,.65,.4,H-7.5)
                for z in(2.2,3.2,4.2,5.2): b.box('gris',x,.22,z,.85,.4,.35)
        for x in(-L/2+p/2,L/2-p/2): gable(b,x,[(-p/2-.4,0),(0,2.3),(p/2+.4,0)],H+.6,'gris',.8,m);relief(b,x,H+.8,2,.9,91,m)
        gable(b,0,[(-3.4,0),(-3.1,1),(-2.4,1.3),(-2.2,2.6),(-1.1,3),(-.9,4),(0,4.4),(.9,4),(1.1,3),(2.2,2.6),(2.4,1.3),(3.1,1),(3.4,0)],H+.6,'gris',1,m);b.box(m,0,.15,H+1.4,3.6,.3,.9);relief(b,0,H+2.7,1.5,1.3,92,m)
    def E_(b,L,H):
        b.box(m,0,.12,-3,L+.2,.4,4.3);b.box(m,0,.16,6.6,L+.3,.55,.35);band(b,0,H,L,1.15,m);n=max(3,round(L/6));p=L/n
        for i in range(n): x=-L/2+p*(i+.5);vent(b,x,1.7,1.3,2.8,'lintel',m=m,fr=.35);arcwin(b,x,7.9,1.5,3,m,2.7);b.poly(m,[(x+1.5,.3,11.1),(x-1.5,.3,11.1),(x,.3,12.1)])
        for i in range(n+1): x=max(-L/2+.4,min(L/2-.4,-L/2+p*i));b.box(m,x,.16,1.3,.65,.4,5.3);b.box(m,x,.16,7.5,.65,.4,H-7.5)
    b=shell('federal',H,'gris',fr={'S':S,'E':E_},patio=arcade(m='gris'),roof='cement',cop=m);b.box(m,33.6,1,H,2,2,1.6);b.lathe(m,33.6,1,[(1.2,H+1.6),(.5,H+2.4),(.3,H+2.6)],4,pi/4,False);ball(b,m,33.6,1,H+3.1,.5);return b
def artesanias():
    H=11
    def W_(b,L,H):
        n=5;p=5.2;w=n*p
        for i in range(n):
            x=L/2-.8-p*(i+.5)
            with b.at(x,.5,-.6): b.arch('cantera',p,6.6,p*.76,3.5,3,'gal',12);ring(b,'trim',0,3.5,p*.38,p*.38,.4,0,.2,14,True);b.box('trim',p/2,.1,3.2,1.6,.5,.35)
            b.box('cantera',x,.25,6,p,.5,H-6);b.box('trim',x,.52,7.9,1.7,.2,1.9);b.poly('shade',[(x+.5,.66,8.2),(x-.5,.66,8.2),(x-.5,.66,9.4),(x+.5,.66,9.4)]);b.box('trim',x,.6,9.8,2,.5,.22)
        x=-L/2+(L-w-.8)/2;b.box('cantera',x,.25,-2,L-w-.8,.5,H+2);vent(b,x,1.5,1.2,2,'none',0,True);b.box('trim',0,.55,6.1,L,.5,.35)
        with b.at(0,.4,0): band(b,0,H,L,.7)
    W_.open=True
    return shell('artesanias',H,'mamp',fr={'W':W_},patio=arcade(pw=3.2),roof='roof')
def tarascas():
    b=B();b.lathe('cantera',0,0,[(7.2,-1),(7.2,.55),(7.45,.6),(7.45,.85),(6.7,.85),(6.7,.2)],48,0,False);b.lathe('water',0,0,[(6.7,.62),(.01,.62)],48)
    b.lathe('cantera',0,0,[(5,.3),(5,1.5),(5.25,1.55),(5.25,1.85),(4.6,1.85),(4.6,1.2)],48,0,False);b.lathe('water',0,0,[(4.6,1.65),(.01,1.65)],48);b.lathe('trim',0,0,[(2.7,1.2),(2.7,2.2),(2.45,2.25),(2.45,2.75),(.01,2.75)],24,0,False)
    for i in range(3):
        a=i*2*pi/3+pi/2
        with b.at(1.2*math.cos(a),1.2*math.sin(a),2.75,a-pi/2):
            b.lathe('patina',0,0,[(.66,0),(.6,.4),(.48,1.0),(.36,1.35),(.33,1.45),(.39,1.5),(.3,1.6),(.27,1.75),(.34,2.0),(.38,2.2),(.27,2.4),(.11,2.48),(.11,2.62)],16,0,True,1,.82);ball(b,'patina',0,.04,2.8,.22)
            for q in range(12): t=q*pi/6;limb(b,'patina',(.62*math.cos(t),.5*math.sin(t),0),(.37*math.cos(t),.3*math.sin(t),1.4),.05,.03,4)
            b.lathe('patina',0,-.14,[(.22,2.85),(.16,2.4),(.1,1.8),(.02,1.4)],8);[ball(b,'patina',s*.14,.26,2.1,.13,8) for s in(-1,1)]
            for s in(-1,1): limb(b,'patina',(s*.35,0,2.28),(s*.6,.02,2.8),.115,.09);limb(b,'patina',(s*.6,.02,2.8),(s*.5,-.12,3.5),.09,.075);ball(b,'patina',s*.5,-.12,3.54,.11,7)
    b.lathe('patina',0,0,[(.3,6.15),(1.3,6.25),(1.9,6.5),(2.12,6.85),(2.05,7.0),(1.7,7.02),(.01,6.95)],32);R=random.Random(3)
    for i in range(80): r=1.9*math.sqrt(R.random());t=R.random()*2*pi;ball(b,'patina',r*math.cos(t),r*math.sin(t),7.0+(1.9-r)*.18+R.random()*.1,.16+R.random()*.14,7)
    for i in range(30): t=i*2*pi/30;ball(b,'patina',2.05*math.cos(t),2.05*math.sin(t),6.85,.2,7)
    for i in range(6):
        t=i*pi/3+.3;x,y=3.7*math.cos(t),3.7*math.sin(t)
        for r,h,e in((.22,3.2,0),(.14,3.7,.12),(.16,2.6,-.16),(.12,3.0,.2)): b.lathe('jet',x+e,y+e*.6,[(r*1.1,1.6),(r*1.0,1.6+h*.3),(r*.85,1.6+h*.6),(r*.6,1.6+h*.85),(.02,1.6+h)],6)
    b.lathe('hedge',0,0,[(8.8,-.4),(8.8,.35),(7.6,.35)],40,0,False);return b
def kiosco():
    b=B();b.lathe('cantera',0,0,[(5.6,-.8),(5.6,.3),(5.3,.35),(5.3,1.5),(5.6,1.55),(5.6,1.8),(.01,1.8)],8,pi/8,False)
    for i in range(8):
        a=i*pi/4+pi/8;x,y=5.1*math.cos(a),5.1*math.sin(a);b.lathe('iron',x,y,[(.18,1.8),(.18,2.8),(.09,2.9),(.08,5.6),(.22,5.9)],8);a2=a+pi/4;x2,y2=5.1*math.cos(a2),5.1*math.sin(a2)
        for z,r in((2.75,.05),(1.95,.03)): 
            if i!=5: limb(b,'iron',(x,y,z),(x2,y2,z),r,r,5)
        if i!=5: [limb(b,'iron',(x+(x2-x)*q/14,y+(y2-y)*q/14,1.9),(x+(x2-x)*q/14,y+(y2-y)*q/14,2.75),.02,.02,4) for q in range(1,14)]
        limb(b,'iron',(x,y,5.85),(x2,y2,5.85),.12,.12,5)
        for t in range(6): p,q=pi*t/6,pi*(t+1)/6;f=lambda u:((x+x2)/2+(x2-x)/2*math.cos(u),(y+y2)/2+(y2-y)/2*math.cos(u),5.0+.75*math.sin(u));limb(b,'iron',f(p),f(q),.035,.035,4)
    b.lathe('iron',0,0,[(6.8,6.0),(6.8,6.35),(2.9,7.35),(2.9,7.5)],8,pi/8,False);b.lathe('wood',0,0,[(6.7,6.0),(.01,6.3)],8,pi/8,False);b.dome('blanco',0,0,7.45,2.75,1.9,24);[limb(b,'cement',(2.76*math.cos(t*pi/18)*math.cos(i*pi/8),2.76*math.cos(t*pi/18)*math.sin(i*pi/8),7.45+1.91*math.sin(t*pi/18)),(2.76*math.cos((t+1)*pi/18)*math.cos(i*pi/8),2.76*math.cos((t+1)*pi/18)*math.sin(i*pi/8),7.45+1.91*math.sin((t+1)*pi/18)),.05,.05,4) for i in range(16) for t in range(9)]
    b.lathe('iron',0,0,[(.3,9.3),(.12,9.6),(.2,9.8),(.03,10.1),(.03,11.6)],8);b.box('iron',0,0,10.9,1.1,.05,.06);return b
def plazasf():   # Plaza Valladolid: sloping stone paving, the octagonal fountain with its iron cross, clipped laurels, lamps and benches
    b=B();D=PAL['plazasf'];MATS['piso']=((.36,.31,.28),.95,0);up=.16
    for c in D['cells']: b.poly('piso',[(x,y,z+up) for x,y,z in c])
    e=D['edge']
    for p,q in zip(e,e[1:]+e[:1]): b.poly('trim',[(p[0],p[1],p[2]-.5),(q[0],q[1],q[2]-.5),(q[0],q[1],q[2]+up),(p[0],p[1],p[2]+up)])
    with b.at(-4.7,-.5,.05):
        r8=pi/8
        b.lathe('trim',0,0,[(6.9,-.5),(6.9,.22),(6.3,.22),(6.3,.4),(5.75,.4)],8,r8,False)
        b.lathe('cantera',0,0,[(5.75,.3),(5.75,.55),(5.5,.62),(5.42,1.15),(5.55,1.22),(5.75,1.3),(5.75,1.48),(5.0,1.48),(5.0,.5)],8,r8,False)
        for i in range(8):   # framed panels on each side of the basin
            t=i*pi/4;R_=5.42*math.cos(r8)
            with b.at(R_*math.cos(t),R_*math.sin(t),0,t-pi/2): [b.box('trim',s*.98,.05,.66,1.55,.12,.44) for s in(-1,1)];b.box('trim',0,.09,.58,.24,.2,.62)
            t+=r8;b.lathe('trim',5.5*math.cos(t),5.5*math.sin(t),[(.26,.5),(.26,1.3)],6)
        b.lathe('water',0,0,[(5.02,1.3),(.01,1.3)],8,r8)
        b.lathe('cantera',0,0,[(1.15,.6),(1.15,1.7),(.95,1.78),(.8,2.0),(.52,2.3),(.62,2.8),(.86,3.15),(.62,3.3),(.7,3.42)],16)
        b.lathe('cantera',0,0,[(.7,3.42),(1.5,3.62),(2.15,4.0),(2.4,4.3),(2.5,4.34),(2.5,4.52),(2.25,4.52),(2.1,4.4)],8,r8,False);b.lathe('water',0,0,[(2.24,4.46),(.01,4.46)],8,r8)
        b.lathe('cantera',0,0,[(.5,4.3),(.42,4.75),(.3,4.95),(.4,5.3),(.52,5.55),(.36,5.65)],12)
        b.lathe('cantera',0,0,[(.36,5.65),(.95,5.85),(1.35,6.2),(1.48,6.35),(1.48,6.5),(1.3,6.5),(1.25,6.4)],8,r8,False);b.lathe('water',0,0,[(1.3,6.45),(.01,6.45)],8,r8)
        b.lathe('cantera',0,0,[(.32,6.4),(.26,6.8),(.5,7.1),(.58,7.35),(.3,7.55),(.2,7.75),(.34,7.95),(.3,8.15),(.05,8.3)],12)
        b.box('iron',0,0,8.2,.06,.06,1.7);b.box('iron',0,0,9.18,.06,1.3,.06)   # cross faces the church and the street
        for s in(-1,1): ball(b,'iron',0,s*.68,9.21,.1,6);[limb(b,'iron',(0,s*.1,9.21+v*.1),(0,s*.34,9.21+v*.34),.02,.02,4) for v in(-1,1)];limb(b,'iron',(0,s*.5,9.05),(0,s*.5,9.37),.02,.02,4)
        ball(b,'iron',0,0,9.95,.1,6);limb(b,'iron',(0,-.16,9.75),(0,.16,9.75),.02,.02,4)
        for r,z0,z1,n in((2.42,4.5,1.3,16),(1.42,6.48,4.5,8)):   # falling water
            for i in range(n): t=i*2*pi/n+r8;limb(b,'jet',(r*math.cos(t),r*math.sin(t),z0),((r+.32)*math.cos(t),(r+.32)*math.sin(t),z1),.03,.05,4)
    for x,y,z in D['trees']:   # laurels clipped into rounded blocks
        z+=up;b.box('trim',x,y,z-.1,1.7,1.7,.34);b.lathe('wood',x,y,[(.14,z),(.1,z+2.1)],7);b.lathe('hedge',x,y,[(.9,z+1.7),(1.5,z+1.85),(1.62,z+2.2),(1.62,z+3.5),(1.45,z+3.85),(.8,z+4.05),(.01,z+4.1)],16,0,True)
    for x,y,z in D['lamps']:
        z+=up;b.lathe('iron',x,y,[(.3,z),(.26,z+.5),(.12,z+.7),(.08,z+3.2),(.13,z+3.3),(.06,z+3.45),(.05,z+6.2)],8)
        for s in(-1,1):
            P=[(x+s*(.75-.75*math.cos(t)),y,z+6.2+.62*math.sin(t)) for t in(0,.5,1.,1.57,2.1,2.6)];[limb(b,'iron',p,q,.035,.035,5) for p,q in zip(P,P[1:])]
            qx=P[-1][0];b.lathe('iron',qx,y,[(.05,z+6.5),(.3,z+6.3),(.32,z+6.2)],8);b.lathe('dial',qx,y,[(.24,z+6.22),(.2,z+5.98),(.01,z+5.92)],8)
    gzl=lambda x,y:min(D['cells'],key=lambda c:(c[0][0]+1.5-x)**2+(c[0][1]+1.5-y)**2)[0][2]
    for x in(-27,-14,3,17,29):
        for y,s in((26,-1),(-25,1)):
            z=gzl(x,y)+up;b.box('trim',x,y,z+.42,2.3,.6,.12);[b.box('cantera',x+k*.8,y,z-.1,.3,.5,.54) for k in(-1,1)]
    for y in range(-26,30,4): z=gzl(-35.3,y)+up;b.lathe('cantera',-35.3,y,[(.26,z-.1),(.22,z+.6),(.27,z+.66),(.2,z+.82),(.01,z+.9)],8)   # stone bollards on the street side
    return b
exec(open('scripts/zoo_model.py',encoding='utf8').read())
exec(open('scripts/campus_model.py',encoding='utf8').read())
exec(open('scripts/panteon_model.py',encoding='utf8').read())
W={k:globals()[k] for k in('catedral','sanagustin','sanfrancisco','sanjose','compania','monjas','santarosa','guadalupe','gobierno','clavijero','virrey','museo','justicia','nicolas','federal','artesanias','tarascas','kiosco','plazasf','zoo','zooloco','zoocoche','campus','deportivo','panteon')}
# camera (position, target, lens) placed roughly where the reference photo was taken
CAM={'catedral':((-62,112,14),(3,20,26),30),'sanagustin':((-68,-14,2),(-14,0,14),30),'sanfrancisco':((-95,24,5),(-20,-6,14),34),'sanjose':((-85,8,3),(-10,0,20),30),'compania':((80,-46,6),(5,0,13),34),
'monjas':((36,-46,4),(-6,0,15),24),'santarosa':((22,-42,3),(-2,0,9),26),'guadalupe':((-78,8,3),(-20,-6,14),30),'gobierno':((-40,-34,3),(-2,0,7),26),'clavijero':((26,-52,4),(-4,-10,9),24),'virrey':((34,32,3),(0,0,7),24),'museo':((30,26,2),(2,-6,6),24),
'justicia':((3,42,3),(-1,0,8),30),'nicolas':((-40,-40,3),(-4,4,7),24),'federal':((52,-24,3),(8,0,8),24),'artesanias':((-52,-10,6),(0,-2,5),30),'tarascas':((11,13,4.5),(0,0,3.6),35),'kiosco':((14,16,4),(0,0,5),35),'plazasf':((-30,-16,3.2),(6,3,3),26),'zoo':((-190,-200,-1),(-150,-202,1),24),'zooloco':((5,-4,2.2),(0,0,1),35),'zoocoche':((5,-4,2.2),(0,0,1),35),'campus':((140,285,14),(128,235,2),30),'deportivo':((-120,-150,50),(-240,-85,4),32),'panteon':((-9,128,0),(1,106,-3),30)}
if __name__=='__main__':
    for k in sys.argv[sys.argv.index('--')+1:]:
        bpy.ops.wm.read_factory_settings(use_empty=True);random.seed(4);b=W[k]();b.obj(k)
        bpy.ops.export_scene.gltf(filepath=f'models/{k}.glb',export_format='GLB',export_yup=True,export_apply=True,export_texcoords=False,export_materials='EXPORT',export_vertex_color='ACTIVE')
        sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=True;sc.render.resolution_x,sc.render.resolution_y=960,720
        try:
            pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.get_devices();[setattr(d,'use',True) for d in pr.devices];sc.cycles.device='GPU'
        except Exception as e: print('cpu',e)
        w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(q for q in w.node_tree.nodes if q.type=='BACKGROUND');bg.inputs[0].default_value=(.42,.58,.9,1);bg.inputs[1].default_value=.6
        me=bpy.data.meshes.new('g');me.from_pydata([(-300,-300,-.02),(300,-300,-.02),(300,300,-.02),(-300,300,-.02)],[],[(0,1,2,3)]);me.materials.append(mat('cement'));sc.collection.objects.link(bpy.data.objects.new('g',me))
        P,T,l=CAM[k];d=Vector(T)-Vector(P);az=math.atan2(-d.y,-d.x)+.75;s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));s.data.energy=4.2;s.data.angle=.01;s.rotation_euler=Vector((math.cos(az)*.75,math.sin(az)*.75,.75)).to_track_quat('Z','Y').to_euler();sc.collection.objects.link(s)
        c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));c.location=P;c.data.lens=l;c.rotation_euler=d.to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(c);sc.camera=c
        sc.view_settings.view_transform='AgX';sc.render.filepath=__import__('os').path.abspath(f'data/r_{k}.jpg');sc.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True)
