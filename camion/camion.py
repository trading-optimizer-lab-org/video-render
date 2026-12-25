from base import *
# X hacia delante, morro en +X; z altura. Bisagra trasera en x=0
DP=V((-1.15,0,1.75));UP=V((-.65,0,2.75));RL=(UP-DP).normalized()
TAILP=[(0,1.12),(0,3.5),(-1.2,3.5),(-1.72,2.78),(-2.2,1.5),(-2.08,1.1),(-1.65,.72),(-1.05,.62),(-.45,.82)]
ARC=[(DP.x+1.03*math.cos(math.radians(a)),DP.z+1.03*math.sin(math.radians(a)))for a in range(-162,-47,8)]+[(0,1.16)]
mat('carb',(.03,.032,.036),.35,bump=.35,bs=40)
class Truck:
    def __init__(s,c,extra=True):
        s.c=c;r=s.root=empty(c,'root');s.near=c+'_near';s.cov=c+'_cov';s.cu=c+'_cut'
        b=B();b.box((6.1,2.4,.1),(3.05,0,1.15),steel,.01).box((6.1,2.4,.08),(3.05,0,3.46),paint,.02).box((6.1,.07,2.3),(3.05,1.17,2.3),paint,.01).box((6.05,.02,2.2),(3.02,1.125,2.3),rust,0)
        b.box((.08,2.4,2.3),(6.08,0,2.3),paint,.01)
        for x in(.1,1.3,2.5,3.7,4.9,6.0):b.box((.12,.08,2.35),(x,1.23,2.3),paint2)
        for y in(-.42,.42):b.box((8.1,.12,.24),(4,y,.92),dsteel)
        for x in(1.0,2.35,7.05):b.cyl(.09,2.0,(x,0,.56),dsteel,(pi/2,0,0))
        b.box((1.0,.5,.55),(4.6,-.95,.75),dsteel,.05).cyl(.27,1.1,(5.6,-.92,.76),chrome,(0,pi/2,0)).box((.7,.55,.5),(3.6,-.92,.75),paint2,.04)
        for x in(1.0,2.35):b.box((1.2,.5,.05),(x,-1.0,1.1),blk)
        b.obj('body',c,r)
        # cabina
        P=[(6.42,.75),(6.42,3.0),(6.6,3.12),(7.75,3.12),(8.0,2.95),(8.28,1.85),(8.34,.75)]
        k=B();k.prism(P,-1.15,1.15,wht)
        k.box((.05,1.95,.95),(8.13,0,2.42),glass,.02,(0,-.24,0))
        for y in(-1.16,1.16):
            k.box((.95,.03,.78),(7.42,y,2.45),glass,.01).box((1.15,.03,1.35),(7.35,y*.998,1.5),wht,.02).box((.2,.05,.04),(6.95,y*1.01,1.95),blk)
            k.box((.07,.25,.5),(8.2,y*1.2,2.35),blk,.03).box((.05,.4,.05),(8.15,y*1.1,2.6),blk).box((.06,.36,.2),(8.36,y*.72,1.15),lampw,.02).box((.06,.16,.2),(8.36,y*.95,1.15),lampo,.02)
        k.box((.05,1.2,.55),(8.33,0,1.55),blk,.02).box((.22,2.35,.3),(8.36,0,.75),dsteel,.05)
        for i in range(4):k.box((.03,1.15,.05),(8.36,0,1.38+i*.12),chrome,.005)
        for y in(-.7,0,.7):k.box((.12,.2,.08),(7.7,y,3.17),lampo,.02)
        k.obj('cab',c,r)
        w=B();w.cyl(.52,.3,(0,0,0),rub,(pi/2,0,0),40).cyl(.3,.32,(0,0,0),steel,(pi/2,0,0),24).cyl(.1,.36,(0,0,0),dsteel,(pi/2,0,0),12)
        for i in range(8):a=i*pi/4;w.cyl(.03,.35,(.2*math.cos(a),0,.2*math.sin(a)),blk,(pi/2,0,0),8)
        for i in range(28):a=i*2*pi/28;w.box((.05,.31,.05),(.515*math.cos(a),0,.515*math.sin(a)),rub,0,(0,-a,0))
        me=w.mesh('wheel');s.wh=[inst(me,c,r,(x,y,.52))for x in(1.0,2.35)for y in(-1.0,-.66,.66,1.0)]+[inst(me,c,r,(7.05,y,.52))for y in(-.98,.98)]
        n=B();n.box((6.1,.06,2.3),(3.05,-1.2,2.3),paint,.01)
        for x in(.1,1.3,2.5,3.7,4.9,6.0):n.box((.12,.08,2.35),(x,-1.25,2.3),paint2)
        n.box((5.6,.02,.28),(3.05,-1.235,1.45),yel,0);n.obj('near',s.near,r)
        q=B()  # borde del corte
        for z in(1.17,3.45):q.box((6.1,.06,.1),(3.05,-1.2,z),cut,.01)
        q.box((.1,.06,2.3),(6.05,-1.2,2.3),cut,.01).obj('cutb',s.cu,r)
        # trasera
        t=s.tail=empty(c,'tail',r,(0,0,3.45));o=V((0,0,-3.45));sh=lambda P:[(x,z-3.45)for x,z in P]
        b=B();b.prism(sh(TAILP),1.13,1.2,paint).skin(sh(TAILP[1:4]),-1.18,1.18,.06,paint).skin(sh(ARC),-1.13,1.13,.06,rust)
        b.box((.16,2.4,.14),(-2.16,0,1.45-3.45),yel,.03).box((.1,2.3,.3),(-1.95,0,.95-3.45),dsteel).box((.35,2.2,.06),(-2.2,0,.62-3.45),dsteel).box((.5,.08,.3),(-1.95,.9,.72-3.45),dsteel).box((.5,.08,.3),(-1.95,-.9,.72-3.45),dsteel)
        for y in(-1.0,1.0):b.box((.05,.18,.22),(-2.22,y,1.2-3.45),lampr,.02).box((.05,.2,.12),(-1.74,y,2.95-3.45),lampo,.02).cyl(.022,1.1,(-2.05,y*1.18,2.1-3.45),yel,(0,.33,0),10)
        b.obj('tb',c,t)
        n=B();n.prism(sh(TAILP),-1.2,-1.13,paint).box((.03,.03,.5),(-1.0,-1.24,2.0-3.45),yel).box((.28,.06,.4),(-1.75,-1.22,1.85-3.45),yel,.02)
        for i in range(3):n.cyl(.035,.05,(-1.82+i*.07,-1.27,1.95-3.45),[red,grn,blk][i],(pi/2,0,0),12)
        n.obj('tn',s.near,t)
        q=B();q.skin(sh(TAILP+TAILP[:1]),-1.21,-1.15,.09,cut).obj('cutt',s.cu,t)
        z=B();z.box((.1,2.2,.8),(.02,0,.40),steel,.02).box((.06,2.2,.1),(-.05,0,.7),yel,.01)
        for y in(-.8,0,.8):z.box((.09,.12,.76),(-.08,y,.4),dsteel,.01)
        s.sl=z.obj('slide',c,t);s.sl.rotation_euler=(0,math.atan2(RL.x,RL.z),0)
        z=B();z.box((1.0,2.2,.07),(.5,0,0),steel,.015).box((.12,2.2,.1),(.97,0,.0),yel,.02).cyl(.09,2.24,(0,0,0),dsteel,(pi/2,0,0))
        for y in(-1.0,-.5,0,.5,1.0):z.box((.85,.07,.16),(.42,y,.1),dsteel,.01)
        s.bl=z.obj('blade',c,t)
        bc=B().cyl(1,1,(0,0,.5),dsteel,seg=16).mesh('barrel');rc=B().cyl(1,1,(0,0,.5),chrome,seg=16).mesh('rod');s.cy=[(inst(bc,c,t),inst(rc,c,t),y,k)for y in(-1.0,1.0)for k in(0,1)]
        # pared
        z=B();P=[(-.05,1.22),(-.12,1.6),(-.02,2.6),(.28,3.38),(.36,3.38),(.12,2.6),(.02,1.6),(.06,1.22)];z.prism(P,-1.1,1.1,yel)
        for y in(-.9,0,.9):z.prism([(.05,1.25),(.05,2.6),(.3,3.3),(.75,1.25)],y-.04,y+.04,dsteel)
        z.box((.9,2.1,.08),(.45,0,1.26),dsteel);s.wall=z.obj('wall',c,r);s.tel=[inst(rc if i else bc,c,r)for i in range(3)]
        # tanques de gas
        g=B();carb=D.materials.get('carb')or mat('carb',(.03,.032,.036),.35,bump=.35,bs=40);s.tk=[]
        for i in range(5):g.cyl(.2,1.75,(1.3+i*.52,0,3.78),carb,(pi/2,0,0),28).sph(.2,(1.3+i*.52,-.87,3.78),carb).sph(.2,(1.3+i*.52,.87,3.78),carb);[g.box((.03,.42,.0+.42),(1.3+i*.52,y,3.76),dsteel,.01,(0,0,pi/2))for y in(-.5,.5)]
        for y in(-1.12,1.12):
            g.cyl(.018,2.4,(2.34,y*.99,3.6),chrome,(0,pi/2,0),8)
        g.box((2.9,2.0,.06),(2.34,0,3.54),dsteel);g.obj('tanks',c,r)
        s.pr=[B().cyl(.05,.12,(0,0,0),brass,(pi/2,0,0),6).cyl(.03,.18,(0,0,.06),brass,seg=8).obj('prd',c,r,(1.3+i*.52,y,3.78))for i in range(5)for y in(-1.1,1.1)]
        k=B();k.prism([(.75,3.5),(.95,4.08),(3.75,4.08),(4.0,3.5)],-1.16,1.16,wht);k.obj('cover',s.cov,r)
        s.fill=B().box((1,1.35,1.95),(.5,.42,2.2),dirt,0).obj('fill',c,r)
        s.load=[];s.hop=[]
        q=random.Random(3)
        N=620 if extra else 260
        for i in range(N):
            o=inst(q.choice(ITEM),c,r);d=5.75*i/N+q.uniform(-.1,.1);y=-1.0+abs(q.gauss(0,.42));y=y if y<1 else q.uniform(-1,1);k=q.uniform(.8,1.25);o.scale=(k*.72,k,k);s.load.append((o,d+.2,y,q.uniform(1.36,3.2),q.uniform(-.8,.8),q.uniform(0,1),(q.uniform(0,6),q.uniform(0,6),q.uniform(0,6)),k))
        for i in range(64):
            o=inst(q.choice(ITEM),c,r);k=q.uniform(.8,1.15);o.scale=(k,)*3;a=q.uniform(-148,-72);rr=q.uniform(.42,.84);s.hop.append((o,a,rr,-.98+abs(q.gauss(0,.65))%1.9,(q.uniform(0,6),q.uniform(0,6),q.uniform(0,6)),q.random(),k))
        s.batt=BATT.copy();coll(c).objects.link(s.batt);s.batt.parent=r;s.v=None
        s.pose()
    def cut_(s,on):COL[s.near].hide_render=on;COL[s.cu].hide_render=not on
    def pose(s,x=0,q=0,e=3,tail=0,hop=1,load=1,fallv=1.2,batt=None,y=0,rz=0,roll=None,drop=None,grow=1):
        """q: fase del ciclo 0..4. e: posicion de la pared. hop: fraccion de basura en la tolva"""
        s.root.location=(x,y,0);s.root.rotation_euler=(0,0,rz)
        for w in s.wh:w.rotation_euler=(0,(x if roll is None else roll)/.52,0)
        b=ease(q)if q<1 else 1 if q<2 else 1-ease(q-2)if q<3 else 0
        sl=0 if q<1 else ease(q-1)if q<2 else 1 if q<3 else 1-ease(q-3)
        s.sl_=sl;P=UP.lerp(DP,sl);ph=math.radians(lerp(-50,-186,b));s.P=P;s.ph=ph;loc=P-V((0,0,3.45))
        s.sl.location=loc;s.bl.location=loc;s.bl.rotation_euler=(0,-ph,0);s.tail.rotation_euler=(0,tail*1.25,0)
        for ba,ro,yy,k in s.cy:
            if k==0:a=V((-.25,yy,-.12));c=loc+V((.02,yy,.05))
            else:a=loc+RL*.72+V((-.1,yy*.86,0));c=loc+V((math.cos(ph)*.5,yy*.86,math.sin(ph)*.5+.12))
            m=a.lerp(c,.55);bar(ba,a,m,.065);bar(ro,a,c,.036)
        s.wall.location=(e,0,0);L=6.0-(e+.5)
        for i,o in enumerate(s.tel):bar(o,(6.0,0,2.0),(6.0-L*(i+1)/3,0,2.0),.17-.045*i)
        s.fill.scale=(max(.01,(e-.35)*grow),1,1);s.fill.location=(.2 if load and e>.6 else 0,0,0 if load and tail<.5 else -90)
        for i,(o,d,yy,z,dx,u,rot,k) in enumerate(s.load):
            px=e-d
            if not load or(px<-.02 and tail<.3)or px<.02-(tail>.3)*99:o.location=(0,0,-90);continue
            rr=V(rot)
            if px<0:
                h=.12+u*.95*(1-min(1,abs(yy)*.3));tl=math.sqrt(max(.01,(z-h)/4.9));tau=-px/fallv
                if tau<tl:z-=4.9*tau*tau;rr=rr+V((tau*3,tau*2,0))
                else:z=h;rr=rr+V((tl*3,tl*2,0));px=-fallv*tl-.4*dx*(1+u)-max(0,d-1)*.32*(1-u);yy=yy*(1.5)+dx*.5
            o.location=(px,yy,z);o.rotation_euler=rr
        bd=math.degrees(ph)
        for o,a,rr,yy,rot,u,k in s.hop:
            if u>hop:o.location=(0,0,-90);continue
            if drop is not None:
                t=clamp(drop*1.6-u*.6)
            c=DP
            if 2<=q<3:a=max(a,bd+9)
            elif q>=3:a=max(a,-41);c=P
            px=c.x+rr*math.cos(math.radians(a));pz=c.z+rr*math.sin(math.radians(a))
            if q>=3:f=ease(q-3);px+=f*(.35+.5*u);pz=lerp(pz,1.4+1.7*u,f*.7);
            if drop is not None:px=lerp(-2.5-.3*u,px,t);pz=lerp(3.1+u*.4,pz,t*t);
            if drop is not None and t<=0:pz=-90
            o.location=(px,yy,pz);o.rotation_euler=V(rot)+V((0,(a+110)*.02,0))
        if batt is None:s.batt.location=(0,0,-90)
        else:s.batt.location=batt[0];s.batt.scale=(batt[1],)*3;s.batt.rotation_euler=batt[2]if len(batt)>2 else(0,.5,.4)
# basura
def items():
    L=[];q=random.Random(5)
    for m in(bagk,bagk,bagw,bagk):
        b=B();b.sph(.24,(0,0,0),m,(1.08,.92,.76),3,.16,q).cyl(.05,.12,(0,0,.21),m,seg=8,r2=.09);L.append(b.mesh('bag'))
    for m,z in((card,(.42,.32,.24)),(card2,(.36,.36,.10)),(card,(.55,.4,.05)),(wht,(.3,.2,.08)),(pred,(.22,.07,.32)),(pblue,(.24,.08,.30))):
        b=B();b.box(z,(0,0,0),m,.008)
        if m in(card,card2):b.box((z[0]*1.004,.05,z[2]*1.01),(0,0,0),paper,0)
        L.append(b.mesh('box'))
    for m in(pgreen,pblue,wht):b=B();b.cyl(.055,.22,(0,0,0),m,seg=16).cyl(.055,.08,(0,0,.15),m,seg=16,r2=.02).cyl(.022,.04,(0,0,.2),red,seg=10);L.append(b.mesh('bot'))
    for m in(steel,pred):L.append(B().cyl(.05,.15,(0,0,0),m,seg=16).cyl(.045,.155,(0,0,0),chrome,seg=16).mesh('can'))
    L.append(B().sph(.13,(0,0,0),paper,(1,1,.8),2,.14,q).mesh('ball'));L.append(B().sph(.09,(0,0,0),ppink,(1,1,1)).sph(.06,(0,0,.12),ppink).mesh('toy'))
    L.append(B().box((.4,.4,.045),(0,0,0),card2,.005).cyl(.15,.05,(0,0,0),food,seg=20).mesh('pizza'));L.append(B().sph(.1,(0,0,0),food,(1.4,.7,.6),2,.1,q).mesh('food'))
    return L
ITEM=items()
# pila cilindrica, 1 unidad de alto
b=B();b.cyl(.27,.78,(0,0,.02),battm,seg=40).cyl(.272,.2,(0,0,-.40),batk,seg=40).cyl(.26,.03,(0,0,.425),chrome,seg=40).cyl(.09,.06,(0,0,.46),chrome,seg=24)
b.box((.02,.10,.026),(-.262,0,.25),wht,0).box((.02,.026,.10),(-.262,0,.25),wht,0);
def letrero(b,s,M,h,ang,r,z0):   # texto a lo largo del cuerpo de la pila
    cu=D.curves.new('t','FONT');cu.body=s;cu.size=h;cu.offset=.004;cu.extrude=.004;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=3;o=D.objects.new('t',cu);S.collection.objects.link(o)
    me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();t=bmesh.new();t.from_mesh(me);D.objects.remove(o)
    b._add(t,M,Matrix.Rotation(ang,4,'Z')@Matrix.Translation((r,0,z0))@Euler((pi/2,0,pi/2)).to_matrix().to_4x4()@Matrix.Rotation(pi/2,4,'Z'))
for a in(pi,pi/3,-pi/3):letrero(b,'LITHIUM-ION',wht,.105,a+.8,.268,.0)
BATT=b.obj('batt','HIDE');COL['HIDE'].hide_render=True
# personas
skins=[mat('sk%d'%i,c,.6)for i,c in enumerate([(.62,.38,.26),(.30,.16,.10),(.80,.56,.42)])];pant=mat('pant',(.03,.045,.08),.8);refl=mat('refl',(.85,.87,.9),.25,.4,e=.15);vest=mat('vest',(.95,.30,.02),.7);lime=mat('lime',(.60,.85,.05),.7);navy=mat('navy',(.03,.06,.16),.7);turn=mat('turn',(.10,.085,.06),.8);sky=mat('sky',(.22,.40,.62),.7);hair=mat('hair',(.05,.03,.02),.8)
def person(c,top,k=0,sleeve=None,hat='cap',hatm=None,stripe=True,sc=.53,bag=False,leg_=None):
    k=skins[k%3];sleeve=sleeve or navy;hatm=hatm or navy;leg_=leg_ or pant
    r=empty(c,'per');r.scale=(sc,)*3;b=B();b.box((.86,.50,1.15),(0,0,2.05),top,.2,seg=5)
    if stripe:b.box((.875,.515,.09),(0,0,1.82),refl,.03).box((.875,.515,.09),(0,0,2.12),refl,.03)
    b.box((.76,.46,.34),(0,0,1.42),leg_,.13,seg=4).box((.24,.24,.2),(0,0,2.68),k,.08,seg=4).box((.56,.54,.62),(0,0,3.03),k,.24,seg=6)
    if hat=='cap':b.box((.60,.58,.24),(0,0,3.26),hatm,.11,seg=4).box((.44,.30,.05),(0,.36,3.19),hatm,.02)
    elif hat=='helmet':b.box((.66,.66,.3),(0,0,3.28),hatm,.14,seg=5).box((.8,.95,.06),(0,-.06,3.18),hatm,.03).box((.16,.05,.2),(0,.34,3.34),yel,.02)
    else:b.box((.62,.60,.3),(0,-.03,3.25),hair,.13,seg=5)
    for x in(-.12,.12):b.box((.06,.03,.09),(x,.265,3.05),blk,.012)
    if bag:b.box((.2,.6,.5),(.52,0,1.5),mat('bg',(.05,.09,.2),.8),.06)
    b.obj('pb',c,r);q=[]
    am=B().box((.23,.25,.62),(0,0,-.26),sleeve,.1,seg=4).box((.19,.62,.20),(0,.24,-.52),sleeve,.09,seg=4).box((.19,.22,.19),(0,.60,-.52),k,.08,seg=4).mesh('am')
    lm=B().box((.31,.34,1.25),(0,0,-.62),leg_,.12,seg=4).box((.32,.54,.22),(0,.07,-1.27),blk,.08,seg=4).mesh('lm')
    for m,l in((am,(-.53,0,2.5)),(am,(.53,0,2.5)),(lm,(-.2,0,1.38)),(lm,(.2,0,1.38))):q.append(inst(m,c,r,l))
    return r,q
def pp(P,x,y,rz=0,walk=None,arms=None,z=0,t=0):
    r,q=P;r.location=(x,y,z+(abs(math.sin(walk))*.04 if walk is not None else 0));r.rotation_euler=(0,0,rz)
    s=math.sin(walk)if walk is not None else 0;a=arms if arms is not None else(-.5*s,.5*s)
    q[0].rotation_euler=(a[0],0,0);q[1].rotation_euler=(a[1],0,0);q[2].rotation_euler=(.6*s,0,0);q[3].rotation_euler=(-.6*s,0,0)
