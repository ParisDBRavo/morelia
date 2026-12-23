import bpy,math,json,sys,random
from mathutils import Matrix,Vector
random.seed(4);pi=math.pi
MATS={'cantera':((.62,.42,.35),.9,0),'trim':((.74,.55,.47),.85,0),'shade':((.035,.028,.028),1,0),'azul':((.05,.13,.30),.3,0),'blanco':((.80,.77,.70),.5,0),
'wood':((.16,.08,.04),.7,0),'iron':((.03,.03,.035),.5,.6),'bronze':((.20,.13,.07),.42,.8),'water':((.10,.24,.27),.08,0),'gold':((.85,.58,.18),.3,1),
'plaster':((.80,.72,.62),.9,0),'grass':((.12,.24,.06),1,0),'concrete':((.5,.49,.47),.9,0),'seats':((.42,.06,.05),.8,0),'seats2':((.75,.62,.12),.8,0),'glass':((.25,.12,.03),.2,0),'fruit':((.55,.24,.07),.6,.3)}
class B:
    def __init__(s): s.v={};s.f={};s.c={};s.M=Matrix()
    def poly(s,m,pts,smooth=False):
        v=s.v.setdefault(m,[]);f=s.f.setdefault(m,[]);n=len(v);v+=[s.M@Vector(p) for p in pts];f.append((tuple(range(n,n+len(pts))),smooth))
    def mesh(s,m,V,F,smooth=False):
        v=s.v.setdefault(m,[]);f=s.f.setdefault(m,[]);n=len(v);v+=[s.M@Vector(p) for p in V];f+=[(tuple(i+n for i in q),smooth) for q in F]
    def box(s,m,x,y,z,w,d,h,bot=False):
        a,b=w/2,d/2;V=[(x-a,y-b,z),(x+a,y-b,z),(x+a,y+b,z),(x-a,y+b,z),(x-a,y-b,z+h),(x+a,y-b,z+h),(x+a,y+b,z+h),(x-a,y+b,z+h)]
        F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]
        s.mesh(m,V,F)
    def cornice(s,x,y,z,w,d,m='trim',k=1.):   # stepped moulding round a rectangular body
        s.box(m,x,y,z,w+.5*k,d+.5*k,.28*k);s.box(m,x,y,z+.28*k,w+1.0*k,d+1.0*k,.3*k);s.box(m,x,y,z+.58*k,w+1.5*k,d+1.5*k,.24*k);return z+.82*k
    def lathe(s,m,x,y,pr,n=24,rot=0,smooth=True,sx=1,sy=1):
        V=[];F=[]
        for r,z in pr:
            for i in range(n):
                a=rot+2*pi*i/n;V.append((x+r*math.cos(a)*sx,y+r*math.sin(a)*sy,z))
        for j in range(len(pr)-1):
            for i in range(n):
                k=(i+1)%n;F.append((j*n+i,j*n+k,j*n+n+k,j*n+n+i))
        s.mesh(m,V,F,smooth)
    def dome(s,m,x,y,z,r,h=None,n=24,rot=0,smooth=True,steps=9):
        h=h or r;s.lathe(m,x,y,[(max(.02,r*math.cos(t*pi/2/steps)),z+h*math.sin(t*pi/2/steps)) for t in range(steps+1)],n,rot,smooth)
    def pin(s,x,y,z,h=2.,m='trim'):
        w=h*.22;s.box(m,x,y,z,w*1.5,w*1.5,h*.25);s.lathe(m,x,y,[(w*.45,z+h*.25),(w*.75,z+h*.42),(w*.4,z+h*.6),(w*.5,z+h*.66),(.02,z+h)],8)
    def cross(s,x,y,z,h,m='gold',ax='x'):
        w=h*.09;s.box(m,x,y,z,w,w,h);s.box(m,x,y,z+h*.6,h*.6 if ax=='x' else w,w if ax=='x' else h*.6,w)
    def arch(s,m,w,h,aw,sp,t=.6,back='shade',n=12,rise=None,z=0):
        """wall panel facing +y (local), centred on x, with an arched opening; back None = open right through"""
        r=aw/2;rs=rise or r;C=[(-r,0)]+[(-r*math.cos(pi*i/n),sp+rs*math.sin(pi*i/n)) for i in range(n+1)]+[(r,0)]
        O=[(-w/2,0)]
        for x_,z_ in C[1:-1]:
            dx,dz=x_,z_-sp*.6;k=min((w/2)/abs(dx) if dx else 1e9,(h-sp*.6)/dz if dz>1e-6 else 1e9);O.append((dx*k,sp*.6+dz*k))
        O.append((w/2,0))
        for sd in([1] if back else [1,-1]):
            yy=0 if sd==1 else -t
            for i in range(len(C)-1):
                q=[(C[i][0],yy,z+C[i][1]),(O[i][0],yy,z+O[i][1]),(O[i+1][0],yy,z+O[i+1][1]),(C[i+1][0],yy,z+C[i+1][1])]
                s.poly(m,q if sd==1 else q[::-1])
                a,b=O[i],O[i+1]
                if abs(a[0]-b[0])>1e-4 and abs(a[1]-b[1])>1e-4:  # corner of the panel
                    c=(math.copysign(w/2,a[0]+b[0]),h);q=[(a[0],yy,z+a[1]),(c[0],yy,z+c[1]),(b[0],yy,z+b[1])];s.poly(m,q if sd==1 else q[::-1])
        for i in range(len(C)-1):
            a,b=C[i],C[i+1];s.poly(m,[(a[0],0,z+a[1]),(b[0],0,z+b[1]),(b[0],-t,z+b[1]),(a[0],-t,z+a[1])])
        if back: s.poly(back,[(p[0],-t,z+p[1]) for p in C][::-1] if False else [(p[0],-t,z+p[1]) for p in C])
    def at(s,x,y,z,a=0): return _At(s,Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z'))
    def window(s,w,h,z,arched=True,m='trim',fill='glass'):
        s.box(m,0,.08,z-.35,w+1.1,.4,.35);s.box(m,-w/2-.22,.06,z,.44,.34,h);s.box(m,w/2+.22,.06,z,.44,.34,h);s.box(m,0,.1,z+h,w+1.3,.45,.45)
        s.poly(fill,[(w/2,.05,z),(-w/2,.05,z),(-w/2,.05,z+h),(w/2,.05,z+h)])
    def pil(s,x,z,w,h,m='trim',d=.35):
        s.box(m,x,d/2-.05,z,w,d,h);s.box(m,x,d/2,z,w*1.25,d*1.5,h*.05);s.box(m,x,d/2,z+h*.95,w*1.3,d*1.6,h*.05);s.box('cantera',x,d+.0,z+h*.12,w*.5,.12,h*.76)
    def obj(s,name):
        o=[]
        for m,v in s.v.items():
            me=bpy.data.meshes.new(name+'_'+m);me.from_pydata(v,[],[f[0] for f in s.f[m]]);me.polygons.foreach_set('use_smooth',[f[1] for f in s.f[m]]);me.materials.append(mat(m));me.validate();me.update()
            if m in s.c: a=me.color_attributes.new('Color','FLOAT_COLOR','POINT');a.data.foreach_set('color',[q for c in s.c[m] for q in(c,c,c,1.)]);me.color_attributes.active_color=a
            ob=bpy.data.objects.new(name+'_'+m,me);bpy.context.collection.objects.link(ob);o.append(ob)
        print(name,'tris',sum(len(f[0])-2 for m in s.f for f in s.f[m]));return o
class _At:
    def __init__(s,b,M): s.b,s.N=b,M
    def __enter__(s): s.o=s.b.M.copy();s.b.M=s.o@s.N;return s.b
    def __exit__(s,*a): s.b.M=s.o
def mat(n):
    if n in bpy.data.materials:return bpy.data.materials[n]
    m=bpy.data.materials.new(n);m.use_nodes=True;p=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED');c,r,me=MATS[n]
    p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=me;return m
FACES=[(0,1,0),(1,0,-pi/2),(0,-1,pi),(-1,0,pi/2)]
def belfry(b,x,y,z,w,h,nop,k=1,pins=True):
    """one open bell stage: arched openings on four sides"""
    for dx,dy,a in FACES:
        with b.at(x+dx*w/2,y+dy*w/2,z,a):
            pw=w/nop
            for i in range(nop):
                cx=-w/2+pw*(i+.5)
                with b.at(cx,0,0): b.arch('cantera',pw,h,pw*.52,h*.56,.9*k,None)
                b.box('trim',cx,.1,h*.56+pw*.26+.15*k,pw*.16,.35*k,pw*.2)
                b.box('trim',cx,.04,h*.10,pw*.52,.14,.18*k)
            for i in range(nop+1):
                e=-w/2+pw*i;e=max(-w/2+.42*k,min(w/2-.42*k,e));b.pil(e,0,.8*k,h,d=.4*k)
    b.box('shade',x,y,z+.02,w-1.9*k,w-1.9*k,.1);b.box('cantera',x,y,z+h-.5,w-.1,w-.1,.5)
    b.lathe('bronze',x,y,[(.95*k,z+h*.32),(.75*k,z+h*.42),(.55*k,z+h*.55),(.45*k,z+h*.62),(.02,z+h*.65)],14)
    z2=b.cornice(x,y,z+h,w,w,k=k)
    if pins:
        for sx in(-1,1):
            for sy in(-1,1): b.pin(x+sx*(w/2-.1),y+sy*(w/2-.1),z2,2.6*k)
    return z2
def rail(b,x,y,z,w,k=1):
    for dx,dy,a in FACES:
        with b.at(x+dx*w/2,y+dy*w/2,z,a):
            n=max(3,int(w/(.62*k)))
            for i in range(n): b.box('trim',-w/2+w*(i+.5)/n,0,0,.2*k,.2*k,.85*k)
            b.box('trim',0,0,.85*k,w,.32*k,.18*k)
def bigdome(b,x,y,z,r,dh,ribs=8,tile='azul',top=None,win=True):
    b.lathe('cantera',x,y,[(r*1.04,z),(r*1.04,z+dh)],8,pi/8,False);b.lathe('trim',x,y,[(r*1.05,z+dh),(r*1.16,z+dh+.3),(r*1.16,z+dh+.6),(r*.98,z+dh+.6)],8,pi/8,False)
    if win:
        for i in range(8):
            a=i*pi/4;q=r*1.04*math.cos(pi/8)
            with b.at(x+q*math.cos(a),y+q*math.sin(a),z,a-pi/2):
                b.window(r*.24,dh*.62,dh*.2)
        for i in range(8):
            a=i*pi/4+pi/8;b.pin(x+r*1.1*math.cos(a),y+r*1.1*math.sin(a),z+dh+.6,r*.26)
    z0=z+dh+.6;b.dome(tile,x,y,z0,r*.97,r*1.0,32)
    for i in range(ribs):
        a=i*2*pi/ribs+pi/ribs;pts=[(r*.985*math.cos(t*pi/20),z0+r*1.015*math.sin(t*pi/20)) for t in range(10)]
        for p,q in zip(pts,pts[1:]):
            w=.035*r;c,s=math.cos(a),math.sin(a);f=lambda R,Z,e:(x+R*c-e*s,y+R*s+e*c,Z);b.poly('blanco',[f(p[0],p[1],-w),f(p[0],p[1],w),f(q[0],q[1],w),f(q[0],q[1],-w)],True)
    zt=z0+r*.97;l=r*.2
    b.lathe('trim',x,y,[(l*1.5,zt-.15*l),(l*1.5,zt+l*.4),(l,zt+l*.4),(l,zt+l*2.2),(l*1.4,zt+l*2.3),(l*1.4,zt+l*2.6),(l*1.05,zt+l*2.6)],8,pi/8,False)
    for i in range(8):
        a=i*pi/4
        with b.at(x+l*.93*math.cos(a),y+l*.93*math.sin(a),zt,a-pi/2): b.poly('shade',[(l*.2,.02,l*.7),(-l*.2,.02,l*.7),(-l*.2,.02,l*2),(l*.2,.02,l*2)])
    b.dome(tile,x,y,zt+l*2.6,l*1.05,l*1.1,12);zc=zt+l*3.65;b.cross(x,y,zc,(top or zc+l*2)-zc)
def door(b,w,h,z=0):
    """arched doorway with timber leaves, jambs, cornice"""
    sp=h-w/2;n=12;C=[(w/2,0)]+[(w/2*math.cos(pi*i/n),sp+w/2*math.sin(pi*i/n)) for i in range(n+1)]+[(-w/2,0)]
    b.poly('wood',[(p[0],.04,z+p[1]) for p in C]);b.box('shade',0,.05,z,.07,.04,h)
    for i in range(n):
        a,c=C[i+1],C[i+2];k=1+.55/w*2
        b.poly('trim',[(a[0],.16,z+a[1]),(a[0]*k,.16,z+sp+(a[1]-sp)*k),(c[0]*k,.16,z+sp+(c[1]-sp)*k),(c[0],.16,z+c[1])]);b.poly('trim',[(a[0],.04,z+a[1]),(a[0],.16,z+a[1]),(c[0],.16,z+c[1]),(c[0],.04,z+c[1])])
    for s in(-1,1): b.box('trim',s*(w/2+.27),.1,z,.55,.25,sp)
def niche(b,x,z,h):
    with b.at(x,0,0): b.box('trim',0,.1,z-.3,h*.62,.5,.3);b.poly('shade',[(h*.2,.06,z),(-h*.2,.06,z),(-h*.2,.06,z+h),(h*.2,.06,z+h)]);b.lathe('trim',0,.22,[(h*.13,z),(h*.1,z+h*.45),(h*.13,z+h*.6),(h*.05,z+h*.72),(h*.07,z+h*.78),(.01,z+h*.88)],8);b.box('trim',0,.12,z+h,h*.6,.5,.22)
def scroll(b,w,z,h,m='trim',n=18,d=.8):
    """curved baroque gable"""
    f=lambda t:h*(1-abs(t)**1.7)**.8 if abs(t)<1 else 0
    P=[(w/2*(-1+2*i/n),z+f(-1+2*i/n)) for i in range(n+1)]
    for (x0,z0),(x1,z1) in zip(P,P[1:]):
        b.poly('cantera',[(x1,0,z),(x0,0,z),(x0,0,z0),(x1,0,z1)]);b.poly('cantera',[(x0,-d,z),(x1,-d,z),(x1,-d,z1),(x0,-d,z0)])
        b.poly(m,[(x1,.35,z1+.4),(x0,.35,z0+.4),(x0,-d,z0+.4),(x1,-d,z1+.4)]);b.poly(m,[(x1,.35,z1-.1),(x0,.35,z0-.1),(x0,.35,z0+.4),(x1,.35,z1+.4)]);b.poly(m,[(x0,.0,z0-.1),(x0,.35,z0-.1),(x1,.35,z1-.1),(x1,.0,z1-.1)][::-1])
def catedral():
    b=B();C='cantera';F=34.5
    b.box(C,0,-3,-1.5,57,84,1.6)
    # nave, aisles, transept, annexes
    b.box(C,0,-8,0,29.4,54,13.5);b.cornice(0,-8,13.5,29.4,54,k=.7)
    b.box(C,0,-7,0,14.4,72.6,20.6);b.cornice(0,-7,20.6,14.4,72.6,k=.8)
    b.box(C,0,-5.6,0,30.4,13.8,20.6);b.cornice(0,-5.6,20.6,30.4,13.8,k=.8)
    for x in(-20.8,20.8): b.box('plaster',x,11.2,0,12.4,19.6,9);b.cornice(x,11.2,9,12.4,19.6,k=.55)
    b.box('plaster',-3.8,-31.2,0,42.4,24,10);b.cornice(-3.8,-31.2,10,42.4,24,k=.55)
    for sx in(-1,1):
        for y in(-16,16.5): b.dome('azul',sx*11,y,14,2.6,2.7,16);b.cross(sx*11,y,16.7,1.6)
        b.dome('azul',sx*20.8,11.2,9.4,3.6,3.2,20);b.cross(sx*20.8,11.2,12.6,1.8)
        for y in(24,19,14,9,4,-15,-21,-27,-33,-39):  # buttresses + clerestory
            b.box(C,sx*8.1,y,13.5,1.8,1.3,6.6);b.pin(sx*8.1,y,20.1,2.6)
        for y in(16.5,11.5,6.5,-18,-24,-30,-36):
            with b.at(sx*7.25,y,0,-sx*pi/2): b.window(1.7,3,15.4)
        with b.at(sx*15.2,-5.6,0,-sx*pi/2):   # transept fronts
            for x in(-6.2,-3.2,3.2,6.2): b.pil(x,0,.9,9.4);b.pil(x,10.4,.8,9.6)
            b.box('trim',0,.25,9.5,13.6,.9,.8);door(b,3.4,7);b.window(2.6,4.2,12.6);niche(b,-4.7,3.2,2.6);niche(b,4.7,3.2,2.6);niche(b,-4.7,13,2.4);niche(b,4.7,13,2.4)
            scroll(b,13.4,21.2,5.2)
            for x in(-6.4,0,6.4): b.pin(x,-.3,21.4 if x else 26.6,2.8)
    bigdome(b,0,-5.6,20.8,6.9,5,16,'azul',40)
    # facade between the towers
    b.box(C,0,29,0,19.4,10.2,24)
    with b.at(0,34.1,0):
        for x in(-8.9,-4.4,4.4,8.9): b.pil(x,0,1.15,9.6,d=.6);b.pil(x,11,1.05,7.2,d=.5)
        for x in(-4.4,4.4): b.pil(x,19.4,.95,5.6,d=.45)
        for z in(9.8,18.4): b.box('trim',0,.35,z,19.4,1.1,.4);b.box('trim',0,.45,z+.4,19.4,1.5,.35)
        door(b,3.7,7.4);b.box('trim',0,.25,8,6.4,.7,.35)
        for x in(-6.65,6.65):
            with b.at(x,0,0): door(b,2.5,5.6);b.box('trim',0,.2,6.4,3.6,.5,.3);b.window(1.5,1.7,7.5);b.box('trim',0,.12,12,2.6,.3,4.6);b.box(C,0,.2,12.35,1.9,.28,3.9)
        b.box('trim',0,.15,11.6,6.4,.35,5.8);b.box(C,0,.24,12,5.6,.3,5)
        for i in range(9): b.lathe('trim',-2.2+.55*i,.42,[(.26,12.6),(.2,13.7+(i%3)*.4),(.12,14+(i%3)*.4),(.15,14.3+(i%3)*.4),(.01,14.6+(i%3)*.4)],6)
        b.window(2.7,4,20)
        for x in(-2.9,2.9): niche(b,x,20.4,2.4)
        for s in(-1,1):
            with b.at(s*6.65,0,0): scroll(b,4.6,19.1,3.2);b.pin(0,-.2,22.7,2.2)
        b.box('trim',0,.3,24.6,10.6,1.2,.6);scroll(b,10.2,25.2,3.6);b.cross(0,-.2,28.8,1.9,'trim')
        for x in(-5,5): b.pin(x,-.1,25.2,2.6)
    # towers: 66.8 m to the tip of the cross
    for sx in(-1,1):
        x,y,w=sx*16.2,27.9,13.2
        b.box(C,x,y,0,w,w,26.4)
        for dx,dy,a in FACES:
            with b.at(x+dx*w/2,y+dy*w/2,0,a):
                for z,h in((0,8.6),(9.8,7.6),(18.6,7.2)):
                    for e in(-1,1): b.pil(e*(w/2-.75),z,1.35,h,d=.45)
                for z in(8.7,17.6): b.box('trim',0,.2,z,w+.7,.8,.35);b.box('trim',0,.3,z+.35,w+1.1,1.1,.3)
                b.window(1.6,2.6,4);b.window(1.6,2.8,12);b.window(1.7,2.4,20.8)
        z=b.cornice(x,y,26.4,w,w);rail(b,x,y,z,w+.3)
        z=belfry(b,x,y,z,10.9,11.8,2);rail(b,x,y,z,10.4,.85)
        z=belfry(b,x,y,z,8.4,9,2,.8);rail(b,x,y,z,8,.7)
        z=belfry(b,x,y,z,5.9,6.2,1,.62)
        b.lathe('trim',x,y,[(2.7,z),(2.7,z+.9)],8,pi/8,False);b.dome('azul',x,y,z+.9,2.6,2.5,20);b.lathe('trim',x,y,[(.62,z+3.2),(.55,z+4.8),(.85,z+4.9),(.85,z+5.1),(.02,z+6)],8);b.lathe('gold',x,y,[(.02,z+5.9),(.32,z+6.2),(.02,z+6.5)],10);b.cross(x,y,z+6.4,66.8-z-6.4)
    # atrium railings
    X0,X1,Y0,Y1=-46,46,-51,45
    def fence(ax,ay,bx,by):
        L=math.dist((ax,ay),(bx,by));n=round(L/4.6);a=math.atan2(by-ay,bx-ax)
        with b.at(ax,ay,0,a):
            for i in range(n+1):
                x=L*i/n;b.box('trim',x,0,0,.75,.75,3);b.box('trim',x,0,3,1,1,.25);b.pin(x,0,3.2,1.2)
                if i<n and abs(x+L/n/2-L/2)>3.5:
                    m=L/n;b.box(C,x+m/2,0,0,m,.5,.7)
                    for z in(.9,2.6): b.box('iron',x+m/2,0,z,m,.05,.06)
                    for j in range(1,9): b.box('iron',x+m*j/9,0,.7,.035,.035,2.15)
    fence(X0,Y1,X1,Y1);fence(X1,Y0,X0,Y0);fence(X1,Y1,X1,Y0);fence(X0,Y0,X0,Y1)
    return b
def church(L,W,H,ang,towers=(),dome=None,rib=8,tile='azul',side=None,portal=1.,gable=1,extra=()):
    """parametric colonial church; the front faces +y, then turned by ang"""
    b=B();C='cantera'
    with b.at(0,0,0,ang):
        b.box(C,0,0,-1.5,W,L,H+1.5);b.cornice(0,0,H,W,L,k=.7)
        for s in(-1,1):
            n=int(L/7)
            for i in range(n+1): b.box(C,s*(W/2+.4),-L/2+1+(L-2)*i/n,0,1.1,1.3,H*.86);b.pin(s*(W/2-.1),-L/2+1+(L-2)*i/n,H+.5,1.8)
            for i in range(n):
                with b.at(s*W/2,-L/2+1+(L-2)*(i+.5)/n,0,-s*pi/2): b.window(1.4,2.4,H*.62)
        with b.at(0,L/2,0):
            k=portal;z1=H*.46
            for x in(-3.7,-2.3,2.3,3.7): b.pil(x*k,0,.62*k,z1,d=.45);b.pil(x*k*.95,z1+.9,.55*k,H*.36,d=.35)
            b.box('trim',0,.35,z1,8.6*k,1,.45);b.box('trim',0,.45,z1+.45,9.2*k,1.3,.3);door(b,2.5*k,min(5.4*k,z1-.6));niche(b,-3*k,H*.14,1.9*k);niche(b,3*k,H*.14,1.9*k)
            b.window(1.9*k,H*.21,z1+H*.12);b.box('trim',0,.3,z1+H*.42,8*k,.9,.4)
            if gable: scroll(b,W*.92,H+.4,H*.24);b.cross(0,-.3,H*1.24+.7,1.8,'trim')
        for tx,ty,tw,th in towers:
            hb=th*.52
            with b.at(tx,ty,0):
                b.box(C,0,0,-1.5,tw,tw,hb+1.5)
                for dx,dy,a in FACES:
                    with b.at(dx*tw/2,dy*tw/2,0,a):
                        for e in(-1,1): b.pil(e*(tw/2-.45),0,.8,hb,d=.3)
                        b.window(1,1.6,hb*.6)
                z=b.cornice(0,0,hb,tw,tw,k=.7);z=belfry(b,0,0,z,tw*.84,th*.2,1 if tw<6.5 else 2,.6);z=belfry(b,0,0,z,tw*.62,th*.14,1,.5)
                r=tw*.28;b.dome(tile,0,0,z,r,r*1.1,16);b.lathe('trim',0,0,[(r*.25,z+r),(r*.25,z+r*1.5),(.02,z+r*1.9)],8);b.cross(0,0,z+r*1.7,max(1.2,th-z-r*1.7))
        if dome: bigdome(b,0,dome[0],H+.3,dome[1],dome[2],rib,tile)
        for x,y,r in extra: b.lathe(C,x,y,[(r*1.05,H*.5),(r*1.05,H+.9)],8,pi/8,False);b.dome(tile,x,y,H+.9,r,r,20);b.cross(x,y,H+.9+r,1.5)
        if side:
            for y in side:
                with b.at(W/2+.05,y,0,-pi/2):
                    for x in(-2.4,2.4): b.pil(x,0,.6,H*.42,d=.7)
                    door(b,2.4,H*.36);b.box('trim',0,.4,H*.42,6.2,1.1,.4);niche(b,0,H*.47,2.2);scroll(b,5.6,H*.42+.4,H*.3)
    return b
def aqueduct(P):
    b=B();n=len(P)
    for i in range(n-1):
        (x0,y0,g0),(x1,y1,g1)=P[i],P[i+1];L=math.dist((x0,y0),(x1,y1));t=(i+.5)/(n-1);top=9.2-4.4*t;g=min(g0,g1)-.6;H=max(3.2,top-g);a=math.atan2(y1-y0,x1-x0)
        aw=L*.70;cr=H-1.35;ri=min(aw/2,cr*.5);D=1.7
        with b.at((x0+x1)/2,(y0+y1)/2,top-H,a):
            with b.at(0,D/2,0): b.arch('cantera',L+.02,H,aw,cr-ri,D,None,10,ri)
            b.box('trim',0,0,H,L+.05,D+.35,.28);b.box('cantera',0,0,H+.28,L+.05,D-.3,.4)
            for s in(-1,1):
                b.box('trim',s*L/2,0,cr-ri-.28,L-aw+.3,D+.3,.28);b.box('cantera',s*L/2,0,0,L-aw+.25,D+.5,min(1.5,(cr-ri)*.4))
    return b
def ball(b,m,x,y,z,r,n=10): b.lathe(m,x,y,[(max(.01,r*math.sin(t*pi/6)),z-r*math.cos(t*pi/6)) for t in range(7)],n)
def limb(b,m,p,q,r0,r1,n=7):
    d=Vector(q)-Vector(p);M=Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4();o=b.M.copy();b.M=o@M;b.lathe(m,0,0,[(r0,0),(r1,d.length)],n);b.M=o
def tarascas():
    b=B();b.lathe('trim',0,0,[(6,-.6),(6,.55),(6.2,.55),(6.2,.8),(5.5,.8),(5.5,.1)],40,0,False);b.lathe('water',0,0,[(5.5,.58),(.01,.58)],40)
    b.lathe('cantera',0,0,[(2.5,0),(2.5,.9),(2.1,1),(1.9,1.7),(2.1,1.8),(2.1,2.0),(.01,2.0)],12,0,False)
    for i in range(3):
        a=i*2*pi/3+pi/2
        with b.at(1.15*math.cos(a),1.15*math.sin(a),2,a-pi/2):
            b.lathe('bronze',0,0,[(.56,0),(.52,.5),(.42,1.1),(.27,1.45),(.25,1.55),(.33,1.8),(.36,2.0),(.24,2.2),(.1,2.27),(.1,2.42)],14,0,True,1,.8);ball(b,'bronze',0,.02,2.58,.2)
            b.lathe('bronze',0,-.12,[(.2,2.62),(.14,2.2),(.1,1.6),(.02,1.3)],8)
            for s in(-1,1): limb(b,'bronze',(s*.33,0,2.05),(s*.62,.05,2.5),.1,.085);limb(b,'bronze',(s*.62,.05,2.5),(s*.46,-.2,3.05),.085,.07);ball(b,'bronze',s*.46,-.2,3.08,.1,7)
    b.lathe('bronze',0,0,[(.3,4.75),(1.2,4.95),(1.75,5.3),(1.8,5.42),(1.6,5.36),(.01,5.2)],28)
    for i in range(70):
        r=1.45*math.sqrt(random.random());a=random.random()*2*pi;ball(b,random.choice(['fruit','bronze','fruit']),r*math.cos(a),r*math.sin(a),5.4+(1.5-r)*.55+random.random()*.12,.15+random.random()*.13,7)
    for i in range(14):
        a=i*2*pi/14
        for j in range(6): r0=5-j*.5;z=lambda t:.6+4*1.3*t*(1-t);p=lambda t:((5-3*t)*math.cos(a),(5-3*t)*math.sin(a),z(t));limb(b,'blanco',p(j/6),p((j+1)/6),.025,.025,4)
    return b
def kiosco():
    b=B();b.lathe('cantera',0,0,[(5.4,-.5),(5.4,1.3),(5.6,1.3),(5.6,1.5),(.01,1.5)],8,pi/8,False)
    for i in range(8):
        a=i*pi/4+pi/8;x,y=5*math.cos(a),5*math.sin(a);b.lathe('iron',x,y,[(.16,1.5),(.08,1.9),(.07,4.6),(.2,4.9)],8);a2=a+pi/4;x2,y2=5*math.cos(a2),5*math.sin(a2)
        if i!=5: limb(b,'iron',(x,y,2.5),(x2,y2,2.5),.04,.04,5)
        limb(b,'iron',(x,y,4.8),(x2,y2,4.8),.1,.1,5)
    b.lathe('iron',0,0,[(5.7,4.9),(5.6,5.1),(3,6.2),(1.2,6.6),(1.2,7.4),(1.5,7.45),(.5,8.1),(.05,9)],8,pi/8,False);b.lathe('wood',0,0,[(.01,4.88),(5.6,4.88)],8,pi/8,False);return b
def villalongin():
    b=B();b.lathe('trim',0,0,[(6.7,-.6),(6.7,.6),(6.9,.75),(6.2,.75),(6.2,.1)],36,0,False);b.lathe('water',0,0,[(6.2,.55),(.01,.55)],36);b.lathe('cantera',0,0,[(1.6,0),(1.6,1.2),(1,1.4),(.9,3),(1.3,3.1),(1.3,3.4),(.01,3.4)],8,0,False);b.lathe('bronze',0,0,[(.5,3.4),(.35,4.3),(.42,4.9),(.15,5.2),(.1,5.35)],10);ball(b,'bronze',0,0,5.5,.2);return b
def stadium(a,c,h,ang,s1='seats',s2='seats2',rows=14,track=False):
    b=B();n=72
    with b.at(0,0,0,ang):
        b.lathe('grass' if not track else 'seats',0,0,[(.01,.25),(1,.25)],n,0,False,a,c)
        if track: b.lathe('grass',0,0,[(.01,.32),(.82,.32)],n,0,False,a,c)
        b.box('grass',0,0,.2,min(105,a*1.35),min(68,c*1.2),.2)
        for q in((0,.12,68),(-52,.12,68),(52,.12,68)): b.box('blanco',q[0]*min(1,a/80),0,.41,.25,min(66,c*1.15),.02)
        d=h*1.7
        for j in range(rows):
            r0,r1=j/rows,(j+1)/rows;z0,z1=1+h*r0**1.15,1+h*r1**1.15
            V=[];F=[]
            for i in range(n):
                t=2*pi*i/n
                for r,z in((r0,z0),(r0,z1),(r1,z1)): V.append(((a+3+d*r)*math.cos(t),(c+3+d*r)*math.sin(t),z))
            F1=[];F2=[]
            for i in range(n):
                k=(i+1)%n
                (F2 if (i//6)%2 else F1).extend([(i*3,k*3,k*3+1,i*3+1),(i*3+1,k*3+1,k*3+2,i*3+2)])
            b.mesh(s1,V,F1);b.mesh(s2,V,F2)
        b.lathe('concrete',0,0,[(a+3+d,1+h),(a+3.6+d,1+h),(a+3.6+d,-2)],n,0,False,1,(c+3.6+d)/(a+3.6+d))
        for i in range(n):
            t=2*pi*i/n
            with b.at((a+4+d)*math.cos(t),(c+4+d)*math.sin(t),-2,t-pi/2): b.box('concrete',0,.3,0,1,1.4,h+3.6)
        for sx in(-1,1):
            for sy in(-1,1):
                x,y=sx*(a+d)*.82,sy*(c+d)*.82;limb(b,'concrete',(x,y,0),(x,y,h+22),.6,.35);b.box('blanco',x,y,h+22,6,.6,3.4)
    return b
def planetario():
    b=B();b.lathe('concrete',0,0,[(15,9),(15,11.6),(13.6,11.8)],32,0,False);b.dome('blanco',0,0,11.6,13.6,10.5,36);return b
J=json.load(open('data/bl.json'))
which=sys.argv[sys.argv.index('--')+1:]
W={'catedral':catedral,'acueducto':lambda:aqueduct(J['aq']),'tarascas':tarascas,'kiosco':kiosco,'villalongin':villalongin,
'sanagustin':lambda:church(37,14.5,14.5,pi/2,[(9.6,14.4,7.6,30)],(-9,4.6,3)),
'sanjose':lambda:church(47,16,17,pi/2,[(-11.4,18,9.8,39),(11.4,18,9.8,39)],(-11,6,4),portal=1.15),
'compania':lambda:church(44,17,14,-pi/2,[(-6.6,19.6,6.2,31),(6.6,19.6,6.2,31)],(-9,5.4,3.6),portal=.9),
'sanfrancisco':lambda:church(50,14.2,15,pi/2,[(12.4,20,10,31)],(-14,4.9,3.2)),
'monjas':lambda:church(78,15,14,pi/2,[(0,-34,9,33)],(-18,5.2,3.2),side=None,gable=1),
'guadalupe':lambda:church(60,17,16,pi/2,[(-11.3,25,8,36)],(-10,6.8,4.4),portal=1.1,extra=[(-10,-10,4),(10,-10,4)]),
'santarosa':lambda:church(43,12,12,pi/2,[(0,-17,6.4,25)],(-8,3.8,2.4),side=None),
'estadio_morelos':lambda:stadium(66,48,17,0),'estadio_vc':lambda:stadium(82,66,5,0,'concrete','concrete',7,True),'planetario':planetario}
SIDE={'monjas':(8,-4),'santarosa':(4,-4)}
for k in which:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    b=W[k]();b.obj(k)
    bpy.ops.export_scene.gltf(filepath=f'models/{k}.glb',export_format='GLB',export_yup=True,export_apply=True,export_texcoords=False,export_materials='EXPORT')
    if k in('catedral','sanjose','tarascas','guadalupe'):
        sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=40;sc.cycles.use_denoising=True;sc.render.resolution_x,sc.render.resolution_y=1100,900
        try:
            pr=bpy.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.get_devices();[setattr(d,'use',True) for d in pr.devices];sc.cycles.device='GPU'
        except Exception as e: print('cpu',e)
        w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(q for q in w.node_tree.nodes if q.type=='BACKGROUND');bg.inputs[0].default_value=(.45,.6,.9,1);bg.inputs[1].default_value=.7
        s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));s.data.energy=4.5;s.data.angle=.01;s.rotation_euler=(.85,.1,2.5);sc.collection.objects.link(s)
        R={'catedral':((62,120,34),(0,5,27),32),'sanjose':((-75,45,26),(0,0,14),32),'tarascas':((9,11,5),(0,0,2.8),35),'guadalupe':((-85,45,30),(0,0,13),35)}[k]
        c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));c.location=R[0];c.data.lens=R[2];c.rotation_euler=(Vector(R[1])-Vector(R[0])).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(c);sc.camera=c
        sc.view_settings.view_transform='AgX';sc.render.filepath=__import__('os').path.abspath(f'data/r_{k}.png');bpy.ops.render.render(write_still=True)
