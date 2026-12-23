# UMSNH main campus in Blender, in two models: the academic campus and the sports grounds with Rectoría and the CIAC.
# Run through blender_landmarks.py, after zoo_model.py, whose helpers it uses.
# White walls, tall arches, red flat roofs and covered walks follow photographs; which building has arches and where its doors are is a rule.
MATS.update({'encal':((.80,.79,.75),.9,0),'teja':((.33,.085,.06),.9,0),'losa':((.66,.65,.62),.9,0),'vidrio':((.045,.065,.085),.18,.1),'marino':((.022,.055,.17),.55,.1),'zocalo':((.36,.34,.32),.95,0),'reja':((.022,.05,.15),.6,.2),'malla':((.05,.16,.08),.7,.1),'techo':((.80,.81,.82),.5,0),'lamina':((.50,.27,.22),.7,.1),'pasto':((.13,.20,.055),1,0)})
def rampa(P,Q,n): return [tuple(a+(b-a)*i/n for a,b in zip(P,Q)) for i in range(n+1)]
def edges(R): return list(zip(R,R[1:]+R[:1]))
def coche(b,x,y,z,a,i):
    c=('encal','rojo','elef','metal','cielo','losa','negro')[(i*7+i//5)%7]
    with b.at(x,y,z,a): b.box(c,0,0,.4,4.1,1.7,.55);b.box('negro',-.2,0,.95,2.2,1.5,.48);b.box('negro',0,0,.05,3.1,1.74,.45)
def farol(b,x,y,z): b.lathe('marino',x,y,[(.12,z-.3),(.08,z+.5),(.05,z+4.2)],5);b.box('dial',x,y,z+4.2,.5,.5,.16)
def barda(b,F):   # navy fence: a see-through panel (cut in the browser) between posts
    for r in F:
        for p,q in zip(r,r[1:]): b.poly('reja',[(p[0],p[1],p[2]-.2),(q[0],q[1],q[2]-.2),(q[0],q[1],q[2]+2.1),(p[0],p[1],p[2]+2.1)])
        for p in r: b.box('marino',p[0],p[1],p[2]-.5,.12,.12,2.75)
def texton(b,m,t,size,x,y,z,a,ext=.05):
    with b.at(x,y,z,a): texto(b,m,t,size,ext)
def edificio(b,e,k):
    """white block with a flat roof, parapet and either arched bays or windows"""
    z0,z1,h,st=e['z0'],e['z1'],e['h'],e['s'];zf=z1+.12;zt=zf+h;roof={'teja':'teja','blanco':'losa'}[e['roof']];big=sum(math.dist(p,q) for p,q in edges(e['r'][0]))
    if st=='nave': return nave_(b,e,zf,zt)
    for T in e['tri']: b.poly(roof,[(x,y,zt-.35) for x,y in T])
    door=max(range(len(e['r'][0])),key=lambda i:math.dist(*edges(e['r'][0])[i]));fl=max(1,round(h/3.7));fh=h/fl
    for ri,R in enumerate(e['r']):
        for i,(p,q) in enumerate(edges(R)):
            L=math.dist(p,q)
            if L<.05: continue
            with b.at((p[0]+q[0])/2,(p[1]+q[1])/2,0,math.atan2(q[1]-p[1],q[0]-p[0])+pi):   # +y looks out of the wall
                w=L/2;b.poly('zocalo',[(w,0,z0-.8),(-w,0,z0-.8),(-w,0,zf),(w,0,zf)])
                b.poly(roof if ri==0 and st=='arc' and e['roof']=='teja' else 'encal',[(w,0,zt),(-w,0,zt),(-w,-.3,zt),(w,-.3,zt)]);b.poly('encal',[(-w,-.3,zt-.35),(w,-.3,zt-.35),(w,-.3,zt),(-w,-.3,zt)])
                n=int((L-1.4)/4.3) if st=='arc' and L>9 and ri==0 else 0
                if n:
                    bw=4.3;s=(L-n*bw)/2
                    for g in(-1,1): x=g*(w-s/2);b.poly('encal',[(x+s/2,0,zf),(x-s/2,0,zf),(x-s/2,0,zt),(x+s/2,0,zt)])
                    for j in range(n):
                        x=-w+s+bw*(j+.5)
                        with b.at(x,0,zf): b.arch('encal',bw,h,3.3,h-3.1,.75,'vidrio',6);b.box('encal',0,-.5,fh-.25,3.3,.24,.75);b.box('encal',0,-.62,0,.1,.12,h-1.6)
                else:
                    b.poly('encal',[(w,0,zf),(-w,0,zf),(-w,0,zt),(w,0,zt)]);m=int((L-1)/3.1)
                    if L>4:
                        for f in range(fl):
                            for j in range(m):
                                x=(j-(m-1)/2)*3.1;isd=i==door and ri==0 and f==0 and j==m//2
                                zz,hh=(zf,2.5) if isd else (zf+f*fh+1.05,min(1.5,fh-1.7));u=.95 if isd else 1.25
                                if hh>.4: b.poly('vidrio',[(x+u,.04,zz),(x-u,.04,zz),(x-u,.04,zz+hh),(x+u,.04,zz+hh)])
                        if i==door and ri==0 and big>60: b.box('losa',(m//2-(m-1)/2)*3.1,.9,zf+2.7,3.6,1.8,.16)
                        if fl>1 and ri==0 and L>8: b.box('losa',0,.1,zf+fh-.12,L,.24,.18)
                if e['n'] and ri==0 and i==door:
                    with b.at(w-1.1 if n==0 else w-.9,.03,zt-1.7): texto(b,'marino',e['n'],1.0,.03)
    R=random.Random(k);c=[p for T in e['tri'] for p in [(sum(v[0] for v in T)/3,sum(v[1] for v in T)/3)]]
    if big>70:
        for x,y in R.sample(c,min(2,len(c))): b.box('losa',x,y,zt-.4,1.8,1.4,.9);b.lathe('negro',x+1.6,y,[(.55,zt-.35),(.55,zt+.8),(.2,zt+1.05),(.01,zt+1.05)],8)
def nave_(b,e,zf,zt):   # workshop hall: sawtooth roof over white walls
    R=e['r'][0];x0,x1=min(p[0] for p in R),max(p[0] for p in R);y0,y1=min(p[1] for p in R),max(p[1] for p in R);cx,cy=(x0+x1)/2,(y0+y1)/2;w,d=x1-x0,y1-y0;h=e['h'];m='lamina' if e['roof']=='teja' else 'techo'
    b.box('zocalo',cx,cy,e['z0']-.8,w,d,zf-e['z0']+.8);b.box('encal',cx,cy,zf,w,d,h-2);n=max(3,round(d/8));s=d/n
    for i in range(n):
        a=y0+i*s;c=a+s;z=zf+h-2;b.poly(m,[(x0,a,z),(x1,a,z),(x1,c-.05,z+2.2),(x0,c-.05,z+2.2)]);b.poly('encal',[(x1,c,z),(x0,c,z),(x0,c,z+2.2),(x1,c,z+2.2)]);b.poly('vidrio',[(x1-.5,c+.04,z+1.1),(x0+.5,c+.04,z+1.1),(x0+.5,c+.04,z+1.9),(x1-.5,c+.04,z+1.9)]);b.poly('encal',[(x1,a,z),(x1,c,z),(x1,c,z+2.2)]);b.poly('encal',[(x0,c,z),(x0,a,z),(x0,c,z+2.2)])
    for dx,dy,a in FACES:
        L=w if dy else d
        with b.at(cx+dx*w/2,cy+dy*d/2,zf,a): [b.poly('vidrio',[(u+1.7,.04,h-4.6),(u-1.7,.04,h-4.6),(u-1.7,.04,h-2.9),(u+1.7,.04,h-2.9)]) for j in range(int(L/4.6)) for u in [(j-(int(L/4.6)-1)/2)*4.6]];b.box('marino',0,.05,0,3.4,.1,3.6)
def andador(b,w):   # covered walk: thin slab on pairs of slender posts
    red=w[-1];P=w[:-1];p,q=P[0],P[-1];L=math.dist(p[:2],q[:2]);a=math.atan2(q[1]-p[1],q[0]-p[0]);n=len(P)-1;hw=1.9 if red else 1.45
    with b.at(p[0],p[1],0,a):
        for i,(c,d) in enumerate(zip(P,P[1:])):
            z=max(c[2],d[2])+2.75;b.box('teja' if red else 'losa',L*(i+.5)/n,0,z,L/n+.02,hw*2,.16);b.box('encal',L*(i+.5)/n,0,z-.14,L/n,hw*2-.3,.14)
        for i,c in enumerate(P):
            for s in(-1,1): b.box('marino' if red else 'losa',L*i/n+(.1 if i==0 else -.1 if i==n else 0),s*(hw-.3),c[2]-.4,.13,.13,3.5)
def figura(b,x,y,z,h,a=0,m='bronze'):   # standing man in a long coat
    k=h/2.6
    with b.at(x,y,z,a):
        for s in(-1,1): tube(b,m,[(0,s*.17*k,0,.13*k,.1*k),(.02,s*.16*k,.6*k,.12*k),(0,s*.13*k,1.2*k,.16*k)],7);tube(b,m,[(0,s*.36*k,2.05*k,.11*k),(-.02,s*.45*k,1.65*k,.09*k),(.12*k,s*.42*k,1.25*k,.07*k)],6)
        b.lathe(m,0,0,[(.36*k,.75*k),(.29*k,1.2*k),(.33*k,1.9*k),(.3*k,2.08*k),(.1*k,2.16*k)],12,0,True,.72,1.);ball(b,m,.02,0,2.36*k,.19*k,10)
def bandera(b,x,y,z,h,c,t):
    limb(b,'metal',(x,y,z),(x,y,z+h),.05,.035,6);P=[(x+.05+i*.32,y+.14*math.sin(i*1.3+t),z+h-.15-.02*i) for i in range(6)]
    for i,(p,q) in enumerate(zip(P,P[1:])):
        m=c if isinstance(c,str) else c[min(2,i*3//5)]
        for r in(1,-1): b.poly(m,[(p[0],p[1],p[2]-1.05),(q[0],q[1],q[2]-1.05),q,p][::r])
def escudo(b,x,z,r):   # simplified university crest: ring and quartered shield
    disc(b,'gold',x,z,r,r,.04,28);disc(b,'marino',x,z,r*.93,r*.93,.06,28);disc(b,'gold',x,z,r*.7,r*.7,.08,24);disc(b,'encal',x,z,r*.65,r*.65,.1,24);w,h=r*.4,r*.45
    for s in(-1,1): b.poly('rojo' if s>0 else 'cielo',[(x+max(s*w,0),.12,z),(x+min(s*w,0),.12,z),(x+min(s*w,0),.12,z+h),(x+max(s*w,0),.12,z+h)]);P=[(x,.12,z),(x+s*w,.12,z),(x+s*w*.92,.12,z-h*.45),(x+s*w*.6,.12,z-h*.8),(x,.12,z-h*1.05)];b.poly('cielo' if s>0 else 'rojo',P[::-s])
    b.box('gold',x,.13,z-h*1.05,r*.05,.03,h*2.05);b.box('gold',x,.13,z-r*.025,w*2,.03,r*.05);b.box('gold',x,.13,z+h,w*1.7,.04,r*.1)
def acceso(b,x,y,z,a):   # main entrance: navy canopy on posts, flags on top and a navy pylon beside it; +y faces the avenue
    with b.at(x,y,z,a):
        for u in(-9,-3.2,3.2,9):
            for v in(-6,0,6): b.box('marino',u,v,-.6,.42,.42,5.2)
        V=[(-11.5,-8,4.5),(11.5,-8,4.5),(11.5,9.5,5.7),(-11.5,9.5,5.7)];b.poly('encal',V[::-1]);b.poly('marino',[(p[0],p[1],p[2]+.7) for p in V])
        for p,q in edges(V): b.poly('marino',[p,q,(q[0],q[1],q[2]+.7),(p[0],p[1],p[2]+.7)])
        for i in range(9): u=-10.4+i*2.6;limb(b,'marino',(u,-7.6,4.4),(u,9.2,5.55),.09,.09,4)
        with b.at(0,9.56,5.78): texto(b,'gold','UMSNH  CIUDAD UNIVERSITARIA',.62,.05)
        for i,c in enumerate(('marino',('verde','blanco','rojo'),'amar','marino','blanco')): bandera(b,-9+i*4.5,7.5,6.1,3.6,c,i)
        b.box('encal',-6.6,0,-.1,1.5,3.6,2.9);b.box('encal',6.6,0,-.1,1.5,3.6,2.9);b.box('vidrio',-6.6,0,1.1,1.56,2.8,1.0);b.box('vidrio',6.6,0,1.1,1.56,2.8,1.0)
        for i in range(6): u=-4+i*1.6;b.box('metal',u,0,0,.28,1.3,1.02);[b.box('gold',u,s*.6,.75,.3,.06,.1) for s in(-1,1)]
        with b.at(16.5,7.5,-.6,0):   # pylon
            b.box('marino',0,0,0,4.0,1.3,11.4);b.box('marino',0,0,11.4,4.0,1.3,.5);[b.box('reja',0,0,.9+i*.95,4.08,1.38,.1) for i in range(11)]
            for s,r in((1,0),(-1,pi)):
                with b.at(0,s*.66,0,r): escudo(b,0,8.6,1.25)
                with b.at(0,s*.7,5.9,r): texto(b,'gold','UMSNH',1.0,.05)
        for i in range(12): b.lathe('losa',-13+i*2.4,12.6,[(.34,-.5),(.34,.42),(.26,.5),(.01,.5)],8)
        for s in(-1,1): b.box('losa',s*8,11.4,.38,2.6,.6,.12);[b.box('losa',s*8+u,11.4,-.3,.25,.5,.7) for u in(-1,1)]
def campus():
    b=B();D=PAL['campus']
    for k,e in enumerate(D['b']): edificio(b,e,k)
    for w in D['walk']: andador(b,w)
    barda(b,D['fence']);[coche(b,*c,i) for i,c in enumerate(D['cars'])];[farol(b,*p) for i,p in enumerate(D['lamps']) if i%2==0]
    acceso(b,*D['gate'])
    x,y,z=D['hid'];b.box('losa',x,y,z-.8,4.2,4.2,1.1);b.box('cantera',x,y,z+.3,1.9,1.9,2.5);b.box('trim',x,y,z+2.8,2.2,2.2,.22);figura(b,x,y,z+3.0,3.0,pi/2);b.box('bronze',x,y+.98,z+1.1,1.1,.06,.9)
    x,y,z,r=D['circ']   # round plaza: curved pergola and benches
    for i in range(14):
        a,c=[-.75+.115*(i+j) for j in(0,1)];p=lambda t,R,h:(x+R*math.cos(t),y+R*math.sin(t),z+h)
        for h,s in((3.0,1),(2.82,-1)): b.poly('encal',[p(a,r+1.2,h),p(a,r+4,h),p(c,r+4,h),p(c,r+1.2,h)][::s])
        for R,s in((r+1.2,1),(r+4,-1)): b.poly('encal',[p(a,R,2.82),p(a,R,3.0),p(c,R,3.0),p(c,R,2.82)][::s])
        if i%2==0: [limb(b,'encal',p(a+.05,R,-.4),p(a+.05,R,2.85),.12,.12,6) for R in(r+1.5,r+3.7)]
    for i in range(16):
        t=i*pi/8+.2
        if not -.9<(t if t<pi else t-2*pi)<1.0:
            with b.at(x+(r-1.2)*math.cos(t),y+(r-1.2)*math.sin(t),z,t+pi/2): b.box('losa',0,0,.02,2.4,.5,.45)
    x,y,z=D['tank'];[limb(b,'losa',(x+3*math.cos(t*pi/3),y+3*math.sin(t*pi/3),z-.5),(x+2.7*math.cos(t*pi/3),y+2.7*math.sin(t*pi/3),z+14),.3,.24,7) for t in range(6)];b.lathe('losa',x,y,[(.1,z+13),(3.4,z+14.2),(3.9,z+15.5),(3.9,z+18.6),(2.4,z+19.6),(.05,z+20)],20);b.lathe('marino',x,y,[(3.93,z+16.4),(3.93,z+17.4)],20);[b.lathe('losa',x,y,[(2.95,z+h),(3.1,z+h),(3.1,z+h+.3),(2.95,z+h+.3)],12) for h in(5,9.6)]
    x,y,z=D['letters']
    with b.at(x,y,z-.1,0): b.box('losa',0,0,-.4,10.5,1.8,.5);b.M=b.M@Matrix.Translation((0,.35,.1));texto(b,'blanco','UMSNH',3.0,.55)
    R=D['aud'];z=D['audz'];cx,cy=sum(p[0] for p in R)/len(R),sum(p[1] for p in R)/len(R);n=len(R);q=lambda p,k,h:(cx+(p[0]-cx)*k,cy+(p[1]-cy)*k,z+h)   # round auditorium of Architecture
    for p,s in edges(R): b.poly('encal',[q(p,1,-1.5),q(s,1,-1.5),q(s,1,6.2),q(p,1,6.2)]);b.poly('encal',[q(p,1,6.2),q(s,1,6.2),q(s,.93,6.2),q(p,.93,6.2)]);b.poly('techo',[q(p,.93,5.9),q(s,.93,5.9),q(s,.05,8.2),q(p,.05,8.2)]);b.poly('vidrio',[q(p,1.004,.6),q(s,1.004,.6),q(s,1.004,2.5),q(p,1.004,2.5)])
    return b
def tribuna(b,L,flip):   # covered stand 138 m long; +y looks at the track
    n=9;w=L/n;R=11;PAT=[('blanco','rojo'),('rojo','blanco'),('blanco','cielo'),('cielo','blanco')]
    b.box('losa',0,-1.5,-.8,L,19,2.0);b.box('losa',0,8.05,-.8,L,.3,3.1)
    for i in range(n):
        x=-L/2+w*(i+.5);ltr='UMSNH'[::-1][i-2] if 2<=i<=6 else '';c=PAT[i%4][1 if ltr else 0]
        for r in range(R):
            y=7.4-r*1.25;z=1.3+r*.62;b.poly('losa',[(x+w/2,y,z-.62),(x-w/2,y,z-.62),(x-w/2,y,z),(x+w/2,y,z)]);b.poly('losa',[(x+w/2,y,z),(x-w/2,y,z),(x-w/2,y-1.25,z),(x+w/2,y-1.25,z)])
            b.box('gris' if False else (c if not(r%6==5) else 'losa'),x,y-.75,z,w-1.5,.5,.42)
        if ltr:
            o=b.M.copy();b.M=b.M@Matrix.Translation((x,3.9,3.75))@Matrix.Rotation(math.atan2(1.25,.62),4,'X');texto(b,'encal' if c!='blanco' else 'marino',ltr,8.4,.05);b.M=o
    yb=7.4-R*1.25;zb=1.3+(R-1)*.62;b.poly('encal',[(-L/2,yb,-.8),(L/2,yb,-.8),(L/2,yb,zb+1.4),(-L/2,yb,zb+1.4)]);b.poly('encal',[(L/2,yb+.2,zb),(-L/2,yb+.2,zb),(-L/2,yb+.2,zb+1.4),(L/2,yb+.2,zb+1.4)]);b.poly('encal',[(-L/2,yb,zb+1.4),(L/2,yb,zb+1.4),(L/2,yb+.2,zb+1.4),(-L/2,yb+.2,zb+1.4)])
    for s in(-1,1): P=[(s*L/2,8.2,-.8),(s*L/2,yb,-.8),(s*L/2,yb,zb+1.2),(s*L/2,8.2,2.0)];b.poly('losa',P[::1 if s<0 else -1])
    for i in range(18):   # white trusses that carry the canopy
        x=-L/2+L*(i+.5)/18;limb(b,'encal',(x,yb-.4,-.6),(x,yb-1.2,13.4),.2,.16,6);limb(b,'encal',(x,yb-1.2,13.4),(x,yb+3.2,zb+4.9),.09,.09,4);limb(b,'encal',(x,yb-1.2,13.4),(x,6.4,13.0),.1,.08,4);limb(b,'encal',(x,yb-.7,zb+3.2),(x,6.6,12.6),.13,.1,5);limb(b,'encal',(x,yb+3.2,zb+4.9),(x,yb-.6,6),.08,.08,4);[limb(b,'encal',(x,u,zb+3.3+(u-yb)*.30),(x,u+1.7,13.3),.05,.05,4) for u in(yb+2,yb+5.5,yb+9)]
    V=[(-L/2,yb-1.0,zb+2.95),(L/2,yb-1.0,zb+2.95),(L/2,7.6,12.75),(-L/2,7.6,12.75)];b.poly('techo',[(p[0],p[1],p[2]+.14) for p in V]);b.poly('techo',V[::-1]);b.poly('encal',[(L/2,7.6,12.6),(-L/2,7.6,12.6),(-L/2,7.6,13.0),(L/2,7.6,13.0)])
def deportivo():
    b=B();D=PAL['deportivo']
    for k,e in enumerate(D['b']): edificio(b,e,k+200)
    barda(b,D['fence']);[coche(b,*c,i) for i,c in enumerate(D['cars'])];[farol(b,*p) for i,p in enumerate(D['lamps']) if i%2==0]
    x,y,z,a=D['stad']
    with b.at(x,y,z,a):
        for s in(-1,1):
            with b.at(s*64.5,1.5,0,s*pi/2): tribuna(b,138,s)
        for u,v in((-60,-86),(60,-86),(-60,88),(60,88)):   # floodlights
            limb(b,'metal',(u,v,-.5),(u,v,30),.45,.22,8)
            with b.at(u,v,30,math.atan2(-v,-u)-pi/2): b.box('metal',0,.1,-2.2,5.4,.25,4.4);[b.box('dial',(i-2)*1.02,.3,-1.8+j*1.05,.7,.18,.7) for i in range(5) for j in range(4)]
    for x,y,z,a in D['goals']:
        with b.at(x,y,z,a+pi/2): [b.box('blanco',s*3.66,0,-.3,.12,.12,2.74) for s in(-1,1)];b.box('blanco',0,0,2.4,7.44,.12,.12)
    # pond with a stone rim and two jets
    P=D['pond'];z=D['pz'];cx,cy=sum(p[0] for p in P)/len(P),sum(p[1] for p in P)/len(P);b.poly('lago',[(p[0],p[1],z+.18) for p in P]);n=len(P);N=[]
    for i in range(n): a,c=P[i-1],P[(i+1)%n];l=math.dist(a,c) or 1;N.append(((c[1]-a[1])/l,-(c[0]-a[0])/l))
    f=lambda i,o,h:(P[i%n][0]+N[i%n][0]*o,P[i%n][1]+N[i%n][1]*o,z+h)
    for i in range(n): b.poly('mamp',[f(i,-.05,.55),f(i,1.0,.55),f(i+1,1.0,.55),f(i+1,-.05,.55)]);b.poly('mamp',[f(i,1.0,-.9),f(i+1,1.0,-.9),f(i+1,1.0,.55),f(i,1.0,.55)]);b.poly('mamp',[f(i+1,-.05,-.3),f(i,-.05,-.3),f(i,-.05,.55),f(i+1,-.05,.55)])
    for x,y in D['lobes']:
        b.lathe('jet',x,y,[(.12,z+.1),(.2,z+4),(.45,z+6.8),(.2,z+7.6),(.02,z+8)],7)
        for i in range(12): t=i*pi/6;Q=[(x+r*math.cos(t),y+r*math.sin(t),z+.2+7*u*(1-u)*4/1.6) for r,u in((.3,.08),(1.2,.3),(2.2,.55),(3.1,.8),(3.8,.99))];[limb(b,'jet',p,q,.05,.07,4) for p,q in zip(Q,Q[1:])]
    for x,y,z,a in D['domes']:   # arched roofs over four courts
        with b.at(x,y,z,a):
            W,L=19,31;pr=[(W/2*math.cos(pi*i/10),7+4.2*math.sin(pi*i/10)) for i in range(11)]
            for (u,h),(v,k) in zip(pr,pr[1:]): b.poly('techo',[(u,-L/2,h+.12),(u,L/2,h+.12),(v,L/2,k+.12),(v,-L/2,k+.12)],True);b.poly('techo',[(v,-L/2,k),(v,L/2,k),(u,L/2,h),(u,-L/2,h)],True)
            for v in(-L/2+.3,-L/6,L/6,L/2-.3):
                for s in(-1,1): limb(b,'encal',(s*W/2,v,-.5),(s*W/2,v,7.1),.17,.15,6)
                [limb(b,'encal',(p[0],v,p[1]-.15),(q[0],v,q[1]-.15),.08,.08,4) for p,q in zip(pr,pr[1:])];limb(b,'encal',(-W/2,v,7),(W/2,v,7),.07,.07,4)
            for s in(-1,1): limb(b,'metal',(0,s*14.6,-.3),(0,s*14.6,3.2),.09,.09,6);b.box('blanco',0,s*13.9,2.8,1.8,.06,1.1);limb(b,'metal',(0,s*14.6,3.2),(0,s*13.9,3.3),.06,.06,4)
    x,y,z,a,w,h=D['cage']   # fast-football cage
    with b.at(x,y,z,a):
        for s in(-1,1): b.poly('malla',[(-w/2,s*h/2,-.3),(w/2,s*h/2,-.3),(w/2,s*h/2,4),(-w/2,s*h/2,4)]);b.poly('malla',[(s*w/2,-h/2,-.3),(s*w/2,h/2,-.3),(s*w/2,h/2,4),(s*w/2,-h/2,4)])
        for i in range(12): [b.box('malla',-w/2+w*i/11,s*h/2,-.5,.12,.12,4.6) for s in(-1,1)]
        for i in range(1,7): [b.box('malla',s*w/2,-h/2+h*i/7,-.5,.12,.12,4.6) for s in(-1,1)]
        for s in(-1,1): [b.box('blanco',s*(w/2-1),v,0,.12,.12,2.2) for v in(-2,2)];b.box('blanco',s*(w/2-1),0,2.2,.12,4.1,.12)
    ciac(b,*D['ciac']);rectoria(b,*D['rec']);gimnasio(b,D['gym'],D['gymz']);alberca(b,*D['pool']);return b
def ciac(b,x,y,z,R):   # Centro de Información, Arte y Cultura: round, terraced, with a white drum and a straight wing on the plaza
    with b.at(x,y,z,0):
        p=lambda t,r,h:(r*math.cos(t),r*math.sin(t),h);A0,A1=math.radians(82),math.radians(318);n=30;T=[A0+(A1-A0)*i/n for i in range(n+1)]
        for a,c in zip(T,T[1:]):
            b.poly('encal',[p(a,R,-1.5),p(c,R,-1.5),p(c,R,6.6),p(a,R,6.6)]);b.poly('encal',[p(a,R-.4,6.6),p(a,R,6.6),p(c,R,6.6),p(c,R-.4,6.6)]);b.poly('teja',[p(a,24,6.1),p(a,R-.4,6.1),p(c,R-.4,6.1),p(c,24,6.1)]);b.poly('encal',[p(c,R-.4,6.1),p(a,R-.4,6.1),p(a,R-.4,6.6),p(c,R-.4,6.6)])
            b.poly('encal',[p(a,24,6.1),p(c,24,6.1),p(c,24,8.9),p(a,24,8.9)]);b.poly('teja',[p(a,.1,8.7),p(a,23.7,8.7),p(c,23.7,8.7),p(c,.1,8.7)]);b.poly('encal',[p(a,23.7,8.9),p(a,24,8.9),p(c,24,8.9),p(c,23.7,8.9)]);b.poly('vidrio',[p(a+.012,24.05,6.7),p(c-.012,24.05,6.7),p(c-.012,24.05,8.2),p(a+.012,24.05,8.2)])
            m=(a+c)/2
            if math.radians(150)<m<math.radians(262):   # grass slope that carries the letters
                b.poly('pasto',[p(a,R+13,-.6),p(c,R+13,-.6),p(c,R+.2,5.6),p(a,R+.2,5.6)]);b.poly('pasto',[p(a,R+.2,5.6),p(c,R+.2,5.6),p(c,R-.1,5.6),p(a,R-.1,5.6)])
            else: b.poly('vidrio',[p(a+.02,R+.05,1.0),p(c-.02,R+.05,1.0),p(c-.02,R+.05,4.6),p(a+.02,R+.05,4.6)])
        for a,s in((math.radians(150),1),(math.radians(262),-1)): b.poly('pasto',[p(a,R,-.6),p(a,R+13,-.6),p(a,R+.2,5.6)][::s])
        for i,l in enumerate('UMSNH'):
            t=math.radians(172+i*17);o=b.M.copy()
            with b.at(*p(t,R+7.6,1.95),t-pi/2): b.M=b.M@Matrix.Rotation(math.atan2(12.8,6.2),4,'X')@Matrix.Translation((0,.15,0));texto(b,'encal',l,5.2,.3)
            b.M=o
        for a,s in((A0,1),(A1,-1)): b.poly('encal',[p(a,.1,-1.5),p(a,R,-1.5),p(a,R,6.6),p(a,24,6.6),p(a,24,8.9),p(a,.1,8.9)][::s])
        b.lathe('encal',-6,-2,[(9.2,8.6),(7.4,16.5),(7.0,16.5),(7.0,16.0),(.05,16.0)],32)
        with b.at(13,-2,0,math.radians(20)-pi/2):   # wing: glass front to the plaza under a thin white roof
            b.box('encal',0,-6,-1.5,62,15,10.2);b.box('techo',0,-3.2,8.9,66,24,.7);b.box('vidrio',0,1.6,.3,58,.5,7.6);[b.box('encal',-29+i*4.46,1.9,0,.35,.4,8.9) for i in range(14)];[limb(b,'encal',(-30+i*7.5,7.6,-.6),(-30+i*7.5,7.6,8.9),.22,.22,8) for i in range(9)]
            for i in range(5): b.box('losa',0,4.4+i*.9,-1.2,34-i*.1,.9,1.35-i*.24+.0)
def rectoria(b,x,y,z,a,w,d):   # new Rectoría: white wedge-shaped block, recessed glass front and a broad stair; +y faces the avenue
    with b.at(x,y,z,a):
        zb=1.4;V=lambda u,v,h:(u*w/2,v*d/2,h);hi,lo=15.6,11.2
        for s in(-1,1): b.poly('encal',[V(s,s,-1.5),V(s,-s,-1.5),V(s,-s,hi if -s>0 else lo),V(s,s,hi if s>0 else lo)][::-1]);b.poly('vidrio',[(s*(w/2+.05),4*s+2.2,6.2),(s*(w/2+.05),4*s-2.2,6.2),(s*(w/2+.05),4*s-2.2,9),(s*(w/2+.05),4*s+2.2,9)][::s])
        b.poly('encal',[V(-1,-1,-1.5),V(1,-1,-1.5),V(1,-1,lo),V(-1,-1,lo)])
        with b.at(0,-d/2,0,pi):
            for f in(2.6,6.6): [b.poly('vidrio',[(u+1.9,.05,f),(u-1.9,.05,f),(u-1.9,.05,f+2.2),(u+1.9,.05,f+2.2)]) for u in range(-22,23,4)]
        g=lambda v:lo+(hi-lo)*(v+1)/2;b.poly('teja',[V(-1,-1,lo-.3),V(1,-1,lo-.3),V(1,.55,g(.55)-.3),V(-1,.55,g(.55)-.3)]);b.box('techo',0,-d*.12,12.2,w*.62,d*.52,2.2)
        for s in(-1,1):   # solid cheeks beside the portico
            u0,u1=15,w/2;b.poly('encal',[(s*u1,d/2,-1.5),(s*u0,d/2,-1.5),(s*u0,d/2,hi),(s*u1,d/2,hi)][::s]);b.poly('encal',[(s*u0,d/2,-1.5),(s*u0,d/2-9,-1.5),(s*u0,d/2-9,hi-.9),(s*u0,d/2,hi)][::s]);b.poly('encal',[(s*u0,d/2-9,hi-.9),(s*u1,d/2-9,hi-.9),(s*u1,d/2,hi),(s*u0,d/2,hi)][::s])
        b.poly('vidrio',[(15,d/2-9,zb),(-15,d/2-9,zb),(-15,d/2-9,hi-.9),(15,d/2-9,hi-.9)]);[b.box('encal',-15+i*3,d/2-8.9,zb,.18,.25,hi-2.3) for i in range(11)];[b.box('encal',0,d/2-8.9,h,30,.3,.35) for h in(5.4,9.6)];b.box('losa',0,d/2-4.5,-1.5,30,9,1.5+zb)
        for i in range(24): b.box('encal',-14.6+i*1.27,d/2-4.4,hi-.9,.16,9.4,.55)   # sun screen
        b.box('encal',0,d/2+.1,hi-1.0,30.4,.5,1.0)
        for i in range(9): b.box('losa',0,d/2+.35+i*.62,-1.4,26,.64,1.4+zb-(i+1)*.155)
        for s in(-1,1): b.box('encal',s*13.3,d/2+2.9,-1.4,.5,6,2.6)
        with b.at(w/2-6,d/2+.04,0): escudo(b,0,11,2.0)
        with b.at(-w/2+5.4,d/2+.04,10.4): texto(b,'marino','RECTORÍA',1.35,.06)
        for i,c in enumerate((('verde','blanco','rojo'),'marino')): bandera(b,(-18,18)[i],d/2+12,-.3,11,c,i)
def gimnasio(b,R,z):   # multi-purpose hall: many-sided, low ribbed roof
    cx,cy=sum(p[0] for p in R)/len(R),sum(p[1] for p in R)/len(R);q=lambda p,k,h:(cx+(p[0]-cx)*k,cy+(p[1]-cy)*k,z+h)
    for p,s in edges(R):
        b.poly('encal',[q(p,1,-2.5),q(s,1,-2.5),q(s,1,4.2),q(p,1,4.2)]);b.poly('vidrio',[q(p,1,4.2),q(s,1,4.2),q(s,1,6.4),q(p,1,6.4)]);b.poly('marino',[q(p,1.03,6.4),q(s,1.03,6.4),q(s,1.03,7.6),q(p,1.03,7.6)]);b.poly('marino',[q(s,1.03,6.4),q(p,1.03,6.4),q(p,.99,6.4),q(s,.99,6.4)])
        K=((1.03,7.6),(.72,11.2),(.36,13.4),(.05,14.0))
        for (k,h),(m,g) in zip(K,K[1:]): b.poly('techo',[q(p,k,h),q(s,k,h),q(s,m,g),q(p,m,g)]);limb(b,'losa',q(p,k,h+.1),q(p,m,g+.1),.18,.18,4)
def alberca(b,x,y,z,a,w,d):   # Olympic pool hall: curved white roof, red service strip on the north side
    with b.at(x,y,z,a):
        n=14;D0,D1=-d/2,d*.28;f=lambda i:(D0+(D1-D0)*i/n,9.5+5.5*math.sin(pi*(i/n*.86+.1)));G=[f(i) for i in range(n+1)]
        for (v,h),(u,k) in zip(G,G[1:]):
            b.poly('techo',[(-w/2-1,v,h),(w/2+1,v,h),(w/2+1,u,k),(-w/2-1,u,k)],True)
            for s in(-1,1): b.poly('encal',[(s*w/2,v,-2),(s*w/2,u,-2),(s*w/2,u,k),(s*w/2,v,h)][::s]);b.poly('vidrio',[(s*(w/2+.05),v+.3,1.5),(s*(w/2+.05),u-.3,1.5),(s*(w/2+.05),u-.3,5.6),(s*(w/2+.05),v+.3,5.6)][::s])
        for i in range(0,n+1,1):
            for s in(-1,1): v,h=G[i];limb(b,'encal',(s*(w/2+1.2),v,-.6),(s*(w/2+.8),v,h),.16,.12,5)
        h0=G[0][1];b.poly('encal',[(-w/2,D0,-2),(w/2,D0,-2),(w/2,D0,h0),(-w/2,D0,h0)]);h1=G[-1][1];b.poly('encal',[(w/2,D1,-2),(-w/2,D1,-2),(-w/2,D1,h1),(w/2,D1,h1)])
        with b.at(0,D0,0,pi): [b.poly('vidrio',[(u+2.4,.05,1.4),(u-2.4,.05,1.4),(u-2.4,.05,7.4),(u+2.4,.05,7.4)]) for u in range(-30,31,6)]
        v0,v1=D1,d/2;b.box('encal',0,(v0+v1)/2,-2,w,v1-v0,9.6);b.box('teja',0,(v0+v1)/2,7.6,w-.8,v1-v0-.8,.1);[b.box('encal',(i-2)*13,(v0+v1)/2,7.7,3,4,1.2) for i in range(5)]
        with b.at(0,d/2,0): [b.poly('vidrio',[(u+1.9,.05,h),(u-1.9,.05,h),(u-1.9,.05,h+1.9),(u+1.9,.05,h+1.9)]) for u in range(-30,31,5) for h in(.8,4.6)];b.M=b.M@Matrix.Translation((0,.05,6.75));texto(b,'marino','ALBERCA OLÍMPICA',.8,.04)
