# Municipal cemetery in Blender: north front, boundary wall, burial niches, round plaza with its fountain, chapel, and the Day of the Dead decoration.
# Run through blender_landmarks.py, after campus_model.py. Axes follow the 1884 grid: x along the avenues to the east, y to the north.
# The front, fountain and chapel follow photographs. The south gate, offering, catrina, arches and paper garlands are an interpretation.
MATS.update({'cempa':((.86,.30,.012),.95,0),'cempb':((.80,.46,.03),.95,0),'tercio':((.32,.012,.05),.95,0),'papela':((.70,.03,.22),.8,0),'papelb':((.30,.06,.50),.8,0),'papelc':((.90,.42,.02),.8,0),'papeld':((.03,.42,.42),.8,0),'papele':((.75,.72,.68),.8,0),
'nicho':((.74,.72,.68),.9,0),'morado':((.16,.025,.24),.8,0),'rosam':((.62,.03,.22),.8,0),'hueso':((.86,.83,.75),.7,0),'llama':((1.,.55,.15),.5,0),'agua':((.05,.36,.42),.12,0),'azulm':((.02,.13,.50),.5,.2),'pan':((.45,.22,.07),.9,0)})
def guirnalda(b,P,r,m='cempa',n=7,seed=1):
    """rope of marigolds through the points"""
    R=random.Random(seed);tube(b,m,[(*p,r*R.uniform(.82,1.2)) for p in P],n)
def semi(x,z,a,h,y,n=18,z0=0): return [(x+a,y,z0),(x+a,y,(z0+z)/2)]+[(x+a*math.cos(pi*i/n),y,z+h*math.sin(pi*i/n)) for i in range(n+1)]+[(x-a,y,(z0+z)/2),(x-a,y,z0)]
def calavera(b,x,y,z,k,a=0):
    with b.at(x,y,z,a):   # looks along local +y
        ball(b,'hueso',0,0,.1*k,.5*k,12);b.box('hueso',0,.1*k,-.5*k,.5*k,.6*k,.35*k)
        for s in(-1,1): disc(b,'negro',s*.18*k,.06*k,.13*k,.15*k,.47*k,10);disc(b,'cempa',s*.18*k,.06*k,.05*k,.05*k,.49*k,6)
        b.poly('negro',[(.06*k,.505*k,-.17*k),(-.06*k,.505*k,-.17*k),(0,.505*k,-.05*k)]);[b.box('negro',(i-2)*.09*k,.4*k,-.4*k,.025*k,.02*k,.17*k) for i in range(5)];b.box('negro',0,.4*k,-.325*k,.4*k,.02*k,.02*k)
def portada(b,x,y,z):
    with b.at(x,y,z):
        for s in(-1,1):   # rubble walls with the side doors
            with b.at(s*5.5,0,0): b.arch('mamp',5.6,5.0,1.7,2.05,.62,None,12);ring(b,'trim',0,2.05,.85,.85,.3,0,.14,12,True);[b.box('trim',e*1.0,.07,0,.3,.16,2.05) for e in(-1,1)];b.box('trim',0,.1,2.86,.34,.22,.42);b.poly('iron',[(.85,-.5,0),(-.85,-.5,0),(-.85,-.5,2.9),(.85,-.5,2.9)])
            b.box('mamp',s*11.65,-.31,-.6,6.7,.62,5.6);b.box('trim',s*8.8,.05,-.6,12.4,.5,.75);band(b,s*8.8,4.72,12.4,.55)
            guirnalda(b,semi(s*5.5,2.05,1.02,1.0,.26),.2,'cempa',7,s+3);b.box('iron',s*3.0,.45,3.5,.08,.7,.06);b.box('dial',s*3.0,.8,3.05,.26,.26,.45)
        with b.at(0,.38,0): b.arch('cantera',5.4,6.3,3.0,3.75,1.3,None,18);ring(b,'trim',0,3.75,1.5,1.5,.42,0,.16,18,True);[b.box('trim',e*1.71,.08,0,.42,.2,3.75) for e in(-1,1)];b.box('trim',0,.12,5.1,.5,.34,.75);pils(b,(-2.35,2.35),0,6.1,.62,.36)
        with b.at(0,.42,0):
            e=band(b,0,6.2,5.6,.6);b.box('trim',0,-.35,6.55,5.7,.9,.5)
            with b.at(0,.13,6.66): texto(b,'gtrim','¡POSTRAOS! AQUÍ LA ETERNIDAD EMPIEZA',.2,.03)
            with b.at(0,.13,6.6-.18): texto(b,'gtrim','Y ES POLVO AQUÍ LA MUNDANAL GRANDEZA',.16,.03)
            P=[(-3.15,0),(0,1.75),(3.15,0)];gable(b,0,P,7.05,'cantera',.95)
            for p,q in zip(P,P[1:]): L=math.dist(p,q);b.poly('trim',[(p[0],.25,7.05+p[1]+.2),(q[0],.25,7.05+q[1]+.2),(q[0],-1.0,7.05+q[1]+.2),(p[0],-1.0,7.05+p[1]+.2)][::-1]);b.poly('trim',[(p[0],.25,7.05+p[1]-.12),(p[0],.25,7.05+p[1]+.2),(q[0],.25,7.05+q[1]+.2),(q[0],.25,7.05+q[1]-.12)])
            disc(b,'trim',0,7.62,.34,.34,.06,18);[b.lathe('trim',s*3.0,-.3,[(.3,7.1),(.18,7.35),(.32,7.7),(.1,8.05),(.01,8.1)],10) for s in(-1,1)]
            b.box('trim',0,-.35,8.7,.6,.6,.45);limb(b,'iron',(0,-.35,9.1),(0,-.35,10.4),.045,.03,6);limb(b,'iron',(-.42,-.35,9.95),(.42,-.35,9.95),.03,.03,6);[ring(b,'iron',s*.2,9.75,.14,.14,.03,-.37,-.33,10) for s in(-1,1)]
            guirnalda(b,semi(0,3.75,1.72,1.72,.3,22),.34,'cempa',9,2)
            b.box('papelb',0,.1,4.25,2.9,.12,.8)
            with b.at(0,.17,4.47): texto(b,'cempb','DÍA DE MUERTOS',.21,.04)
            calavera(b,0,.35,5.55,1.05);[ball(b,m,s*.62,.4,5.35+q,.24,8) for s in(-1,1) for m,q in(('rosam',0),('cempb',.4))]
        for s in(-1,1): b.box('wood',s*1.42,-1.6,0,.1,1.5,3.8);b.box('mamp',s*2.0,-3.9,-.4,.5,6.4,4.6);b.box('cal',s*8.6,-6.9,-.4,12.8,.3,4.4);[b.poly('vidrio',[(s*8.6+u-.6,-7.07,1.1),(s*8.6+u+.6,-7.07,1.1),(s*8.6+u+.6,-7.07,2.9),(s*8.6+u-.6,-7.07,2.9)]) for u in(-4,0,4)];b.box('cal',s*14.85,-3.7,-.4,.3,6.6,4.4)
        for s in(-1,1): V=[(s*2.0,-7.3,4.0),(s*15.2,-7.3,4.0),(s*15.2,-.7,4.75),(s*2.0,-.7,4.75)];b.poly('teja',V[::s])
        b.box('teja',0,-3.9,4.2,4.4,6.4,.16)
def puerta_sur(b,x,y,z):
    with b.at(x,y,z,pi):
        for s in(-1,1):
            b.box('cantera',s*3.0,0,-.5,1.0,1.0,4.6);b.box('trim',s*3.0,0,-.5,1.2,1.2,1.0);b.box('trim',s*3.0,0,4.1,1.3,1.3,.28);b.lathe('trim',s*3.0,0,[(.2,4.38),(.12,4.55),(.34,4.9),(.2,5.22),(.01,5.3)],10)
            for i in range(9): limb(b,'iron',(s*2.5,.2+i*.26,.1),(s*2.5,.2+i*.26,2.5),.022,.022,4)
            [b.box('iron',s*2.5,1.25,h,.05,2.3,.06) for h in(.15,1.2,2.4)]
        b.box('iron',0,0,4.0,5.0,.12,.1);b.box('marino',0,0,4.1,5.0,.16,.7)
        with b.at(0,.09,4.28): texto(b,'blanco','CEMENTERIO MUNICIPAL',.36,.03)
        guirnalda(b,semi(0,3.9,2.85,1.9,.35,20),.33,'cempa',8,5);guirnalda(b,semi(0,3.9,2.35,1.45,.4,20)[2:-2],.16,'tercio',6,6);calavera(b,0,.35,6.0,1.15)
        for s in(-1,1): [ball(b,('cempb','rosam')[i%2],s*(2.75-.25*i),.62,4.95+.22*i,.24,7) for i in range(3)]
def barda(b,r):
    for (x0,y0,z0),(x1,y1,z1) in zip(r,r[1:]):
        L=math.dist((x0,y0),(x1,y1)) or 1;n=(-(y1-y0)/L*.25,(x1-x0)/L*.25)
        for s in(1,-1):
            a,c=(x0+n[0]*s,y0+n[1]*s),(x1+n[0]*s,y1+n[1]*s);Q=[(*a,z0-.8),(*c,z1-.8),(*c,z1+2.75),(*a,z0+2.75)];b.poly('mamp',Q[::-s])
        f=lambda k,h:[(x0+n[0]*k,y0+n[1]*k,z0+h),(x1+n[0]*k,y1+n[1]*k,z1+h)]
        A,C=f(1.7,2.75),f(-1.7,2.75);D,E=f(1.7,2.95),f(-1.7,2.95);b.poly('trim',[E[0],E[1],D[1],D[0]]);b.poly('trim',[A[0],D[0],D[1],A[1]]);b.poly('trim',[C[0],C[1],E[1],E[0]])
def nichos(b,r):
    for p,q in zip(r,r[1:]):
        L=math.dist(p[:2],q[:2]);z=(p[2]+q[2])/2
        with b.at((p[0]+q[0])/2,(p[1]+q[1])/2,z,math.atan2(q[1]-p[1],q[0]-p[0])):
            b.box('losa',0,0,-.8,L,2.6,.9)
            for a in(0,pi):
                with b.at(0,0,0,a): b.poly('nicho',[(L/2,1.3,.1),(-L/2,1.3,.1),(-L/2,1.3,3.1),(L/2,1.3,3.1)])
            [b.poly('cal',[(s*L/2,-1.3,.1),(s*L/2,1.3,.1),(s*L/2,1.3,3.1),(s*L/2,-1.3,3.1)][::s]) for s in(-1,1)];b.box('losa',0,0,3.1,L+.1,3.0,.16)
def fuente(b,x,y,z):
    b.lathe('gtrim',x,y,[(3.35,z-.4),(3.35,z+.12),(3.12,z+.16),(3.12,z+.62),(3.28,z+.68),(3.28,z+.84),(2.72,z+.84),(2.72,z+.1)],32,0,False);b.lathe('agua',x,y,[(2.74,z+.55),(.02,z+.56)],32)
    b.box('gtrim',x,y,z,1.3,1.3,1.1);b.box('trim',x,y,z+1.1,1.5,1.5,.16);b.box('cantera',x,y,z+1.26,.95,.95,1.0);b.box('trim',x,y,z+2.26,1.15,1.15,.14)
    b.mesh('cantera',[(x+s*.38,y+t*.38,z+2.4) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))]+[(x+s*.22,y+t*.22,z+4.2) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]);b.box('trim',x,y,z+4.2,.6,.6,.14);b.box('trim',x,y,z+4.34,.16,.16,1.0);b.box('trim',x,y,z+4.86,.66,.16,.16)
    for a in range(4):
        t=a*pi/2;Q=[(x+r*math.cos(t),y+r*math.sin(t),z+h) for r,h in((.6,1.8),(1.0,1.95),(1.45,1.6),(1.8,.6))];[limb(b,'jet',p,q,.04,.06,4) for p,q in zip(Q,Q[1:])]
def capilla(b,x,y,z):   # open arcade with a domed oratory behind it, 1905-06
    with b.at(x,y,z):
        b.box('gtrim',0,.25,-.6,9.4,19.0,1.0);b.box('gtrim',0,10.2,-.6,6.0,1.2,.75);b.box('gtrim',0,11.0,-.6,6.6,.6,.45)
        for px,py,a,w,back in [(-2.9,9.6,0,2.9,None),(0,9.6,0,2.9,None),(2.9,9.6,0,2.9,None)]+[(s*4.35,8.1-3.05*i,-s*pi/2,3.05,None) for s in(-1,1) for i in range(3)]:
            with b.at(px,py,.4,a): b.arch('cantera',w,5.3,1.95,2.7,.6,back,12);ring(b,'trim',0,2.7,.97,.97,.24,0,.1,12,True);b.box('trim',0,.06,2.6,w,.2,.16);[b.box('trim',e*(w/2),.08,0,.5,.3,5.0) for e in(-1,1)]
        for a,px,py,L in((0,0,9.6,8.9),(-pi/2,4.35,5.05,9.4),(pi/2,-4.35,5.05,9.4)):
            with b.at(px,py,.4,a): band(b,0,5.05,L,.55)
        b.box('losa',0,5.0,5.75,8.9,9.3,.25)
        for sx,sy in((-4.2,9.4),(4.2,9.4),(-1.5,9.4),(1.5,9.4),(-4.2,5),(4.2,5)): b.lathe('trim',sx,sy,[(.24,6),(.13,6.3),(.3,6.65),(.16,7),(.01,7.1)],8)
        with b.at(0,-4.6,.4):   # oratory
            for a in(0,pi/2,pi,-pi/2):
                with b.at(0,0,0,a),b.at(0,4.35,0): b.arch('cantera',8.7,6.6,2.3 if a else 2.6,3.2,.6,'azulm' if a else None,14);ring(b,'trim',0,3.2,1.2,1.2,.3,0,.14,14,True);pils(b,(-3.95,-2.3,2.3,3.95),0,6.2,.55,.3);band(b,0,6.25,8.8,.7)
            b.box('losa',0,0,6.7,8.9,8.9,.3);b.lathe('cantera',0,0,[(3.75,7),(3.75,8.1),(3.95,8.15),(3.95,8.4),(3.6,8.4)],16,0,False)
            b.lathe('gris',0,0,[(3.65,8.4),(3.6,9.2),(3.3,10.2),(2.7,11.1),(1.85,11.8),(.95,12.2),(.7,12.25)],24)
            for i in range(12): t=i*pi/6;Q=[(r*math.cos(t),r*math.sin(t),h) for r,h in((3.7,8.45),(3.36,10.2),(2.75,11.13),(1.0,12.22))];[limb(b,'trim',p,q,.07,.07,4) for p,q in zip(Q,Q[1:])]
            b.lathe('cantera',0,0,[(.72,12.2),(.72,13.5),(.9,13.55),(.9,13.7),(.7,13.75),(.4,14.2),(.05,14.45)],8,0,False);b.box('iron',0,0,14.4,.06,.06,1.0);b.box('iron',0,0,14.95,.5,.06,.06)
            for i in range(4): t=i*pi/2+pi/4;b.box('shade',.7*math.cos(t),.7*math.sin(t),12.4,.3,.3,.9)
            for sx in(-1,1): [b.lathe('trim',sx*4.1,sy*4.1,[(.3,7),(.16,7.35),(.36,7.8),(.18,8.2),(.01,8.35)],8) for sy in(-1,1)]
            b.box('blanco',0,-2.6,0,2.4,1.0,1.0);b.box('gold',0,-2.9,1.0,.1,.1,1.0);b.box('gold',0,-2.9,1.6,.55,.1,.1);[b.box('llama',s*.8,-2.5,1.0,.08,.08,.35) for s in(-1,1)]
def vela(b,x,y,z,h=.32): b.lathe('hueso',x,y,[(.05,z),(.05,z+h)],6);b.lathe('llama',x,y,[(.02,z+h),(.045,z+h+.06),(.005,z+h+.17)],5)
def ofrenda(b,x,y,z):   # tiered offering, looking north to the fountain
    R=random.Random(3)
    with b.at(x,y,z):
        for i,(w,d,h,m) in enumerate(((5.0,3.0,.6,'morado'),(4.2,2.2,1.2,'rosam'),(3.4,1.5,1.8,'morado'),(2.4,.8,2.4,'rosam'))):
            yy=-1.5+d/2;b.box(m,0,yy,-.3,w,d,h+.3);b.box('papelc' if i%2 else 'papele',0,yy+d/2+.012,h-.16,w,.02,.16);y0=yy+d/2-.35
            for k in range(int(w/.42)):
                u=-w/2+.25+k*.42;q=(k*5+i*3)%8
                if q in(0,4): vela(b,u,y0,h,.22+R.random()*.2)
                elif q in(1,5): ball(b,('cempa','cempb')[k%2],u,y0,h+.14,.17,6);ball(b,'tercio',u+.1,y0-.18,h+.2,.12,6)
                elif q==2: b.lathe('pan',u,y0,[(.17,h),(.15,h+.09),(.05,h+.14),(.01,h+.17)],8)
                elif q==3: calavera(b,u,y0,h+.14,.26)
                elif q==6: b.box('gold',u,y0-.1,h,.34,.05,.44);b.box('cream',u,y0-.07,h+.05,.25,.02,.34);b.lathe('pardo',u,y0-.055,[(.06,h+.12),(.075,h+.22),(.01,h+.33)],6)
                else: b.lathe(('rojo','amar','verde')[k%3],u,y0,[(.06,h),(.08,h+.08),(.01,h+.15)],6)
        guirnalda(b,semi(0,2.7,2.5,1.75,-1.25,22),.3,'cempa',8,9);guirnalda(b,semi(0,2.7,2.05,1.35,-1.2,20)[2:-2],.14,'tercio',6,8);b.box('trim',0,-1.2,2.4,.16,.12,1.3);b.box('trim',0,-1.2,3.15,.75,.12,.16)
        for s in(-1,1): [b.lathe(('cempa','cempb','tercio')[i%3],s*(2.7+.32*(i%2)),-1+i*.55,[(.2,0),(.34,.45),(.25,.75),(.02,.85)],8) for i in range(5)]
def catrina(b,x,y,z):   # 5 m tall figure of La Catrina, looking south to the gate
    with b.at(x,y,z,pi):
        b.lathe('losa',0,0,[(1.75,-.4),(1.75,.25),(1.6,.3),(.02,.3)],20,0,False);S=[(1.45,.3),(1.38,.8),(1.12,1.6),(.75,2.4),(.36,3.05)]
        for i,(p,q) in enumerate(zip(S,S[1:])): b.lathe(('morado','rosam','morado','rosam')[i],0,0,[p,q],20);guirnalda(b,[((p[0]+.03)*math.cos(t*pi/12),(p[0]+.03)*math.sin(t*pi/12),p[1]+.07) for t in range(25)],.09,('cempa','cempb')[i%2],5,i)
        b.lathe('morado',0,0,[(.34,3.0),(.3,3.2),(.42,3.7),(.36,3.95),(.12,4.05)],14,0,True,1,.75);b.lathe('hueso',0,0,[(.09,4.0),(.08,4.25)],8)
        for s in(-1,1): tube(b,'morado',[(s*.38,0,3.82,.12),(s*.72,.12,3.35,.1),(s*.55,.45,3.05,.07)],7);tube(b,'hueso',[(s*.55,.45,3.05,.05),(s*.35,.62,3.12,.045),(s*.2,.66,3.15,.05)],6)
        [ball(b,('cempa','cempb','rosam')[i%3],(i-2)*.13,.68+.05*(i%2),3.18+.09*(i%2),.12,7) for i in range(5)];guirnalda(b,[(.36*math.cos(t*pi/8),.29*math.sin(t*pi/8),3.92) for t in range(17)],.08,'cempa',5,4)
        calavera(b,0,.04,4.6,.72)
        b.lathe('morado',0,0,[(.3,4.88),(1.28,4.97),(1.32,5.02),(.42,5.06),(.38,5.42),(.3,5.48),(.01,5.5)],24,0,True,1,.85)
        for i in range(9): t=i*pi/8;ball(b,('cempa','rosam','cempb')[i%3],.62*math.cos(t),.5*math.sin(t),5.15,.17,7)
        for i in range(4): s=-.2+i*.2;tube(b,('rosam','papele')[i%2],[(s,-.25,5.35,.05),(s*2.2,-.45,5.75,.11,.05),(s*3.6,-.85,5.95,.09,.05),(s*4.4,-1.2,5.85,.02)],6)
def arco(b,x,y,z,k):   # arch of marigolds over the avenue
    with b.at(x,y,z): guirnalda(b,semi(0,2.7,3.05,1.7,0,20,-.3),.23,('cempa','cempb')[k%2],7,k);[ball(b,('tercio','rosam')[k%2],3.05*math.cos(pi*i/6),.14,2.7+1.7*math.sin(pi*i/6),.27,7) for i in range(7)];[b.lathe('tercio',s*3.05,0,[(.42,-.2),(.45,.2),(.3,.42),(.02,.5)],8) for s in(-1,1)]
def papel(b,x,y,z,k):   # string of cut paper between two poles
    M=('papela','papelb','papelc','papeld','papele')
    with b.at(x,y,z):
        for s in(-1,1): limb(b,'iron',(s*3.3,0,-.4),(s*3.3,0,4.7),.04,.03,5)
        f=lambda u:4.6-.55*(1-(u/3.3)**2);U=[-3.3+6.6*i/9 for i in range(10)]
        for i,(u,w) in enumerate(zip(U,U[1:])): limb(b,'iron',(u,0,f(u)),(w,0,f(w)),.008,.008,3);c=(u+w)/2;d=.1*math.sin(i*2.1+k);b.poly(M[(i+k)%5],[(c+.31,0,f(c)),(c-.31,0,f(c)),(c-.31,d,f(c)-.5),(c+.31,d,f(c)-.5)])
def banca(b,x,y,z,t):
    with b.at(x,y,z,t-pi/2): b.box('azulm',0,0,.42,1.7,.45,.05);b.box('azulm',0,.24,.5,1.7,.04,.5);[b.box('azulm',s*.78,0,0,.06,.45,.65) for s in(-1,1)]
def puesto(b,x,y,z,k):   # flower stall
    c=('rosam','azulm','verde','morado','amar','rojo')[k%6];R=random.Random(k)
    with b.at(x,y,z,pi):
        [limb(b,'metal',(s*1.6,t*1.1,-.4),(s*1.6,t*1.1,2.3+.3*(t<0)),.03,.03,5) for s in(-1,1) for t in(-1,1)];V=[(1.8,-1.3,2.62),(-1.8,-1.3,2.62),(-1.8,1.35,2.28),(1.8,1.35,2.28)];b.poly(c,V[::-1]);b.poly(c,V);b.box('wood',0,-.1,.75,3.0,1.0,.08);b.box('hueso',0,.35,0,3.0,.06,.75)
        for i in range(8): u=-1.35+i*.385;[(b.lathe('metal',u,v,[(.1,h),(.15,h+.32)],7),b.lathe(('cempa','cempa','tercio','cempb')[R.randrange(4)],u,v,[(.12,h+.3),(.25,h+.5),(.2,h+.68),(.02,h+.75)],8)) for v,h in((-.1,.83),(.85,-.05))]
def panteon():
    b=B();D=PAL['panteon'];portada(b,*D['gate']);puerta_sur(b,*D['sur']);[barda(b,r) for r in D['wall']];[nichos(b,r) for r in D['nich']]
    for x0,y0,x1,y1,z0,z1 in D['red']:   # red-roofed offices by the south gate
        x,y,w,d=(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0;b.box('zocalo',x,y,z0-.6,w,d,z1-z0+1.);b.box('cal',x,y,z1+.4,w,d,3.0);h=z1+3.4;O=[(x0-.5,y0-.5,h-.1),(x1+.5,y0-.5,h-.1),(x1+.5,y1+.5,h-.1),(x0-.5,y1+.5,h-.1)];k=min(w,d)/2;I=[(x0+k,y,h+1.6),(x1-k,y,h+1.6)];b.poly('teja',[O[0],O[1],I[1],I[0]]);b.poly('teja',[O[2],O[3],I[0],I[1]]);b.poly('teja',[O[1],O[2],I[1]]);b.poly('teja',[O[3],O[0],I[0]]);b.poly('cal',O[::-1])
        for yy,a in((y1,0),(y0,pi)):
            with b.at(x,yy,z1+.4,a): [b.poly('vidrio',[(u+.6,.04,.9),(u-.6,.04,.9),(u-.6,.04,2.2),(u+.6,.04,2.2)]) for i in range(max(1,int(w/3.2))) for u in [(i-(max(1,int(w/3.2))-1)/2)*3.2]]
    fuente(b,*D['fuente']);capilla(b,*D['cap']);ofrenda(b,*D['ofr']);catrina(b,*D['cat'])
    for x,y,z in D['hed']: [b.box('hedge',x+s*2.6,y,z-.3,.6,5.8,1.3) for s in(-1,1)];[b.box('hedge',x,y+s*2.6,z-.3,4.6,.6,1.3) for s in(-1,1)];b.box('pasto',x,y,z-.3,4.7,4.7,.4);ball(b,'cempa',x,y,z+.4,.8,10)
    x,y,z=D['jar'];[b.box('hedge',x+11*math.cos(t),y+11*math.sin(t),z-.4,1.6,1.6,1.3) for t in [i*pi/12 for i in range(24)] if abs(math.sin(t))>.2]
    for i,p in enumerate(D['arcos']): arco(b,*p,i)
    for i,p in enumerate(D['papel']): papel(b,*p,i)
    [farol(b,*p) for p in D['lamps']];[banca(b,*p) for p in D['bench']];[puesto(b,*p,i) for i,p in enumerate(D['puesto'])];return b
