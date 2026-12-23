# Morelia zoo in Blender: animals, enclosures, lake, entrance and the two trains. Run through blender_landmarks.py, whose helpers it uses.
ZM={'arena':((.52,.40,.27),1,0),'lago':((.075,.095,.025),.1,0),'verja':((.05,.10,.07),.7,.2),'muro':((.10,.17,.12),.9,0),'verde':((.16,.42,.10),.85,0),'palapa':((.33,.24,.13),1,0),'lona':((.86,.85,.80),.6,0),'letra':((.08,.22,.55),.6,0),
 'jirafa':((.62,.36,.13),.85,0),'cebra':((.86,.84,.79),.85,0),'tigre':((.72,.30,.06),.85,0),'elef':((.21,.19,.18),.95,0),'rino':((.30,.275,.25),.95,0),'hipo':((.20,.15,.145),.6,0),'arenoso':((.55,.37,.19),.95,0),'leonado':((.60,.40,.18),.9,0),'melena':((.20,.10,.04),1,0),
 'pardo':((.16,.09,.05),1,0),'negro':((.025,.024,.024),.8,0),'ciervo':((.38,.20,.09),.95,0),'claro':((.75,.68,.56),.95,0),'marfil':((.80,.74,.60),.5,0),'rosa':((.92,.38,.34),.8,0),'coco':((.12,.14,.07),.7,0),'rojo':((.55,.03,.03),.5,0),'amar':((.85,.55,.05),.6,0),'cielo':((.10,.42,.70),.5,0),'bote':((.28,.62,.12),.4,0),'metal':((.10,.10,.11),.35,.7)}
MATS.update(ZM)
def tube(b,m,P,n=8):
    """smooth limb through [(x,y,z,half width,half height)...]"""
    V=[];F=[];Q=[Vector(p[:3]) for p in P]
    for i,p in enumerate(P):
        t=(Q[min(i+1,len(P)-1)]-Q[max(i-1,0)]).normalized();s=Vector((0,0,1)).cross(t)
        s=s.normalized() if s.length>.2 else Vector((0,1,0));u=t.cross(s)
        V+=[tuple(Q[i]+s*(p[3]*math.cos(2*pi*k/n))+u*(p[-1]*math.sin(2*pi*k/n))) for k in range(n)]
    for i in range(len(P)-1): F+=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for k in range(n)]
    F+=[tuple(range(n))[::-1],tuple(range((len(P)-1)*n,len(P)*n))];b.mesh(m,V,F,True)
def legs(b,m,xf,xb,w,h,r,foot=None,n=6,sw=.08):
    for i,(x,s) in enumerate(((xf,1),(xf,-1),(xb,1),(xb,-1))):
        d=(sw if i in(0,3) else -sw)*h;k=-.07*h if x<0 else .03*h
        tube(b,m,[(x,s*w,h*1.12,r*1.7),(x+k,s*w,h*.55,r),(x+d,s*w,h*.12,r*.8),(x+d,s*w,0,r*1.05)],n)
        if foot: b.box(foot,x+d,s*w,0,r*2.4,r*2.2,h*.06)
def ears(b,m,x,y,z,l,w,up=.6):
    for s in(-1,1): b.mesh(m,[(x,s*y,z),(x-.25*l,s*(y+l*.5),z+l*up),(x-.1*l,s*(y+l),z+l*up*1.1),(x+w,s*(y+l*.4),z)],[(0,1,2,3),(3,2,1,0)])
def horn(b,m,P,r):
    for s in(-1,1): tube(b,m,[(x,s*y,z,r*(1-.85*i/(len(P)-1))) for i,(x,y,z) in enumerate(P)],5)
def jirafa(b):
    legs(b,'jirafa',.75,-.75,.27,2.0,.095,'pardo');tube(b,'jirafa',[(-1.15,0,2.35,.12),(-.95,0,2.35,.42,.45),(-.2,0,2.5,.5,.58),(.6,0,2.75,.46,.62),(1.0,0,2.95,.3,.42)],10)
    tube(b,'jirafa',[(.7,0,2.75,.34,.5),(1.15,0,3.35,.2,.3),(1.55,0,4.1,.15,.2),(1.85,0,4.75,.13,.16)],8);tube(b,'jirafa',[(1.72,0,4.8,.12,.15),(1.98,0,4.88,.15,.17),(2.3,0,4.7,.1,.11),(2.52,0,4.56,.07,.08)],8)
    ears(b,'jirafa',1.82,.1,4.92,.2,.05,.3);horn(b,'pardo',[(1.85,.07,4.95),(1.82,.08,5.17)],.035);tube(b,'pardo',[(-1.12,0,2.4,.04),(-1.3,0,1.9,.03),(-1.3,0,1.35,.06)],5);tube(b,'pardo',[(.95,0,3.42,.03,.08),(1.35,0,4.15,.03,.08),(1.68,0,4.8,.03,.08)],4)
def elefante(b):
    legs(b,'elef',.85,-1.0,.48,1.25,.23,None,8,.05);tube(b,'elef',[(-1.75,0,1.75,.25),(-1.45,0,1.85,.72,.8),(-.4,0,1.95,.92,1.0),(.7,0,2.0,.82,.92),(1.25,0,2.15,.5,.62)],12);tube(b,'elef',[(1.1,0,2.2,.45,.55),(1.6,0,2.5,.46,.55),(2.0,0,2.35,.36,.42),(2.25,0,1.9,.21),(2.4,0,1.2,.15),(2.4,0,.55,.1),(2.55,0,.25,.08)],10)
    for s in(-1,1): V=[(1.35,s*.42,2.75),(1.0,s*.75,2.8),(.75,s*.95,2.45),(.85,s*.9,1.95),(1.15,s*.7,1.65),(1.4,s*.44,2.0)];b.mesh('elef',V,[tuple(range(6)),tuple(range(6))[::-1]])
    horn(b,'marfil',[(2.05,.2,1.95),(2.35,.24,1.6),(2.7,.2,1.6)],.055);tube(b,'elef',[(-1.72,0,1.9,.06),(-1.95,0,1.3,.035),(-1.95,0,.85,.06)],5)
def rinoceronte(b):
    legs(b,'rino',.85,-.85,.38,.75,.17,None,7,.05);tube(b,'rino',[(-1.55,0,1.05,.2),(-1.25,0,1.15,.55,.6),(0,0,1.15,.72,.68),(.9,0,1.25,.6,.62),(1.4,0,1.15,.36,.42),(1.8,0,.9,.25,.28),(2.2,0,.68,.18,.2)],11);tube(b,'marfil',[(2.1,0,.82,.09),(2.22,0,1.1,.05),(2.2,0,1.36,.01)],6);tube(b,'marfil',[(1.85,0,1.05,.07),(1.88,0,1.28,.01)],5);ears(b,'rino',1.35,.18,1.5,.16,.04,1.1)
def hipopotamo(b): legs(b,'hipo',.75,-.8,.38,.45,.16,None,7,.04);tube(b,'hipo',[(-1.5,0,.8,.2),(-1.2,0,.9,.6,.58),(0,0,.88,.75,.68),(.9,0,.95,.6,.58),(1.35,0,.95,.36,.38),(1.75,0,.8,.32,.27),(2.1,0,.7,.36,.27),(2.25,0,.68,.25,.18)],11);ears(b,'hipo',1.35,.2,1.25,.1,.03,1)
def equino(b,m,crin='negro',k=1.):
    legs(b,m,.55*k,-.6*k,.17*k,.72*k,.06*k,'negro');tube(b,m,[(-.88*k,0,1.05*k,.12*k),(-.65*k,0,1.1*k,.3*k,.32*k),(0,0,1.05*k,.33*k,.35*k),(.55*k,0,1.1*k,.27*k,.33*k),(.82*k,0,1.25*k,.17*k,.25*k),(1.05*k,0,1.55*k,.11*k,.17*k),(1.15*k,0,1.68*k,.11*k,.14*k)],9);tube(b,m,[(1.05*k,0,1.72*k,.1*k),(1.3*k,0,1.6*k,.1*k,.12*k),(1.58*k,0,1.38*k,.065*k,.07*k)],7);ears(b,m,1.08*k,.05*k,1.78*k,.1*k,.03,1.6)
    tube(b,crin,[(.68*k,0,1.5*k,.025,.07*k),(.92*k,0,1.72*k,.025,.08*k),(1.08*k,0,1.86*k,.025,.06*k)],4);tube(b,crin,[(-.88*k,0,1.15*k,.03),(-1.02*k,0,.7*k,.05),(-1.0*k,0,.45*k,.02)],5)
def cebra(b): equino(b,'cebra')
def antilope(b,m='arenoso',k=.85,h=True):
    legs(b,m,.42*k,-.45*k,.13*k,.78*k,.04*k,None,5);tube(b,m,[(-.7*k,0,1.05*k,.08*k),(-.5*k,0,1.05*k,.2*k,.22*k),(0,0,1.0*k,.22*k,.26*k),(.45*k,0,1.08*k,.18*k,.25*k),(.68*k,0,1.3*k,.09*k,.13*k),(.82*k,0,1.6*k,.075*k,.09*k)],8);tube(b,m,[(.74*k,0,1.64*k,.08*k),(.95*k,0,1.6*k,.075*k,.085*k),(1.18*k,0,1.45*k,.04*k)],6);ears(b,m,.78*k,.05*k,1.68*k,.15*k,.03,.8);b.box('claro',-.72*k,0,1.0*k,.05,.14*k,.16*k)
    if h: horn(b,'negro',[(.8*k,.04*k,1.7*k),(.68*k,.1*k,1.95*k),(.74*k,.12*k,2.2*k)],.022*k)
def ciervo(b):
    antilope(b,'ciervo',1.,False)
    for s in(-1,1): P=[(.8,s*.05,1.7),(.62,s*.22,2.0),(.7,s*.36,2.35)];limb(b,'claro',P[0],P[1],.022,.018,4);limb(b,'claro',P[1],P[2],.018,.008,4);limb(b,'claro',(.7,s*.15,1.88),(.95,s*.2,2.08),.014,.006,4);limb(b,'claro',P[1],(.42,s*.3,2.3),.014,.006,4)
def cabra(b): antilope(b,random.choice(('claro','pardo','claro','negro')),.55)
def bovino(b,m,k=1.,joroba=.0,cuer=((1.35,.2,1.35),(1.4,.42,1.5),(1.3,.4,1.75)),bar=None):
    legs(b,m,.6*k,-.8*k,.24*k,.62*k,.085*k,'negro');tube(b,m,[(-1.2*k,0,1.1*k,.15*k),(-.95*k,0,1.12*k,.36*k,.38*k),(0,0,1.12*k,.42*k,.45*k),(.55*k,0,(1.22+joroba*.5)*k,.42*k,(.52+joroba)*k),(.95*k,0,1.2*k,.28*k,.38*k),(1.25*k,0,1.12*k,.2*k,.26*k),(1.62*k,0,.88*k,.13*k,.15*k)],10);horn(b,'negro' if m!='ciervo' else 'marfil',[(x*k,y*k,z*k) for x,y,z in cuer],.05*k);tube(b,m,[(-1.18*k,0,1.2*k,.04),(-1.32*k,0,.75*k,.03),(-1.3*k,0,.45*k,.06)],5)
    if bar: tube(b,bar,[(.55*k,0,1.1*k,.45*k,.5*k),(1.05*k,0,1.02*k,.33*k,.42*k),(1.3*k,0,.8*k,.16*k,.26*k)],8)
def bisonte(b): bovino(b,'pardo',1.1,.22,((1.15,.22,1.4),(1.12,.4,1.5),(1.15,.38,1.7)),'negro')
def nu(b): bovino(b,'elef',.9,.05,((1.2,.12,1.42),(1.25,.36,1.36),(1.22,.4,1.62)),'negro')
def watusi(b): bovino(b,'ciervo',1.,.05,((1.15,.12,1.45),(1.1,.6,1.7),(1.05,.62,2.3)))
def camello(b):
    legs(b,'arenoso',.65,-.7,.22,1.05,.085,None,6);tube(b,'arenoso',[(-1.15,0,1.45,.12),(-.9,0,1.5,.32,.35),(-.45,0,1.62,.36,.46),(-.1,0,1.72,.36,.52),(.35,0,1.6,.36,.45),(.8,0,1.5,.27,.34),(1.15,0,1.4,.15,.2),(1.45,0,1.65,.11,.14),(1.6,0,2.1,.1,.12)],10);tube(b,'arenoso',[(-.42,0,2.0,.16,.1),(-.1,0,2.35,.12,.14),(.2,0,2.0,.16,.1)],7);tube(b,'arenoso',[(1.5,0,2.14,.1,.12),(1.75,0,2.2,.11,.13),(2.08,0,2.05,.07,.08)],7);ears(b,'arenoso',1.55,.07,2.26,.08,.03,1)
def felino(b,m,mel=False):
    legs(b,m,.55,-.6,.15,.55,.07,None,6,.16);tube(b,m,[(-.95,0,.8,.12),(-.7,0,.82,.24,.27),(0,0,.78,.24,.27),(.55,0,.84,.25,.3),(.85,0,.95,.18,.22)],9);tube(b,m,[(.75,0,1.0,.14),(.98,0,1.08,.2,.2),(1.2,0,1.0,.13,.13),(1.32,0,.95,.08,.08)],8);ears(b,m,.95,.1,1.22,.08,.03,1.2);tube(b,m,[(-.92,0,.85,.045),(-1.25,0,.55,.035),(-1.6,0,.5,.03),(-1.85,0,.62,.04)],5)
    if mel: tube(b,'melena',[(.45,0,.95,.2,.28),(.72,0,1.02,.34,.4),(.95,0,1.08,.31,.34),(1.02,0,1.08,.2,.24)],9)
def tigre(b): felino(b,'tigre')
def leon(b): felino(b,'leonado',random.random()<.5)
def oso(b): m=random.choice(('pardo','negro'));legs(b,m,.55,-.6,.24,.55,.13,None,7,.1);tube(b,m,[(-1.0,0,.85,.16),(-.75,0,.9,.42,.42),(0,0,.92,.45,.44),(.6,0,1.0,.38,.42),(.95,0,1.0,.24,.27),(1.2,0,.98,.2,.2),(1.5,0,.86,.09,.09)],10);ears(b,m,1.05,.12,1.16,.1,.03,1)
def avestruz(b): [tube(b,'claro',[(.0,s*.12,1.15,.09),(-.08+s*.06,s*.12,.6,.035),(.02+s*.06,s*.12,0,.03)],5) for s in(-1,1)];tube(b,'negro',[(-.75,0,1.45,.1),(-.4,0,1.4,.3,.3),(.1,0,1.35,.33,.34),(.45,0,1.4,.16,.2)],9);tube(b,'claro',[(.4,0,1.4,.09),(.62,0,1.75,.05),(.6,0,2.2,.045),(.66,0,2.42,.06),(.78,0,2.44,.055),(.95,0,2.4,.02)],6);b.box('claro',-.78,0,1.38,.18,.2,.18)
def flamenco(b): [tube(b,'rosa',[(0,s*.05,.75,.02),(0,s*.05,0,.013)],4) for s in(-1,1)];tube(b,'rosa',[(-.32,0,.8,.03),(-.12,0,.86,.13,.13),(.12,0,.88,.11,.12),(.24,0,.95,.04),(.36,0,1.12,.03),(.26,0,1.3,.028),(.3,0,1.45,.035),(.4,0,1.44,.04),(.46,0,1.34,.02)],6)
def cocodrilo(b): [limb(b,'coco',(x,s*.2,.18),(x+.05,s*.42,0),.06,.05,5) for x in(.45,-.5) for s in(-1,1)];tube(b,'coco',[(-2.1,0,.08,.02),(-1.4,0,.14,.09,.09),(-.7,0,.2,.2,.14),(0,0,.22,.27,.17),(.6,0,.22,.2,.15),(.9,0,.24,.17,.12),(1.3,0,.17,.1,.07),(1.65,0,.14,.07,.045)],8)
def mono(b): tube(b,'pardo',[(-.15,0,.12,.1),(-.05,0,.35,.13),(.05,0,.55,.1)],6);ball(b,'pardo',.1,0,.72,.1,7);tube(b,'pardo',[(-.18,0,.15,.03),(-.4,0,.3,.02),(-.38,0,.6,.02)],4);[limb(b,'pardo',(.05,s*.1,.48),(.2,s*.12,.1),.035,.03,4) for s in(-1,1)]
def texto(b,m,t,size,ext=.06):
    """lettering facing local +y, centred on x"""
    c=bpy.data.curves.new('t','FONT');c.body=t;c.size=size;c.extrude=ext;c.resolution_u=2;c.align_x='CENTER';o=bpy.data.objects.new('t',c);bpy.context.collection.objects.link(o);me=o.to_mesh()
    b.mesh(m,[(-v.co.x,v.co.z,v.co.y) for v in me.vertices],[tuple(p.vertices) for p in me.polygons]);o.to_mesh_clear();bpy.data.objects.remove(o)
def prism(b,m,P,h,lift=0,cap=None,dn=.6):
    for p,q in zip(P,P[1:]+P[:1]): b.poly(m,[(p[0],p[1],p[2]-dn),(q[0],q[1],q[2]-dn),(q[0],q[1],h),(p[0],p[1],h)])
    if cap: b.poly(cap,[(p[0],p[1],h) for p in P])
def shed(b,P,h,i):
    z=max(p[2] for p in P);n=len(P);cx,cy=sum(p[0] for p in P)/n,sum(p[1] for p in P)/n;big=max(math.hypot(p[0]-cx,p[1]-cy) for p in P);w=('cream','wood','verde','cream','mamp')[i%5];prism(b,w,P,z+h);r='palapa' if big<4.2 or i%4==1 else 'roof'
    o=[(cx+(p[0]-cx)*(1+.55/max(1,big)),cy+(p[1]-cy)*(1+.55/max(1,big)),z+h-.12) for p in P];u=[(cx+(p[0]-cx)*.12,cy+(p[1]-cy)*.12,z+h+min(2.6,big*.42)) for p in P]
    for k in range(n): b.poly(r,[o[k],o[(k+1)%n],u[(k+1)%n],u[k]])
    b.poly(r,u);b.poly('wood',o[::-1])
    k=max(range(n),key=lambda k:math.dist(P[k],P[(k+1)%n]));p,q=P[k],P[(k+1)%n];L=math.dist(p[:2],q[:2])
    if L>3:
        with b.at((p[0]+q[0])/2,(p[1]+q[1])/2,z,math.atan2(q[1]-p[1],q[0]-p[0])+pi): b.poly('shade',[(.6,.04,0),(-.6,.04,0),(-.6,.04,2.1),(.6,.04,2.1)])
def fence(b,P,h=1.9,m='verja'):
    for p,q in zip(P,P[1:]+P[:1]):
        limb(b,m,(p[0],p[1],p[2]-.2),(p[0],p[1],p[2]+h),.06,.06,4)
        for k in(.12,.42,.72,1): limb(b,m,(p[0],p[1],p[2]+h*k-.04),(q[0],q[1],q[2]+h*k-.04),.028,.028,3)
def boat(b,x,y,z,a,kind):
    with b.at(x,y,z,a):
        if kind==0:   # pedal boat with awning
            for s in(-1,1): tube(b,'bote',[(-1.5,s*.55,.1,.1),(-1.1,s*.55,.16,.3,.24),(.9,s*.55,.16,.3,.24),(1.6,s*.55,.25,.08)],7)
            b.box('blanco',-.1,0,.25,2.3,1.4,.16);[b.box('blanco',-.4,s*.35,.4,.5,.5,.5) for s in(-1,1)];[limb(b,'metal',(u,s*.6,.35),(u,s*.6,1.75),.025,.025,4) for u in(-.9,.6) for s in(-1,1)];b.box(('cielo','lona')[int(x*7)%2],-.15,0,1.75,1.8,1.5,.07)
        else:   # rowing boat painted like a big cat
            V=[];W=[(-1.9,.35,.45),(-1.2,.62,.38),(0,.72,.34),(1.2,.55,.4),(2.0,.04,.6)];F=[]
            for u,w,h in W: V+=[(u,-w,h),(u,-w*.55,-.05),(u,w*.55,-.05),(u,w,h)]
            for i in range(4): F+=[(i*4+k,i*4+k+1,i*4+k+5,i*4+k+4) for k in range(3)];F+=[(i*4+k+4,i*4+k+5,i*4+k+1,i*4+k) for k in range(3)]
            b.mesh('jirafa',V,F+[(3,2,1,0)]);[b.box('wood',u,0,.25,.25,1.1,.05) for u in(-.9,.3)]
def zoo():
    b=B();D=PAL['zoo'];lz=D['lz'];R=random.Random(4)
    b.poly('lago',[(x,y,lz+.22) for x,y in D['lake'][::(1 if poly_ccw(D['lake']) else -1)]])   # lake with a stone rim
    L=D['lake']
    for i,(p,q) in enumerate(zip(L,L[1:]+L[:1])):
        n=max(1,int(math.dist(p,q)/1.7))
        for k in range(n): t=(k+R.random()*.6)/n;r=.45+R.random()*.45;b.lathe('mamp',p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,[(r,lz-.3),(r*1.05,lz+.15),(r*.6,lz+.2+r*.45)],6,R.random()*3)
    ix,iy=-61,-311   # island and the tall jet
    b.lathe('mamp',ix,iy,[(8.5,lz-.5),(8,lz+.35),(6.5,lz+.6)],22,0,True,1.25,.8);b.lathe('hedge',ix,iy,[(6.6,lz+.55),(4,lz+1.0),(.01,lz+1.2)],22,0,True,1.25,.8)
    for i in range(9): t=i*2.4;r=1.2+i*.55;h=4+R.random()*4;x,y=ix+r*1.2*math.cos(t),iy+r*.7*math.sin(t);limb(b,'wood',(x,y,lz+.6),(x+.3,y,lz+h*.7),.16,.1,6);[ball(b,'hedge',x+R.uniform(-1,1),y+R.uniform(-1,1),lz+h*(.75+.2*k),1.7-.3*k,8) for k in range(3)]
    jx,jy=-40,-293
    for k in range(3): b.lathe('jet',jx+(k-1)*.18,jy+(k%2)*.2,[(.16,lz),(.24,lz+9),(.42,lz+16),(.55,lz+19),(.3,lz+20.6+.6*k),(.02,lz+21.4+.6*k)],7)
    
    for i in range(26):   # drops falling back in thin arcs
        t=i*2.4;r=1.6+(i%5)*.75;h=20-(i%4)*2.2;Q=[(jx+r*u*math.cos(t),jy+r*u*math.sin(t),lz+h*(1-u**2.6)) for u in(.12,.45,.7,.88,1)];[limb(b,'jet',p,q,.09,.12,4) for p,q in zip(Q,Q[1:])]
    for i,(x,y,k) in enumerate([(-85,-272,0),(-100,-300,0),(-20,-268,0),(15,-262,0),(50,-255,0),(80,-250,1),(-110,-330,1),(-70,-285,0),(30,-275,1),(-5,-283,0)]): boat(b,x,y,lz+.25,R.random()*6.28,k)
    for i in range(7): boat(b,-59+i*2.5,-264-abs(i-3)*.7,lz+.25,pi/2,0)   # moored by the landing
    for p in D['named']['mar'][:1]: pass
    P=D['named']['mar'];cx,cy=sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P);z=max(max(p[2] for p in P),lz+.8);b.lathe('cantera',cx,cy,[(7.2,lz-.4),(7.2,z+.1),(.01,z+.1)],20,0,False);[limb(b,'wood',(cx+5.8*math.cos(t*pi/5),cy+5.8*math.sin(t*pi/5),z),(cx+5.8*math.cos(t*pi/5),cy+5.8*math.sin(t*pi/5),z+3),.14,.12,6) for t in range(10)];b.lathe('palapa',cx,cy,[(7.6,z+2.6),(7.6,z+2.8),(3.5,z+5.3),(.05,z+7.4)],20,0,False);b.lathe('wood',cx,cy,[(7.5,z+2.65),(.01,z+5)],20,0,False);b.box('wood',cx,cy-9,lz+.45,14,3,.14)
    T=D['rail'];n=len(T);nrm=[]   # narrow-gauge line round the lake
    for i in range(n): a,c=T[i-1],T[(i+1)%n];l=math.dist(a[:2],c[:2]);nrm.append((-(c[1]-a[1])/l,(c[0]-a[0])/l))
    zt=max(lz+.55,max(p[2] for p in T)+.3);e=lambda i,o,z:(T[i%n][0]+nrm[i%n][0]*o,T[i%n][1]+nrm[i%n][1]*o,z);ZT[0]=zt
    for i in range(n):
        b.poly('mamp',[e(i,-1.2,zt),e(i+1,-1.2,zt),e(i+1,1.2,zt),e(i,1.2,zt)]);[b.poly('mamp',[e(i,s*1.2,zt),e(i+1,s*1.2,zt),e(i+1,s*2.0,zt-1.1),e(i,s*2.0,zt-1.1)][::s]) for s in(-1,1)]
        for s in(-.38,.38): b.poly('metal',[e(i,s-.035,zt+.16),e(i+1,s-.035,zt+.16),e(i+1,s+.035,zt+.16),e(i,s+.035,zt+.16)]);b.poly('metal',[e(i,s+.035,zt+.16),e(i+1,s+.035,zt+.16),e(i+1,s+.035,zt),e(i,s+.035,zt)]);b.poly('metal',[e(i+1,s-.035,zt+.16),e(i,s-.035,zt+.16),e(i,s-.035,zt),e(i+1,s-.035,zt)])
        a=math.atan2(T[(i+1)%n][1]-T[i][1],T[(i+1)%n][0]-T[i][0])
        for k in range(5):
            f=k/5
            with b.at(T[i][0]+(T[(i+1)%n][0]-T[i][0])*f,T[i][1]+(T[(i+1)%n][1]-T[i][1])*f,zt,a): b.box('wood',0,0,0,.18,1.3,.09)
    for name,P,g in D['enc']: fence(b,P,2.6 if name in('tigres','leones','osos','chita','oso') else 1.8)
    for k,P in D['pond'].items(): z=P[-1];P=P[:-1];cx,cy=sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P);b.poly('mamp',[(cx+(p[0]-cx)*1.12,cy+(p[1]-cy)*1.12,z+.13) for p in P]);b.poly('lago',[(p[0],p[1],z+.18) for p in P])
    for i,(P,h) in enumerate(D['shed']): shed(b,P,h,i)
    for k,h,m,r in(('aq',4.2,'cielo','blanco'),('herp',3.6,'verde','roof'),('aud',3.4,'cream','palapa')):
        P=D['named'][k];z=max(p[2] for p in P);prism(b,m,P,z+h,cap=r);prism(b,'trim',[(p[0],p[1],z+h-.35) for p in P],z+h+.25,dn=0)
        a=max(range(len(P)),key=lambda q:math.dist(P[q],P[(q+1)%len(P)]));p,q=P[a],P[(a+1)%len(P)]
        with b.at((p[0]+q[0])/2,(p[1]+q[1])/2,z,math.atan2(q[1]-p[1],q[0]-p[0])+pi):
            for s in range(-3,4): b.poly('shade',[(s*2.2+.8,.05,1),(s*2.2-.8,.05,1),(s*2.2-.8,.05,2.6),(s*2.2+.8,.05,2.6)]) if abs(s*2.2)<math.dist(p[:2],q[:2])/2-1 else 0
            if k!='aud': 
                with b.at(0,.12,h-1.15): texto(b,'blanco',{'aq':'ACUARIO','herp':'HERPETARIO'}[k],1.0)
    P=D['named']['tent'];cx,cy=sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P);z=max(p[2] for p in P);far=[math.dist(p[:2],(cx,cy)) for p in P];mx=max(far)   # white sail roof
    rim=[(p[0],p[1],z+(3.0 if f>.72*mx else 4.6)) for p,f in zip(P,far)];V=rim+[((p[0]+cx)/2,(p[1]+cy)/2,z+5.7) for p in P]+[(cx,cy,z+8.6)];n=len(P);F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[(n+i,n+(i+1)%n,2*n) for i in range(n)];b.mesh('lona',V,F+[f[::-1] for f in F],False);limb(b,'metal',(cx,cy,z-.2),(cx,cy,z+8.8),.12,.09,8);[limb(b,'metal',(p[0],p[1],z-.2),(p[0],p[1],z+3.2),.09,.09,6) for p,f in zip(P,far) if f>.72*mx]
    fx,fy,fz,fr=D['fount'];b.lathe('cream',fx,fy,[(fr+.5,fz-.6),(fr+.5,fz+.55),(fr,fz+.55),(fr,fz)],40,0,False);b.lathe('cielo',fx,fy,[(fr,fz+.4),(.01,fz+.4)],40);b.lathe('cream',fx,fy,[(3.2,fz),(3.2,fz+.9),(2.8,fz+.9),(2.8,fz+.6)],24,0,False);b.lathe('jet',fx,fy,[(.35,fz+.4),(.5,fz+5),(.8,fz+7),(.02,fz+8.5)],8)
    for i in range(12): t=i*pi/6;x,y=fx+(fr-1.5)*math.cos(t),fy+(fr-1.5)*math.sin(t);[limb(b,'jet',(x+(fx-x)*u,y+(fy-y)*u,fz+.4+9*u*(1-u*1.6)),(x+(fx-x)*(u+.14),y+(fy-y)*(u+.14),fz+.4+9*(u+.14)*(1-(u+.14)*1.6)),.09,.11,5) for u in(0,.14,.28,.42)]
    for p,q in D['wall']:
        d=(q[0]-p[0],q[1]-p[1]);l=math.hypot(*d);nx,ny=-d[1]/l*.12,d[0]/l*.12;P=[(p[0]-nx,p[1]-ny,p[2]),(q[0]-nx,q[1]-ny,q[2]),(q[0]+nx,q[1]+ny,q[2]),(p[0]+nx,p[1]+ny,p[2])]
        for u,v in zip(P,P[1:]+P[:1]): b.poly('muro',[(u[0],u[1],u[2]-.8),(v[0],v[1],v[2]-.8),(v[0],v[1],v[2]+2.4),(u[0],u[1],u[2]+2.4)])
        b.poly('verde',[(u[0],u[1],u[2]+2.4) for u in P]);b.box('verde',p[0],p[1],p[2]-.6,.4,.4,3.2)
    for x,y,z in D['lamps']: b.lathe('verja',x,y,[(.16,z-.2),(.14,z+.4),(.06,z+.5),(.05,z+3.4)],6);b.lathe('dial',x,y,[(.05,z+3.4),(.2,z+3.55),(.22,z+3.8),(.05,z+4.0)],8)
    for i,(x,y,z) in enumerate(D['park']):
        if i%6!=4: c=('marfil','rojo','elef','metal','cielo')[i*7%5];b.box(c,x,y,z+.45,4.2,1.75,.55);b.box('negro' if i%3 else 'metal',x-.2,y,z+1.0,2.3,1.55,.5);[b.box('negro',x+u,y+v,z+.05,.62,.2,.6) for u in(-1.3,1.3) for v in(-.8,.8)]
    portada(b,*D['gate']);juegos(b,*D['play'])
    J={k:globals()[k] for k in('jirafa','elefante','rinoceronte','hipopotamo','cebra','antilope','ciervo','cabra','bisonte','nu','watusi','camello','tigre','leon','oso','avestruz','flamenco','cocodrilo')}
    for k,x,y,z,a,s in D['an']:
        o=b.M.copy()
        if k=='cocodrilo':   # afloat: only the back shows above the pond
            for P in D['pond'].values():
                R=P[:-1]
                if sum((p[1]>y)!=(q[1]>y) and x<(q[0]-p[0])*(y-p[1])/(q[1]-p[1])+p[0] for p,q in zip(R,R[1:]+R[:1]))%2: z=P[-1]+.18-.24*s;print('crocodile afloat')
        with b.at(x,y,z-.02+{'flamenco':.12}.get(k,0),a): b.M=b.M@Matrix.Scale(s,4);J[k](b)
        b.M=o
    monos(b,D)
    # big flight cage for the birds, south of the lake
    x,y=85,-296;z=lz+.6;N=18;f=lambda i,t:(x+11*math.cos(t)*math.cos(2*pi*i/N),y+8*math.cos(t)*math.sin(2*pi*i/N),z+(9*math.sin(t)))
    for i in range(N):
        for t in range(6): p,q=t*pi/12,(t+1)*pi/12;limb(b,'verja',f(i,p),f(i,q),.05,.05,4);limb(b,'verja',f(i,p),f(i+1,p),.03,.03,3)
    # road train, painted like a zebra, waiting past the entrance
    with b.at(-128,-201.5,D['gate'][2],.03): locozebra(b)
    return b
def poly_ccw(P): return sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(P,P[1:]+P[:1]))>0
ZT=[0]
def monos(b,D):   # climbing frames on the monkey ground
    P=next(p for n,p,g in D['enc'] if n=='monos');cx,cy,z=[sum(p[i] for p in P)/len(P) for i in range(3)];R=random.Random(2)
    for k in range(4):
        x,y=cx+(-15,-3,9,17)[k],cy+(4,-7,5,-5)[k];Q=[(x+dx,y+dy) for dx in(-2.2,2.2) for dy in(-1.8,1.8)];[limb(b,'wood',(u,v,z-.5),(u,v,z+4.2),.12,.1,6) for u,v in Q];b.box('wood',x,y,z+2.4,4.8,4.0,.12);b.lathe('palapa',x,y,[(3.6,z+4.1),(1.8,z+5.2),(.05,z+6.0)],8,pi/8,False);limb(b,'wood',(x+2.2,y,z+3.6),(x+7,y+1,z+.2),.09,.09,5);limb(b,'arenoso',(x-2.2,y,z+3.9),(x-5,y+2,z+3.0),.03,.03,4);limb(b,'wood',(x-5,y+2,z-.3),(x-5,y+2,z+3.6),.12,.08,6)
        for m in range(3):
            with b.at(x+R.uniform(-1.8,1.8),y+R.uniform(-1.5,1.5),z+2.52,R.random()*6): mono(b)
def portada(b,x,y,z):   # main gate on Calzada Juárez; the street is on the west (-x)
    with b.at(x-6,y,z,pi/2):   # local +y looks west, to the street
        w=26
        for u in(-13,-6.5,0,6.5,13): b.box('cantera' if u in(-13,13) else 'verde',u,0,-.8,1.3,1.6,4.8);b.box('mamp',u,0,-.8,1.45,1.75,1.7)
        b.box('verde',0,0,3.9,w+3,3.4,.55);[b.box('verde',u*1.5,1.2,3.5,.35,4.4,.9) for u in range(-9,10)]
        b.box('blanco',0,2.7,4.45,w+3,.3,1.9);b.box('verde',0,2.7,6.35,w+3.4,.5,.16)
        for i in range(12):   # row of coloured animals on the sign
            c=('amar','cielo','rosa','verde','orange','letra')[i%6]
            with b.at(-13.2+i*2.4,2.9,4.62): b.box(c,0,0,.12,.75,.05,.3);b.box(c,.42,0,.3,.24,.05,.3);[b.box(c,q,0,0,.1,.05,.18) for q in(-.28,.28)]
        with b.at(0,2.9,5.2): texto(b,'letra','PARQUE ZOOLÓGICO DE MORELIA',1.25,.05)
        for u in(-9.75,-3.25,3.25,9.75):
            for q in range(-8,9): b.box('negro',u+q*.31,0,0,.05,.05,2.9)
            for h in(.3,1.5,2.8): b.box('negro',u,0,h,5.2,.07,.07)
        for s in(-1,1):   # ticket offices
            b.box('verde',s*17.5,-.5,-.8,7,4.6,4.5);b.box('blanco',s*17.5,-.5,3.7,7.6,5.2,.35);b.box('mamp',s*17.5,-.5,-.8,7.1,4.7,1.8)
            for q in(-1.8,1.8): b.poly('shade',[(s*17.5+q+.8,1.85,1.3),(s*17.5+q-.8,1.85,1.3),(s*17.5+q-.8,1.85,2.6),(s*17.5+q+.8,1.85,2.6)])
            with b.at(s*17.5,1.9,2.85): texto(b,'blanco','TAQUILLA',.6,.03)
        o=b.M.copy()
        with b.at(3.2,-.2,4.45,pi*.96): b.M=b.M@Matrix.Scale(1.05,4);jirafa(b)
        b.M=o
        with b.at(-3.4,-.2,4.45,0.1): b.M=b.M@Matrix.Scale(1.15,4);rinoceronte(b)
        b.M=o
        for u in range(-10,11,2): b.lathe('negro',u,10,[(.13,-.6),(.13,.95),(.01,1.0)],8)
def juegos(b,x,y,z):   # playground
    with b.at(x,y,z,.75):
        for i,(u,c) in enumerate(((-6,'rojo'),(1,'cielo'),(8,'amar'))):
            for dx in(-1,1):
                for dy in(-1,1): limb(b,'metal',(u+dx,dy,-.4),(u+dx,dy,3.4),.06,.06,5)
            b.box('wood',u,0,1.6,2.2,2.2,.1);b.lathe(c,u,0,[(1.9,3.3),(.03,4.7)],4,pi/4,False);tube(b,('amar','rojo','cielo')[i],[(u,1.0,1.75,.4,.06),(u,2.2,1.1,.4,.06),(u,3.6,.35,.4,.06),(u,4.3,.28,.4,.06)],6)
        for k in(-9,-5):
            for s in(-1.6,1.6): limb(b,'rojo',(k+s,-6.8,-.3),(k+s,-6,2.6),.05,.05,5);limb(b,'rojo',(k+s,-5.2,-.3),(k+s,-6,2.6),.05,.05,5)
            limb(b,'rojo',(k-1.6,-6,2.6),(k+1.6,-6,2.6),.05,.05,5)
            for s in(-.7,.7): b.box('negro',k+s,-6,.55,.5,.25,.05);[limb(b,'metal',(k+s+q,-6,.6),(k+s+q,-6,2.6),.012,.012,3) for q in(-.22,.22)]
def wheels(b,xs,w,r,m='negro'):
    for x in xs:
        for s in(-1,1): o=b.M.copy();b.M=o@Matrix.Translation((x,s*w,r))@Matrix.Rotation(pi/2,4,'X');b.lathe(m,0,0,[(.01,-.05),(r,-.05),(r,.05),(.01,.05)],14,0,False);b.M=o
def cyl(b,m,x0,x1,z,pr,n=18): o=b.M.copy();b.M=o@Matrix.Translation((x0,0,z))@Matrix.Rotation(pi/2,4,'Y');b.lathe(m,0,0,[(r,t*(x1-x0)) for r,t in pr],n);b.M=o
def zooloco():   # Tren Vía engine no. 23: black, red-rimmed stack, silver smokebox, big cowcatcher; faces +x
    b=B();wheels(b,(-1.0,-.25,.5),.42,.3);wheels(b,(1.25,),.42,.2);b.box('negro',-.1,0,.42,3.7,.95,.16);cyl(b,'negro',-.6,1.45,1.05,[(.01,0),(.42,0),(.42,.3),(.44,.31),(.44,.35),(.42,.36),(.42,.7),(.44,.71),(.44,.75),(.42,.76),(.42,1)]);cyl(b,'gris',1.45,1.56,1.05,[(.42,0),(.42,.6),(.34,1),(.01,1)]);cyl(b,'rojo',1.55,1.6,1.05,[(.2,0),(.2,1),(.01,1)],16)
    with b.at(1.62,0,.94,-pi/2): texto(b,'blanco','23',.26,.01)
    b.lathe('negro',1.1,0,[(.13,1.4),(.13,1.75),(.3,2.05),(.32,2.15)],14);b.lathe('rojo',1.1,0,[(.32,2.12),(.34,2.2),(.2,2.26),(.01,2.26)],14);b.lathe('rojo',.45,0,[(.18,1.4),(.18,1.62),(.02,1.78)],12);b.lathe('gold',-.1,0,[(.13,1.42),(.15,1.55),(.02,1.72)],10)
    cyl(b,'gris',1.35,1.62,1.68,[(.15,0),(.17,.9),(.01,1)],10);b.box('negro',-1.25,0,.55,1.2,1.15,.75);[b.box('negro',-1.25+u,v,1.3,.09,.09,.85) for u in(-.55,.55) for v in(-.52,.52)];b.box('rojo',-1.25,0,2.12,1.6,1.45,.09);b.box('rojo',-1.25,.585,.7,1.0,.02,.45);b.box('rojo',-1.25,-.585,.7,1.0,.02,.45)
    for i in range(9): y=(i-4)*.12;limb(b,'negro',(1.7,y,.5),(2.35-abs(y)*.7,y*1.35,.1),.022,.022,4)
    b.box('negro',1.72,0,.42,.1,1.15,.14);b.box('negro',2.0,0,.08,.5,.9,.05);[limb(b,'metal',(-1.0,s*.5,.32),(.55,s*.5,.32),.03,.03,5) for s in(-1,1)];return b
def zoocoche():   # open passenger car
    b=B();wheels(b,(-1.1,1.1),.42,.2);b.box('negro',0,0,.36,3.5,1.1,.12);b.box('rojo',0,0,.48,3.4,1.25,.1)
    for s in(-1,1): b.box('rojo',0,s*.6,.58,3.4,.05,.42);b.box('amar',0,s*.63,.72,3.3,.02,.1);[b.box('negro',u,s*.58,1.0,.06,.06,1.05) for u in(-1.65,-.55,.55,1.65)]
    b.box('rojo',0,0,2.05,3.7,1.45,.08);b.box('lona',0,0,2.13,3.4,1.2,.05)
    for u in(-1.2,-.4,.4,1.2): b.box('wood',u,0,.82,.4,1.05,.06);b.box('wood',u-.2,0,.88,.05,1.05,.4)
    limb(b,'metal',(1.75,0,.42),(2.0,0,.42),.04,.04,5);return b
def locozebra(b):
    cyl(b,'cebra',.2,2.6,1.35,[(.01,0),(.7,0),(.72,.5),(.72,.92),(.6,1)]);cyl(b,'negro',2.55,2.68,1.35,[(.66,0),(.6,.8),(.01,1)]);b.box('negro',.6,0,.45,4.6,1.5,.25);b.lathe('negro',1.9,0,[(.17,2.0),(.17,2.6),(.26,2.65),(.26,2.9),(.05,2.9)],12);b.box('cebra',-.9,0,.6,1.9,1.7,1.3);[b.box('cebra',-.9+u,v,1.9,.1,.1,.9) for u in(-.85,.85) for v in(-.78,.78)];b.box('blanco',-.9,0,2.75,2.3,1.95,.12)
    for i in range(9): y=(i-4)*.17;limb(b,'negro',(2.7,y,.75),(3.3-abs(y)*.6,y*1.2,.15),.03,.03,4)
    wheels(b,(-1.1,1.7),.75,.42);[ball(b,'dial',2.72,s*.45,1.0,.12,8) for s in(-1,1)]
    for k in(1,2):
        with b.at(-5.6*k-.3+1.6,0,0): b.box('negro',0,0,.5,4.7,1.5,.15);[b.box('cebra',0,s*.8,.65,4.6,.06,.6) for s in(-1,1)];[b.box('cebra',u,s*.78,1.2,.08,.08,1.3) for u in(-2.2,-.75,.75,2.2) for s in(-1,1)];b.box('blanco',0,0,2.5,5.0,1.95,.12);wheels(b,(-1.6,1.6),.72,.38);[b.box('wood',u,0,.95,.5,1.4,.08) for u in(-1.6,-.5,.6,1.7)]
