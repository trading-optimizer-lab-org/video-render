from camion import *
q=random.Random(11)
# ---------- calle
b=B();b.box((260,9,.1),(0,0,-.05),asph,0).box((260,90,.06),(0,0,-.1),grass,0)
for s in(-1,1):b.box((260,.25,.2),(0,s*4.6,.03),conc,.02).box((260,1.7,.12),(0,s*6.6,.02),conc,.01)
for x in range(-126,127,6):b.box((2.6,.12,.012),(x,1.9,.004),line,0)
for x in range(-126,127,2):
    for s in(-1,1):b.box((.03,1.7,.005),(x,s*6.6,.082),dsteel,0)
b.obj('road','CALLE')
wc=[mat('hw%d'%i,c,.8)for i,c in enumerate([(.62,.56,.44),(.30,.40,.46),(.55,.27,.19),(.70,.69,.64),(.42,.46,.33)])];rf=[mat('rf%d'%i,c,.9,bump=.3,bs=40)for i,c in enumerate([(.10,.09,.09),(.17,.09,.06),(.09,.11,.14)])];win=mat('win',(.10,.16,.22),.08,.2);winl=mat('winl',(1,.72,.35),.5,e=1.6)
def house(i):
    b=B();w=[10,8.6,11,9.4][i%4];W_=wc[i%5];b.box((w,8,5.4),(0,0,2.7),W_,.03).prism([(-w/2-.5,5.3),(0,8.3),(w/2+.5,5.3)],-4.5,4.5,rf[i%3]).prism([(-w/2,5.3),(0,8.0),(w/2,5.3)],-4.02,4.02,W_)
    for x in(-w*.3,w*.3):
        for z in(1.7,4.1):b.box((1.5,.12,1.3),(x,-4.02,z),wht,.02).box((1.3,.14,1.1),(x,-4.04,z),win,0).box((.05,.18,1.1),(x,-4.04,z),wht,0).box((1.3,.18,.05),(x,-4.04,z),wht,0)
    b.box((1.2,.14,2.3),(0,-4.03,1.25),wht,.02).box((1.0,.18,2.1),(0,-4.04,1.2),[red,paint,wood][i%3],.02).box((.08,.1,.08),(.35,-4.16,1.2),brass,.02).box((2.8,1.8,.25),(0,-4.8,.12),conc,.02).box((3,2,.12),(0,-4.8,2.9),rf[i%3],.02)
    for x in(-1.3,1.3):b.box((.13,.13,2.7),(x,-5.6,1.5),wht,.01)
    b.box((1.2,.14,1.0),(0,-4.02,4.1),wht,.02).box((1.0,.16,.85),(0,-4.04,4.1),win,0).box((.7,.7,1.9),(w*.28,1,7.4),rf[1],.02);return b.mesh('house')
HM=[house(i)for i in range(6)]
gar=B();gar.box((5,5.5,3),(0,0,1.5),wc[3],.03).prism([(-2.8,2.95),(0,4.6),(2.8,2.95)],-3,3,rf[0]).box((3.8,.12,2.4),(0,-2.76,1.2),wht,.02);[gar.box((3.7,.04,.04),(0,-2.84,.5+k*.55),dsteel,0)for k in range(4)];GAR=gar.mesh('gar')
for k in range(-8,9):
    inst(HM[k%6],'CALLE',None,(k*15,14.5,0));o=inst(HM[(k+3)%6],'CERCA',None,(k*15+4,-14.5,0));o.rotation_euler=(0,0,pi)
    b=B();b.box((3.2,6.4,.06),(k*15+6.8,10.6,.0),conc,0).box((3.2,6.4,.06),(k*15-3.4,-10.6,0),conc,0).box((1.2,3,.05),(k*15,9,0),conc,0).obj('dr','CALLE')
    inst(GAR,'CALLE',None,(k*15+7.4,15.6,0))
def tree(m):
    # Arbol pelado de invierno (diciembre): tronco y ramas sin hojas
    b=B();b.cyl(.15,2.7,(0,0,1.35),wood,seg=10,r2=.08);r_=random.Random(3)
    for k in range(12):
        ang=k*2*pi/12+r_.uniform(-.2,.2);tilt=r_.uniform(.35,.85);L=r_.uniform(1.4,2.6);z0=r_.uniform(2.1,3.2)
        cx,cy,cz=math.cos(ang)*math.sin(tilt)*L*.5,math.sin(ang)*math.sin(tilt)*L*.5,z0+math.cos(tilt)*L*.5
        b.cyl(.055,L,(cx,cy,cz),wood,(-math.sin(ang)*tilt,math.cos(ang)*tilt,0),seg=6,r2=.015)
        for j in(-1,1):
            a2=ang+j*.45;t2=tilt+.32;L2=L*.55
            b.cyl(.022,L2,(cx*1.5+math.cos(a2)*L2*.35,cy*1.5+math.sin(a2)*L2*.35,cz+L2*.28),wood,(-math.sin(a2)*t2,math.cos(a2)*t2,0),seg=5,r2=.008)
    return b.mesh('tree')
TR=[tree(leaf),tree(leaf2),tree(leaf)]
for k in range(-16,17):
    for s in(-1,1):
        if s>0 and 16<k*7.5+4.6<28:continue
        o=inst(TR[(k*s)%3],'CALLE'if s>0 else'CERCA',None,(k*7.5+3.6+s,s*8.8,0));z=q.uniform(.8,1.25);o.scale=(z,z,z);o.rotation_euler=(0,0,q.uniform(0,6))
lp=B();lp.cyl(.07,6,(0,0,3),dsteel,seg=10,r2=.05).box((.08,1.6,.08),(0,-.75,6),dsteel,.01).box((.25,.5,.1),(0,-1.5,5.95),lampw,.02);LP=lp.mesh('lp')
for k in range(-5,6):inst(LP,'CALLE',None,(k*24+2,5.2,0))
def car(m):
    b=B();b.box((4.4,1.8,.62),(0,0,.68),m,.16,seg=4).prism([(-1.7,.95),(-1.15,1.5),(.65,1.5),(1.35,.95)],-.78,.78,glass).box((1.7,1.5,.07),(-.25,0,1.52),m,.03)
    for x in(-1.4,1.4):
        for y in(-.85,.85):b.cyl(.34,.22,(x,y,.34),rub,(pi/2,0,0),24).cyl(.2,.24,(x,y,.34),steel,(pi/2,0,0),12)
    for y in(-.6,.6):b.box((.06,.4,.15),(2.19,y,.75),lampw,.02).box((.06,.4,.13),(-2.19,y,.78),lampr,.02)
    return b.mesh('car')
CM=[car(mat('cc%d'%i,c,.25,.2))for i,c in enumerate([(.45,.03,.03),(.5,.52,.55),(.04,.12,.3),(.75,.75,.72),(.05,.06,.07)])]
for k,(x,s)in enumerate([(-22,1),(-37,-1),(24,1),(31,1),(41,-1),(-55,1)]):o=inst(CM[k%5],'COCHES',None,(x,s*3.55,0));o.rotation_euler=(0,0,0 if s<0 else pi)
# cubo de basura, eje de la tapa en y=+.36
def wbin(m,c,withlid=True):
    r=empty(c,'bin');b=B();t=[(-.29,.12),(.29,.12),(.34,1.05),(-.34,1.05)]
    b.prism(t,-.36,-.33,m).prism(t,.33,.36,m).skin([(-.29,.12),(-.34,1.05)],-.35,.35,.03,m).skin([(.29,.12),(.34,1.05)],-.35,.35,.03,m).box((.58,.7,.03),(0,0,.13),m).box((.74,.05,.06),(0,-.36,1.04),m,.02).box((.74,.05,.06),(0,.36,1.04),m,.02)
    for x in(-.36,.36):b.box((.05,.74,.06),(x,0,1.04),m,.02).cyl(.12,.07,(x*.92,.33,.12),rub,(0,pi/2,0),20)
    b.cyl(.02,.6,(0,.45,1.05),m,(0,pi/2,0),10);b.obj('bb',c,r)
    l=B().box((.76,.78,.05),(0,-.38,.02),m,.02).box((.5,.5,.04),(0,-.38,.05),m,.02).obj('lid',c,r,(0,.38,1.09));return r,l
HB=wbin(bin2,'BIN');SB=[wbin([bin1,bin2,blk][i%3],'BINS')for i in range(9)]
for i,(r,l)in enumerate(SB):r.location=(-30+i*7.5,5.6,.08)
BT=[]
for i in range(26):o=inst(q.choice(ITEM),'BIN',HB[0]);k=q.uniform(.45,.7);o.scale=(k,)*3;o.location=(q.uniform(-.17,.17),q.uniform(-.2,.2),.25+.65*i/26);o.rotation_euler=(q.uniform(0,6),q.uniform(0,6),0);BT.append((o,V(o.location)))
hb=BATT.copy();coll('BIN').objects.link(hb);hb.parent=HB[0]
# ---------- fuego, humo y explosion
def drop_(m):
    b=B();b.sph(.5,(0,0,0),m,(1,1,1),3)
    me=b.mesh('fl')
    for v in me.vertices:
        if v.co.z>0:k=v.co.z/.5;v.co.x*=1-k*.85;v.co.y*=1-k*.85;v.co.z*=2.1
    return me
FM=[drop_(F1),drop_(F2),drop_(F3)];PM=[B().sph(.5,(0,0,0),m,(1.15,.95,.88),3,.18).mesh('puff')for m in(smk,smk2,F1,F2,F3)]
FL=[(inst(FM[i%3],'FX'),q.random(),q.random(),q.random(),q.random(),i%3)for i in range(170)];SK=[(inst(PM[0 if i%3 else 1],'FX'),q.random(),q.random(),q.random(),q.random())for i in range(110)]
def fire(areas,t,k=1,smoke=1,seed=0,h=1.7,wind=(-.5,.25)):
    """areas: lista de (x0,x1,y0,y1,z,peso)"""
    n=len(areas)
    for i,(o,a,b_,c,d,m)in enumerate(FL):
        A=areas[i%n];w=A[5]*k;p=(t*(.9+.7*c)+a)%1
        if w<=.02 or b_>w*1.2:o.location=(0,0,-90);continue
        sz=(.62-.17*m*.0)*(1-.45*(m==0))*(.6+.7*d)*min(1.25,w)*math.sin(pi*min(1,p*1.15+.12))**.8
        o.location=(lerp(A[0],A[1],b_*7%1)+wind[0]*p*.6+.12*math.sin(9*t+i),lerp(A[2],A[3],c)+wind[1]*p*.5,A[4]+h*p*(.5+.8*d)*w);o.scale=(max(.001,sz*.62),max(.001,sz*.62),max(.001,sz));o.rotation_euler=(.2*math.sin(7*t+i*2),.2*math.sin(8*t+i),0)
    for i,(o,a,b_,c,d)in enumerate(SK):
        A=areas[i%n];p=(t*(.16+.10*c)+a)%1
        if smoke<=.02 or b_>smoke*A[5]:o.location=(0,0,-90);continue
        s=(.35+2.6*p)*(.6+.6*d)*min(1,p*7)*(1-clamp((p-.8)/.2));o.location=(lerp(A[0],A[1],b_*5%1)+wind[0]*9*p*p+.3*math.sin(i+3*p),lerp(A[2],A[3],c)+wind[1]*7*p*p,A[4]+.5+9.5*p);o.scale=(max(.001,s),)*3;o.rotation_euler=(i,p*2,i*2)
def nofire():
    for x in FL+SK:x[0].location=(0,0,-90)
    for x in EX+DB+HO:x[0].location=(0,0,-90)
    for o in TANK:o.location=(0,0,-90)
    ring.location=(0,0,-90);flash.data.energy=0;jet.location=(0,0,-90)
def rv():a=q.uniform(0,2*pi);z=q.uniform(-.15,1);w=math.sqrt(1-min(1,z*z));return V((math.cos(a)*w,math.sin(a)*w,z))
EX=[(inst(PM[2+i%3],'FX'),rv(),q.random(),q.random())for i in range(120)]+[(inst(PM[i%2],'FX'),rv(),q.random(),-1-q.random())for i in range(90)]
dm=[B().box((.9,.5,.04),(0,0,0),paint,0).mesh('d1'),B().box((.6,.7,.04),(0,0,0),steel,0).mesh('d2'),B().box((.3,.2,.2),(0,0,0),dsteel,.03).mesh('d3'),B().cyl(.05,.9,(0,0,0),dsteel).mesh('d4'),*ITEM[4:8],*ITEM[:2]]
DB=[(inst(q.choice(dm),'FX'),rv(),q.random(),q.random())for i in range(130)]
tk=B().cyl(.2,1.6,(0,0,0),D.materials['carb'],(0,pi/2,0),24).sph(.2,(-.8,0,0),D.materials['carb']).sph(.2,(.8,0,0),D.materials['carb']).mesh('tk');TANK=[inst(tk,'FX')for _ in range(5)]

def disco(M,noise=0,seed=1,r0=0,n=64):
    g=random.Random(seed);t=bmesh.new();w=[1+sum(noise*math.sin(j*2*pi*i/n+g_)/j for j,g_ in((2,1.1),(3,.4),(5,2.2),(9,.7)))for i in range(n)]
    P=lambda k:[t.verts.new((k*w[i]*math.cos(2*pi*i/n),k*w[i]*math.sin(2*pi*i/n),0))for i in range(n)]
    a=P(1)
    if r0:
        c=P(r0)
        for i in range(n):t.faces.new((c[i],a[i],a[(i+1)%n],c[(i+1)%n]))
    else:t.faces.new(a)
    return B()._add(t,M,Matrix(),True)
RM=mat('ring',(.95,.88,.75),.9,a=.3);ring=disco(RM,0,1,.9,96).obj('ring','FX');jet=inst(FM[1],'FX')
HO=[(inst(B().sph(.06,(0,0,0),water,(1,1,1)).mesh('w')if i==0 else D.meshes['w'],'FX'),q.random(),q.random(),q.random())for i in range(260)]
def boom(t,c=(2.4,0,3.4)):
    c=V(c)
    if t<0:return
    flash.location=c+V((0,-1.5,1));flash.data.energy=26000*math.exp(-t*3.2)
    for i,(o,d,a,b_)in enumerate(EX):
        r=5.6*(1-math.exp(-t*4.2))*(.35+.75*a);sm=b_<0
        s=(1.1+2.4*a)*(1-math.exp(-t*7))*(clamp(1-(t-.15-a*.6)/.9)if not sm else clamp((t-.12)*2.2)*(1+.5*t));o.location=c+d*r*(1 if not sm else 1.05)+V((0,0,(1.3*t if not sm else 1.7*t+.2*t*t)))
        if o.location.z<.2:o.location.z=.2
        o.scale=(max(.001,s),)*3;o.rotation_euler=(i+t,i*2,t)
    for i,(o,d,a,b_)in enumerate(DB):
        v=d*(9+20*a);v.z=abs(v.z)*.8+5+7*b_;tl=(v.z+math.sqrt(v.z**2+19.6*c.z))/9.8;u=min(t,tl);p=c+v*u-V((0,0,4.9*u*u));p.z=max(.06,p.z);o.location=p;o.rotation_euler=(u*9*a+i,u*7*b_,i)
    for i,o in enumerate(TANK):
        v=V([(22,14,13),(-24,10,15),(9,25,17),(-12,-22,12),(26,-9,14)][i]);o.location=c+v*t-V((0,0,4.9*t*t));o.rotation_euler=(t*6,t*5+i,i)
        if o.location.z<0:o.location.z=-90
    ring.location=(c.x,c.y,.35);k=1+34*(1-math.exp(-t*2.4));ring.scale=(k,k,1)if t<.55 else(.001,.001,.001);RM.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.3*max(0,1-t/.55)
def hose(a,b_,t,n=260):
    a=V(a);b_=V(b_)
    for i,(o,u,c,d)in enumerate(HO):
        if i>=n:o.location=(0,0,-90);continue
        p=(t*1.5+u)%1;P=a.lerp(b_,p)+V((c-.5,d-.5,c*d-.25))*(.1+.7*p*p);P.z+=4*p*(1-p)*1.3;o.location=P;s=1+2*p;o.scale=(s,s,s)
# restos quemados del camion
wr=B();wr.box((8.2,1.0,.25),(4,0,.92),blk,.02).prism([(6.42,.75),(6.42,2.7),(7.7,2.9),(8.28,1.85),(8.34,.75)],-1.1,1.1,smk).box((.1,2.2,1.5),(5.9,.1,1.9),rust,.01,(.1,.2,0)).box((3,.06,1.6),(1.5,1.7,1.4),rust,.01,(.6,.1,.1)).box((2.4,.06,1.3),(3,-1.9,.5),rust,.01,(1.3,.1,.1)).box((5.5,2.3,.1),(3,0,1.1),rust,.01)
for i in range(90):wr.sph(q.uniform(.1,.35),(q.gauss(1.5,1.7),q.gauss(0,.8),q.uniform(1,1.7)-.3),smk,(1,1,.7),1,.2)
for x in(1.0,2.35,7.05):
    for y in(-1,1):wr.cyl(.42,.3,(x,y,.42),blk,(pi/2,0,0),20)
wr.obj('wreck','RUINA');BM=mat('burn',(.012,.011,.01),1,a=.38)
for i,(sx,sy)in enumerate(((7.6,4.3),(6.2,3.6),(4.8,2.7))):o=disco(BM,.16,i+3).obj('burn','RUINA');o.location=(1.5,0,.012+.006*i);o.scale=(sx,sy,1);o.rotation_euler=(0,0,.12*i)
# casas danadas: ventanas rotas, hollin y tablas por el cesped
g=random.Random(8);b=B()
for cx,w,l in((0,10,1),(15,8.6,.8),(-15,8.6,.5)):
    for x in(-w*.3,w*.3):
        for z in(1.7,4.1):
            if g.random()>l:continue
            n=11;b.prism([(cx+x+(.62+g.uniform(-.28,.1))*math.cos(-2*pi*i/n)*1.05,z+(.54+g.uniform(-.24,.08))*math.sin(-2*pi*i/n))for i in range(n)],10.30,10.34,blk)
    for i in range(int(16*l)):b.box((g.uniform(.5,1.9),g.uniform(.16,.3),.05),(cx+g.uniform(-6,6),g.uniform(6.6,10),.12+g.uniform(0,.08)),g.choice([wood,wht,rf[1],wc[2]]),0,(g.uniform(-.15,.15),g.uniform(-.15,.15),g.uniform(0,6)))
    for i in range(int(4*l)):b.box((.2,.05,g.uniform(1.2,2.4)),(cx+g.uniform(-4,4),10.25,g.uniform(.8,1.4)),wood,0,(.25,g.uniform(-.5,.5),0))
b.obj('dano','RUINA')
# coche de bomberos y patrulla
f=B();f.box((8,2.4,1.9),(0,0,1.75),red,.06).box((2,2.44,1.0),(3.4,0,3.0),red,.08).box((2.02,2.46,.7),(3.4,0,2.95),glass,.03).box((8.05,2.44,.18),(0,0,1.3),wht,0).box((8,.9,.25),(-.6,0,2.95),steel,.02).box((.5,1.8,.22),(3.6,0,3.62),lampr,.05)
for x in(-2.8,2.8):
    for y in(-1.05,1.05):f.cyl(.52,.35,(x,y,.52),rub,(pi/2,0,0),28).cyl(.3,.37,(x,y,.52),chrome,(pi/2,0,0),20)
for y in(-1.21,1.21):
    for k in range(4):f.box((1.0,.04,1.1),(-3+k*1.2,y,1.95),dsteel,.02)
FE=f.obj('engine','EMER',None,(-17,0,0));pc=inst(CM[3],'EMER',None,(-14,3.3,0));PLB=B().box((.25,.6,.14),(0,0,0),lampr,.03).box((.25,.6,.14),(0,.62,0),lampb,.03).obj('lb','EMER',None,(-13.2,-3.5,1.62))
FF=[person('EMER',turn,i,turn,'helmet',[yel,red,yel,yel][i],True,leg_=turn)for i in range(4)];PO=[person('EMER',navy,i+1,navy,'cap',navy,False)for i in range(2)]
MC=person('CARTERO',sky,1,sky,'cap',navy,False,bag=True);WK=[person('OBRERO',vest,0),person('OBRERO2',lime,1)];WK2=WK[1]
kc=[mat('kc%d'%i,c,.7)for i,c in enumerate([(.7,.1,.1),(.1,.4,.7),(.9,.65,.1),(.2,.55,.25),(.55,.2,.6)])];KD=[person('NINOS',kc[i%5],i,kc[i%5],'pelo',None,False,.34+.04*(i%3))for i in range(18)]
# colegio
e_=B();e_.box((30,10,6.5),(0,0,3.25),wc[2],.03).box((30.6,10.6,.4),(0,0,6.6),wht,.03).box((5,2,7.6),(0,-5,3.8),wht,.04).box((2.6,.2,2.6),(0,-6.05,1.35),win,.02)
for k in range(-6,7):
    if abs(k)>1:
        for z in(1.9,4.7):e_.box((1.6,.14,1.6),(k*2.2,-5.03,z),wht,.02).box((1.4,.18,1.4),(k*2.2,-5.03,z),win,0)
e_.cyl(.06,9,(8,-9,4.5),chrome,seg=8).box((1.8,.04,1.1),(8.95,-9,8.3),red,0).box((40,30,.05),(0,-14,.02),grass,0);cu=D.curves.new('sc','FONT');cu.body='SCHOOL';cu.size=1.0;cu.align_x='CENTER';cu.extrude=.04;cu.materials.append(paint2);so=D.objects.new('sc',cu);coll('COLE').objects.link(so);so.location=(0,-6.08,6);so.rotation_euler=(pi/2,0,0);e_.obj('school','COLE')
for i in range(6):inst(TR[i%3],'COLE',None,(-20+i*8,9,0))
dr=B();dr.box((.5,.5,.12),(0,0,0),blk,.04).sph(.09,(0,0,-.1),glass)
for sx_ in(-1,1):
    for sy in(-1,1):dr.box((.5,.04,.03),(sx_*.3,sy*.3,.03),dsteel,.01,(0,0,sx_*sy*pi/4)).cyl(.2,.01,(sx_*.45,sy*.45,.08),mat('rot',(.5,.5,.5),.5,a=.35),seg=20)
DRN=dr.obj('drone','DRON')
# ---------- bateria grande abierta
r_=B();n=9
for k in range(n):
    r0=2.3-k*.235;M_=[pred,wht,pblue][k%3] if False else [mat('ly0',(.95,.30,.06),.4)if k==0 else D.materials['ly0'],mat('ly1',(.85,.88,.9),.3)if k==0 else D.materials['ly1'],mat('ly2',(.05,.25,.75),.4)if k==0 else D.materials['ly2']][k%3]
    P=[(r0*math.cos(a),r0*math.sin(a))for a in[pi*.0+i*pi/20 for i in range(0,41)]];th=.13 if k%3!=1 else .05
    t=bmesh.new()
    for (x0,y0),(x1,y1)in zip(P,P[1:]):
        if y0<-.01 and y1<=.01 and x0<=0.01:continue
        vs=[t.verts.new(c)for c in((x0,y0,0),(x1,y1,0),(x1,y1,5.4-k*.12),(x0,y0,5.4-k*.12))];t.faces.new(vs)
    g=bmesh.ops.solidify(t,geom=t.faces[:],thickness=th);r_._add(t,M_,Matrix.Translation((0,0,.3)))
r_.cyl(.12,5.6,(0,0,3),steel).cyl(2.46,.12,(0,0,.18),chrome,seg=64).obj('jelly','PILA')
cs=B();t=bmesh.new()
for i in range(0,31):
    a0=i*pi/20;a1=(i+1)*pi/20
    if a1>pi*1.02+.0 and a1<=1.5*pi+.1:continue
    t.faces.new([t.verts.new(c)for c in((2.5*math.cos(a0),2.5*math.sin(a0),.1),(2.5*math.cos(a1),2.5*math.sin(a1),.1),(2.5*math.cos(a1),2.5*math.sin(a1),6),(2.5*math.cos(a0),2.5*math.sin(a0),6))])
bmesh.ops.solidify(t,geom=t.faces[:],thickness=.1);cs._add(t,battm,Matrix());cs.obj('case','PILA')
# capas planas: positivo, lamina, negativo
LAY=[]
for k,(m,z)in enumerate([(mat('Lp',(.95,.30,.06),.4),.62),(mat('Lf',(.85,.92,.95),.25,a=.55),0),(mat('Ln',(.05,.25,.75),.4),-.62)]):
    t=bmesh.new();bmesh.ops.create_grid(t,x_segments=70,y_segments=30,size=1);t.transform(Matrix.Diagonal((5,2.4,1,1)));me=D.meshes.new('lay');t.to_mesh(me);t.free();me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    o=inst(me,'CAPAS');s_=o.modifiers.new('s','SOLIDIFY');s_.thickness=.22 if k!=1 else .05;s_.offset=0;LAY.append((o,[tuple(v.co)for v in me.vertices],z))
def layers(cr,gap=1,t=0):
    for k,(o,base,z)in enumerate(LAY):
        c=[]
        for x,y,_ in base:
            d=math.exp(-((x-.4)**2*1.1+y*y*.5));w=z*gap;w-=(1.0*cr*d if k==0 else (.62 if k==1 else .10)*cr*d)*(1 if k<2 else .5)
            if k==1 and cr>.6 and d>.55:w-=40*(cr>.75)*(d>.72)
            c+=[x,y,w]
        o.data.vertices.foreach_set('co',c);o.data.update()
SP=[(inst(PM[2],'CAPAS'),rv(),q.random())for _ in range(70)]
def sparks(t,k=1,c=(.4,-.2,.1)):
    for o,d,a in SP:
        p=(t*1.8+a)%1
        if k<=0:o.location=(0,0,-90);continue
        o.location=V(c)+d*p*2.6*k-V((0,0,1.2*p*p));s=.13*(1-p)*k;o.scale=(s,s,s)
# ---------- vertedero
b=B();t=bmesh.new();bmesh.ops.create_grid(t,x_segments=90,y_segments=60,size=1);t.transform(Matrix.Diagonal((60,40,1,1)))
for v in t.verts:
    d=max(0,v.co.y-6);v.co.z=(.25*math.sin(v.co.x*.35)*math.sin(v.co.y*.4)+.12*math.sin(v.co.x*1.3+v.co.y))*(abs(v.co.y)>3.5)+min(6,d*.33)-.05
b._add(t,dirt,Matrix(),True);b.obj('tierra','VERT')
for i in range(900):
    x=q.uniform(-26,26);y=q.uniform(4.6,15);o=inst(q.choice(ITEM),'VERT',None,(x,y,.1+max(0,y-6)*.33+q.uniform(0,.3)));k=q.uniform(1,1.9);o.scale=(k,k,k*.7);o.rotation_euler=(q.uniform(0,6),q.uniform(0,6),0)
for i in range(700):
    x=q.uniform(-15,15);y=q.uniform(-2.6,2.6);o=inst(q.choice(ITEM),'CAMA',None,(x,y,.12+q.uniform(0,.25)));k=q.uniform(1,1.7);o.scale=(k,k,k*.6);o.rotation_euler=(q.uniform(0,6),q.uniform(0,6),0)
B().box((34,7,.2),(0,0,0),dirt,0).obj('camaf','CAMA')
sl=B();t=bmesh.new();bmesh.ops.create_grid(t,x_segments=80,y_segments=24,size=1);t.transform(Matrix.Diagonal((15,3.2,1,1)))
for v in t.verts:v.co.z=.06*math.sin(v.co.x*2.1)*math.cos(v.co.y*3)+.03*math.sin(v.co.x*7)
sl._add(t,dirt,Matrix(),True);SOIL=sl.obj('soil','SUELO')
CMP=empty('COMPAC','cmp');b=B();b.box((5.2,2.2,1.5),(-.4,0,2.2),yel,.12,seg=3).box((1.9,1.9,1.7),(.8,0,3.6),glass,.08).box((2.1,2.1,.18),(.8,0,4.5),yel,.05).box((.35,4.6,1.9),(4.6,0,1.3),yel,.08).box((2.4,.3,.3),(3.4,1.2,1.4),dsteel,.03).box((2.4,.3,.3),(3.4,-1.2,1.4),dsteel,.03).cyl(.1,1.2,(-2,.6,3.4),chrome);[b.box((.06,1.9,.12),(-3.02,0,1.8+k*.25),blk,0)for k in range(4)];b.obj('cb','COMPAC',CMP)
w=B();w.cyl(.95,1.25,(0,0,0),dsteel,(pi/2,0,0),36)
for i in range(14):
    for j in(-.45,0,.45):a=(i+(j==0)*.5)*2*pi/14;w.box((.26,.22,.2),(1.0*math.cos(a),j,1.0*math.sin(a)),steel,.03,(0,-a,0))
me=w.mesh('cw');CW=[inst(me,'COMPAC',CMP,(x,y,1.08))for x in(-1.9,1.9)for y in(-1.5,1.5)]
# ---------- estudio y objetos sueltos
B().box((160,160,.1),(0,0,-.05),floor,0).obj('fl','ST')
PIS=B();PIS.cyl(1.0,.1,(0,0,-.05),chrome,seg=48).cyl(.94,.5,(0,0,-.35),steel,seg=48).cyl(.36,3.4,(0,0,1.6),chrome,seg=32).cyl(1.7,.18,(0,0,3.35),yel,seg=48);PIS=PIS.obj('pis','PISTON');PO_=B().cyl(.93,1,(0,0,.5),oil,seg=48).obj('po','PISTON');t=bmesh.new()
cy=B()
for i in range(0,28):
    a0=i*2*pi/40+pi*1.83;a1=a0+2*pi/40;t.faces.new([t.verts.new((1.12*math.cos(a),1.12*math.sin(a),z))for a,z in((a0,0),(a1,0),(a1,3.6),(a0,3.6))])
bmesh.ops.solidify(t,geom=t.faces[:],thickness=.14);cy._add(t,dsteel,Matrix());cy.cyl(1.15,.2,(0,0,-.1),dsteel,seg=48).cyl(.16,3,(-1.9,0,.2),dsteel,(0,pi/2,0)).obj('cil','PISTON')
CS=[inst(CM[i%5],'COCHES11')for i in range(11)]
PSI=[B().cyl(.5,1,(0,0,.5),m,seg=40).obj('psi','BARRAS')for m in(grn,oil)]
tire=B();[tire.cyl(.52-.03*abs(i),.07,(0,i*.07,0),rub,(pi/2,0,0),40)for i in range(-2,3)];tire.cyl(.3,.38,(0,0,0),chrome,(pi/2,0,0),24);TIRE=tire.obj('tire','BARRAS')
CUB=[B().box((1,1,1),(0,0,.5),m,.03).obj('cu','DENS')for m in(glass,)]
DN=[]
for j in range(2):
    for i in range(150):
        if j==0 and i>=45:break
        o=inst(q.choice(ITEM),'DENS');k=q.uniform(.75,1.05);o.scale=(k,k,k*(.7 if j else 1));o.rotation_euler=(q.uniform(0,6),q.uniform(0,6),0);z=.2+1.5*(i/(150 if j else 45));DN.append((o,j,q.uniform(-.8,.8),q.uniform(-.8,.8),z))
fr=B()
for j in(-1.6,1.6):
    for x in(-1,1):
        for y in(-1,1):fr.box((.06,.06,2),(j+x,y,1),cut if j>0 else wht,.01)
        for z in(0,2):fr.box((.06,2,.06),(j+x,0,z),cut if j>0 else wht,.01).box((2,.06,.06),(j,x,z),cut if j>0 else wht,.01)
fr.obj('fr','DENS')
# valvula de seguridad en corte
v_=B();v_.cyl(.55,.4,(0,0,.2),brass,seg=6);t=bmesh.new()
for i in range(0,26):
    a0=i*2*pi/40+pi*1.9;a1=a0+2*pi/40;t.faces.new([t.verts.new((.5*math.cos(a),.5*math.sin(a),z))for a,z in((a0,.4),(a1,.4),(a1,2.2),(a0,2.2))])
bmesh.ops.solidify(t,geom=t.faces[:],thickness=.14);v_._add(t,brass,Matrix());v_.cyl(.16,1.6,(1.0,0,1.9),brass,(0,pi/2,0)).cyl(1.6,.3,(0,0,-.2),D.materials['carb'],seg=48).obj('prdb','VALV');PLUG=B().cyl(.34,.62,(0,0,0),redon,seg=32).obj('plug','VALV');GAS=[(inst(B().sph(.07,(0,0,0),gas,(1,1,1)).mesh('gs')if i==0 else D.meshes['gs'],'VALV'),q.random(),q.random(),q.random())for i in range(120)]
# caja de recogida
bx=B();bx.box((1.5,1.0,2.0),(0,0,1.0),grn,.08,seg=4).box((.9,.1,.28),(0,-.5,1.55),blk,.04).box((1.1,.04,.55),(0,-.51,.85),wht,.02).box((.2,.05,.34),(0,-.53,.85),battm,.02).box((.09,.05,.06),(0,-.53,1.05),battm,.01).obj('caja','CAJA');TB=BATT.copy();coll('CAJA').objects.link(TB);TAPE=B().cyl(.285,.14,(0,0,.42),yel,seg=40).cyl(.285,.14,(0,0,-.46),yel,seg=40).cyl(.285,.02,(0,0,.5),yel,seg=40).obj('tape','CAJA');HB2=BATT.copy();coll('SOLA').objects.link(HB2)
# bomba
pm=B();pm.box((1.6,1.2,1.3),(0,0,1.0),dsteel,.1,seg=3).cyl(.45,.5,(-1.0,0,1.0),steel,(0,pi/2,0),32).cyl(.12,1.6,(1.4,.3,1.3),oil,(0,pi/2,0)).cyl(.12,1.6,(1.4,-.3,.8),oil,(0,pi/2,0)).box((2.2,1.4,1.6),(-2.6,0,1.1),paint2,.12,seg=3)
for k in range(4):pm.cyl(.17,.35,(-3.3+k*.46,0,2.05),steel,seg=20)
pm.obj('pump','BOMBA');FAN=B();[FAN.box((.08,.8,.1),(0,.4*math.cos(i*pi/3),.4*math.sin(i*pi/3)),yel,.01,(i*pi/3,0,0))for i in range(6)];FAN=FAN.obj('fan','BOMBA',None,(-1.3,0,1.0));FLW=[(inst(B().sph(.09,(0,0,0),F1,(1,1,1)).mesh('of')if i==0 else D.meshes['of'],'BOMBA'),i/24)for i in range(24)]
JU=[(inst(B().sph(.05,(0,0,0),mat('jugo',(.10,.055,.014),.3),(1,1,1)).mesh('ju')if i==0 else D.meshes['ju'],'JUGO'),q.random(),q.random(),q.random())for i in range(90)];PUD=disco(D.materials['jugo'],.22,4).obj('pud','JUGO');D.materials['jugo'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.12
VLB=B().box((.3,.24,.2),(0,0,.1),brass,.03).cyl(.05,.2,(0,0,.28),brass,seg=12).obj('vlb','VALVU',None,(5.0,0,2.15));VLH=B().cyl(.13,.05,(0,0,0),red,seg=20).cyl(.03,.2,(0,0,-.08),chrome,seg=10).obj('vlh','VALVU',None,(5.0,0,2.58))
