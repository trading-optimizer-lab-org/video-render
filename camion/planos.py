from mundo import *
T=Truck('T');SH={}
DAY=['CALLE','L_day'];ST=['ST','L_st'];TR_=['T','T_cov'];WA=['CALLE','L_day','COCHES','BINS']
def shot(gr,e,cutaway=None,lit=1):
    def w(f):SH[f.__name__]=(gr,e,cutaway,lit,f);return f
    return w
bt=lambda x,z,y=-1.0,s=.34,r=(.3,.6,.4):((x,y,z),s,r)
def cyc(u,d,a=0,b=4):return a+(b-a)*clamp(u/d)
def spinfire(k,t,e=3,x=0,z=2.6,sm=1):fire([(x+.2,x+e-.3,-.9,.6,z,1*k),(x-1.6,x-.2,-.9,.6,1.3,.8*k)],t,k,sm)
# --- gancho
@shot(WA+TR_+['FX'],'day',False)
def h_street(u,p,d):T.pose(x=0,e=3);fire([(-1.9,-.6,-.9,.9,2.3,1),(.3,2.4,-.8,.8,3.6,.75*p+.3)],u+3,1,1);cm(p,(-10,-8.5,2.2),(1,0,2.5),(-7.6,-7,1.9),(1,0,2.7),30,8)
@shot(ST+['SOLA'],'studio')
def h_batt(u,p,d):HB2.location=(0,0,.75);HB2.scale=(1,)*3;HB2.rotation_euler=(.25,.5,u*.9);cm(p,(0,-3.4,1.2),(0,0,.75),(0,-2.7,1.0),(0,0,.75),42,2.8)
@shot(WA+TR_+['FX','RUINA'],'day',False)
def h_boom(u,p,d):
    t=u-.45;T.pose(x=0,e=3)
    if t<.12:fire([(-1.9,-.6,-.9,.9,2.3,1.1),(.3,2.4,-.8,.8,3.6,1.1)],u+6,1.1,1)
    boom(t)
    COL['RUINA'].hide_render=t<=.12
    if t>.12:T.root.location.z=-60
    look((-15,-13,3.4),(1.5,0,3.2),30,9,.28*math.exp(-max(0,t)*2)*(t>0),int(u*24))
@shot(ST+['T'],'studio',False)
def h_ten(u,p,d):
    T.pose(e=4)
    for i,o in enumerate(T.pr):o.scale=(1+1.5*ease((u*9-i)*1.5)*(1 if u*9-i<1 else .55),)*3
    cm(p,(-.6,-4.6,5.7),(2.2,0,3.75),(1.2,-4.4,5.4),(2.4,0,3.75),32,8);tag(0,'10 SAFETY VALVES',(2.34,-1.1,3.85),(0,0,.75),1.1,clamp(u*3))
    if u>d*.55:tag(1,'OPENED: 0',(3.38,-1.1,3.8),(.2,0,-.55),1.1,clamp((u-d*.55)*4))
@shot(ST+TR_,'studio',True)
def h_blade(u,p,d):T.pose(q=cyc(u,d,.6,3.2),e=2.4);cm(p,(-3.3,-4.4,2.6),(-.7,0,1.8),(-2.5,-3.6,2.0),(-.6,0,1.6),33,6)
@shot(ST+TR_,'studio',True)
def h_force(u,p,d):T.pose(q=cyc(u,d,2.4,4),e=2.4+.2*p);cm(p,(-1.6,-3.6,1.5),(-.6,0,1.5),(-1.1,-3.3,1.9),(-.3,0,2.0),30,5)
@shot(ST+TR_,'studio',True)
def h_wall(u,p,d):T.pose(e=lerp(5.3,1.0,ease(u/d*1.15)),load=0,hop=0);cm(p,(2.0,-9.2,3.2),(3.0,0,2.2),(1.4,-8.4,2.8),(2.5,0,2.2),33,8);tag(0,'?',(T.wall.location.x+.1,-1.0,3.2),(0,0,1.0),1.6,clamp(u*3))
@shot(WA+TR_+['T_near'],'day',True)
def h_cut(u,p,d):
    k=ease((u-.5)/1.6);COL['T_near'].hide_render=k>.98;T.pose(e=3.2,batt=bt(1.2,2.1,-1.12,.33));near_slide(k);cm(p,(-4.5,-10,2.8),(2.6,0,2),(-.3,-6.0,2.3),(1.3,0,2.1),32,6)
def near_slide(k):
    for o in COL['T_near'].objects:o.location.y=-14*k*k;o.location.z=(0 if o.parent==T.root else 0)
def near_reset():
    for o in COL['T_near'].objects:o.location.y=0
# --- 1
def bins(x=0,y=-5.5,lid=0,fall=0,b=None,rz=pi,z=.08,tilt=0):
    HB[0].location=(x,y,z);HB[0].rotation_euler=(tilt,0,rz);HB[1].rotation_euler=(lid,0,0)
    for o,l in BT:o.location=l
    hb.location=b or(0,0,-90);hb.scale=(.3,)*3;hb.rotation_euler=(1.3,.4,.5)
@shot(WA+['BIN','T','T_near','T_cov'],'day',False)
def s_curb(u,p,d):bins();T.pose(x=lerp(-34,-24,p),e=2,hop=.5);cm(p,(3.0,-9.4,1.5),(-1.4,-4.0,1.0),(2.0,-8.6,1.4),(-1.2,-4.2,1.0),32,3.5)
@shot(WA+['BIN'],'day',False)
def s_bin(u,p,d):bins(lid=-1.9*ease(u/.8),b=(.03,-.08,1.0),rz=0);cm(p,(.9,-7.1,2.5),(0,-5.45,.95),(.4,-6.7,2.35),(0,-5.5,.95),36,3);tag(0,'BATTERY',(.05,-5.58,1.1),(-.35,.15,.38),.9,clamp((u-1.4)*3))
@shot(WA+['T','T_near','T_cov'],'day',False)
def s_arrive(u,p,d):T.pose(x=lerp(-9,-2,ease(p*.8+.1)),e=2,hop=.5);cm(p,(11,-7.4,1.9),(3,0,1.8),(9.4,-7.0,1.8),(4,0,1.8),30,6)
@shot(WA+['T','T_near','T_cov'],'day',False)
def s_back(u,p,d):T.pose(e=2,hop=.4);cm(p,(-8.6,-4.4,2.4),(-.5,0,1.9),(-5.6,-1.4,2.1),(-.8,0,1.8),30,5)
@shot(ST+TR_+['T_near'],'studio',True)
def t_open(u,p,d):k=ease((u-.5)/1.5);T.pose(e=3.6,hop=.7);near_slide(k);COL['T_near'].hide_render=k>.98;cm(p,(-6,-9.5,3.6),(2.4,0,2),(.3,-11,3.0),(2.8,0,2),35,9)
@shot(ST+TR_,'studio',True)
def t_bowl(u,p,d):T.pose(e=3.6,hop=.7);cm(p,(-3.2,-4.6,2.3),(-1.0,0,1.5),(-2.8,-4.1,2.1),(-1.0,0,1.4),34,6);tag(0,'HOPPER',(-1.2,-1.1,.75),(-.2,-.2,-.45),1.1,clamp(u*4))
@shot(ST+TR_,'studio',True)
def t_blade(u,p,d):T.pose(q=cyc(u,d,0,1.6),e=3.6,hop=.7);cm(p,(-2.6,-4.2,2.6),(-.8,0,2.3),(-2.2,-3.8,2.4),(-.8,0,2.2),34,6);tag(0,'BLADE',T.P+V((-.3,-1.1,0)),(.55,-.2,-.9),1.1,clamp(u*4))
@shot(ST+TR_,'studio',True)
def t_wall(u,p,d):T.pose(e=3.6+.25*math.sin(u*1.6),hop=.7);cm(p,(3.4,-7.4,2.9),(3.6,0,2.2),(3.8,-5.6,2.6),(3.9,0,2.2),34,6);tag(0,'WALL',(T.wall.location.x+.15,-1.0,3.1),(.7,0,.75),1.1,clamp(u*4))
@shot(WA+['T','T_near','T_cov','BIN','OBRERO'],'day',False)
def s_tip(u,p,d):
    k=ease((u-.7)/(d*.45));a=2.35*k;T.pose(e=2,hop=.35);bins(x=-2.75+.0*k,y=0,rz=-pi/2,z=.06,lid=0)
    r=HB[0];pv=V((-2.32,.1,1.42));loc=V((0,.42,1.12)) # gira sobre su asa
    r.rotation_euler=Euler((-a,0,-pi/2),'XYZ');q_=r.rotation_euler.to_matrix();up=V((-2.40,.1,lerp(1.12,1.55,k)));r.location=up-q_@loc;HB[1].rotation_euler=(-.2-1.7*k,0,0)
    for i,(o,l)in enumerate(BT):
        f=clamp((k-.62-.0*i)/.38-.25*(i%5)/5)
        if f>0:o.location=l+V((0,.1*f,1.25*f))
    hb.location=(0,0,.8+1.1*clamp((k-.6)/.4));pp(WK[0],-3.0,-1.55,-.7,None,(.8+.4*math.sin(u*2),.9));cm(p,(-7.0,-5.2,2.3),(-2.0,0,1.6),(-6.0,-4.6,2.2),(-1.8,0,1.7),34,5)
# --- 2
@shot(ST+TR_,'studio',True)
def c_hopper(u,p,d):T.pose(e=2.6,drop=clamp(u/2.2),hop=1);cm(p,(-3.6,-4.4,3.1),(-1.0,0,1.5),(-2.9,-4.0,2.6),(-1.0,0,1.3),33,6)
@shot(ST+TR_+['BINS'],'studio',True)
def c_six(u,p,d):
    T.pose(e=2.6,hop=1)
    for i,(r,l)in enumerate(SB):
        r.location=(-3.35-(i%3)*.95,-.9+(i//3)*1.1,lerp(3+i*.4,0,ease((u-.12*i)*2.6)))if i<6 else(0,0,-90);r.rotation_euler=(0,0,-pi/2)
    cm(p,(-7.4,-5.6,3.2),(-2.6,0,1.0),(-6.6,-5.4,3.0),(-2.5,0,1.0),33,7);tag(0,'3 CUBIC YARDS = ABOUT 6 BINS',(-4.3,-.2,1.2),(.9,0,1.6),1.1,clamp((u-1)*3))
@shot(ST+TR_,'studio',True)
def c_battfall(u,p,d):t=clamp(u/1.1);T.pose(e=2.6,hop=.55,batt=((lerp(-2.0,-1.25,t),-1.08,lerp(2.9,.98,t*t)+.22*abs(math.sin(pi*clamp((u-1.1)/.4)))*(u>1.1)*(u<1.5)),.36,(u*5 if u<1.4 else 7,1.2,.3)));cm(p,(-2.6,-3.6,1.9),(-1.2,0,1.4),(-2.0,-2.9,1.5),(-1.2,0,1.1),35,4);tag(0,'BATTERY',(-1.25,-1.1,1.0),(.75,0,.75),1,clamp((u-1.6)*4))
@shot(WA+['T','T_near','T_cov','OBRERO'],'day',False)
def c_lever(u,p,d):T.pose(e=2.6,hop=.9);pp(WK[0],-1.75,-1.95,0,None,(.2,1.0-.45*ease((u-.8)*2)));cm(p,(-4.4,-4.2,2.0),(-1.6,-1.3,1.6),(-3.7,-3.8,1.9),(-1.6,-1.2,1.6),36,3.5)
CB=bt(-1.25,.98,-1.08,.36,(7,1.2,.3))
def cc_(u,d,a,txt_,p):
    T.pose(q=a+clamp((u-.55)/(max(.8,d-1.0))),e=2.6+(.3*ease((u-1)/max(1,d-1.4))if a==3 else 0),batt=None);cm(p,(-3.0,-5.0,2.5),(-.7,0,1.9),(-2.8,-4.7,2.4),(-.65,0,1.9),34,7)
for i,(n,tx)in enumerate((('c_m1','1'),('c_m2','2'),('c_m3','3'),('c_m4','4'))):
    def f(u,p,d,i=i,tx=tx):cc_(u,d,i,tx,p);tag(0,['1  OPEN','2  DOWN','3  SWEEP','4  LIFT'][i],(-1.2,-1.2,3.45),(0,0,.42),1.4,clamp(u*5))
    f.__name__=n;shot(ST+TR_,'studio',True)(f)
@shot(ST+TR_,'studio',True)
def c_noteeth(u,p,d):T.pose(q=cyc(u,d,2.1,2.9),e=2.8);cm(p,(-3.2,-2.9,2.1),(-.8,0,1.5),(-2.2,-3.3,1.6),(-.7,0,1.4),30,4)
@shot(ST+TR_,'studio',True)
def c_squeeze(u,p,d):T.pose(q=cyc(u,d,2.9,4),e=2.6+.35*ease(p));cm(p,(-1.4,-4.4,2.6),(.2,0,2.1),(.2,-4.0,2.4),(.7,0,2.2),32,5)
# --- 3
def pump(t):
    FAN.rotation_euler=(t*22,0,0);ang=0
    for o,a in FLW:k=(t*.9+a*2)%1;o.location=(.75+1.4*k,.3-.09,1.3)if a<.5 else(2.15-1.4*k,-.3-.09,.8)
@shot(ST+['BOMBA'],'studio')
def o_pump(u,p,d):pump(u);cm(p,(-2.6,-6.6,2.9),(-.9,0,1.2),(-.6,-5.6,2.4),(-.1,0,1.1),35,6);tag(0,'ENGINE',(-2.6,-.7,1.9),(-.3,0,.75),1.1,clamp((u-1.2)*4));tag(1,'PUMP',(0,-.6,1.6),(.1,0,.8),1.1,clamp((u-.4)*4))
@shot(ST+TR_,'studio',True)
def o_pipe(u,p,d):T.pose(q=cyc(u,d,3,3.9),e=2.6);cm(p,(-1.6,-3.0,3.3),(-.7,-.6,2.7),(-1.0,-2.7,3.2),(-.5,-.5,2.8),33,4);tag(0,'2,500 PSI',(-.62,-1.0,2.75),(-.75,0,.5),1.2,clamp((u-.5)*4))
@shot(ST+['BARRAS'],'studio')
def o_bars(u,p,d):
    a,b_=PSI;h=6.2;a.location=(-1.6,0,0);a.scale=(1,1,max(.001,h/71*ease(u*2)));b_.location=(1.2,0,0);b_.scale=(1,1,max(.001,h*ease((u-d*.35)/(d*.45))));TIRE.location=(-3.2,0,.55);TIRE.rotation_euler=(0,0,.5)
    cm(p,(-1.4,-9,2.0),(-.8,0,1.6),(-.6,-13.2,4.0),(-.3,0,3.0),35,9);tag(0,'CAR TIRE  35 PSI',(-1.6,-.5,.12),(-.5,-.3,1.25),1.1,clamp(u*3));tag(1,'GARBAGE TRUCK  2,500 PSI',(1.2,-.5,b_.scale[2]),(.2,0,.8),1.1,clamp((u-d*.5)*3))
@shot(WA+['T','T_near','T_cov','OBRERO'],'day',False)
def o_roar(u,p,d):j=.012*math.sin(u*70);T.pose(e=3,hop=.8,q=cyc(u,d,1,3.6));T.root.location.z=j;pp(WK[0],-2.0,-2.3,0,None,(.2,.8));fire([(5.9,6.1,-1.0,-.9,3.0,.0)],u,0,0);cm(p,(8.8,-9.4,2.0),(3,0,1.9),(4.6,-9.6,2.0),(2.2,0,1.9),32,7)
@shot(ST+['PISTON'],'studio')
def o_piston(u,p,d):z=.75+1.5*ease((u-.8)/(d-1));PIS.location=(0,0,z);PO_.scale=(1,1,max(.01,z-.6));cm(p,(-5.2,-10.6,4.6),(0,0,2.6),(-2.4,-11.4,4.4),(0,0,3.4),35,8);tag(0,'5-INCH PISTON',(.5,-.9,z),(2.3,0,-.5),1.1,clamp((u-.3)*4));tag(1,'49,000 LB OF PUSH',(0,-1.7,z+3.4),(-1.0,0,1.0),1.2,clamp((u-d*.62)*4))
@shot(ST+['PISTON','COCHES11'],'studio')
def o_cars(u,p,d):
    z=2.25;PIS.location=(0,0,z);PO_.scale=(1,1,z-.6)
    for i,o in enumerate(CS):f=ease((u-.12*i)*3);o.location=(0,0,z+3.43+i*1.3+(1-f)*6)if f>0 else(0,0,-90);o.rotation_euler=(0,0,pi*(i%2)+.05*math.sin(i*2));o.scale=(.85,)*3
    cm(p,(-9,-17,5),(0,0,6),(-9,-43,10),(0,0,9.7),35,14);tag(0,'11 CARS',(1.2,-.8,14),(6,0,1),1.4,clamp((u-1.5)*4))
@shot(ST+TR_,'studio',True)
def o_two(u,p,d):T.pose(q=cyc(u,d,2,4),e=2.6);cm(p,(-4.6,-1.4,2.8),(-.6,0,2.4),(-4.0,-2.0,2.7),(-.5,0,2.4),34,5);tag(0,'x2',(-.5,-.95,2.9),(-.4,.2,.55),1.4,clamp(u*4))
# --- 4
@shot(ST+TR_,'studio',True)
def w_problem(u,p,d):
    T.pose(e=5.45,load=0,hop=0)
    for i,(o,a,rr,yy,rot,uu,k)in enumerate(T.hop[:34]):
        f=ease((u-1.2-.02*i)/2.6);o.location=(lerp(.0+.9*(uu),4.2+.95*uu,f),yy,1.36+(i%4)*.23*(1-.3*f));o.rotation_euler=V(rot)+V((f*3,f*4,0));o.scale=(k,)*3
    cm(p,(1.0,-9.6,3.1),(2.4,0,2.1),(3.0,-9.0,2.9),(3.2,0,2.1),34,8)
@shot(ST+TR_,'studio',True)
def w_ask(u,p,d):T.pose(e=5.45,load=0,hop=0);cm(p,(-3.8,-5.6,2.4),(2,0,2.1),(-3.0,-5.0,2.3),(2.2,0,2.1),28,6)
@shot(ST+TR_,'studio',True)
def w_move(u,p,d):T.pose(e=lerp(5.4,.75,ease(u/d*1.05)),load=0,hop=0);cm(p,(3.0,-8.8,2.9),(3.0,0,2.2),(1.0,-7.6,2.6),(1.4,0,2.2),33,7)
@shot(ST+TR_,'studio',True)
def w_back(u,p,d):T.pose(e=.75,load=0,hop=0);cm(p,(1.6,-8.4,3.2),(1.9,0,2.2),(-.6,-5.6,2.6),(.3,0,2.1),33,6);tag(0,'WALL',(.9,-1.0,3.1),(.5,0,.75),1.1,clamp((u-1.8)*4));tag(1,'BLADE',(-.55,-1.1,2.5),(-.8,0,1.35),1.1,clamp((u-3.2)*4))
def grow(e):return e
@shot(ST+TR_,'studio',True)
def w_first(u,p,d):T.pose(q=cyc(u,d*.8,2,4),e=.95+.2*ease((u-d*.6)/(d*.3)),load=u>d*.72,hop=.45);cm(p,(-1.8,-4.8,2.5),(-.1,0,2.0),(-.8,-4.2,2.3),(.3,0,2.1),33,5)
@shot(ST+TR_+['VALVU'],'studio',True)
def w_valve(u,p,d):VLH.location.z=2.52+.12*ease((u-d*.62)/.25);T.pose(e=1.9);k=.004*math.sin(u*60)*(u<d*.7);T.wall.location.x+=k;cm(p,(3.2,-4.6,2.7),(3.0,0,2.1),(3.8,-4.2,2.5),(3.6,0,2.05),34,4.5);tag(0,'RELIEF VALVE',(5.0,0,2.5),(-.5,0,.75),1.2,clamp((u-.5)*4))
@shot(ST+TR_,'studio',True)
def w_give(u,p,d):T.pose(q=3.9,e=1.9+.45*ease((u-.4)/1.0));cm(p,(1.6,-4.6,2.5),(2.0,0,2.1),(2.0,-4.2,2.4),(2.3,0,2.1),32,5)
@shot(ST+TR_,'studio',True)
def w_retreat(u,p,d):n=6;f=u/d*n;i=int(f);g=f-i;T.pose(q=(g*4)%4,e=1.0+.7*(i+ease((g-.7)/.3)),hop=.8);cm(p,(-.6,-9.8,3.2),(1.8,0,2.1),(1.6,-10.2,3.2),(2.7,0,2.1),34,9)
@shot(WA+TR_,'day',True)
def w_trick(u,p,d):x=lerp(0,14,ease(p));T.pose(x=x,e=lerp(1.2,5.3,p),q=(u*1.3)%4,hop=.7);look((x+1.5+2*p,-11.5,2.9),(x+3,0,2.1),33,9)
@shot(ST+['DENS'],'studio')
def w_dens(u,p,d):
    for o,j,x,y,z in DN:
        s=ease((u-(1.0 if j==0 else d*.38)+.0)*.9-z*.4);o.location=(-1.6 if j==0 else 1.6,0,-90)if s<=0 else((-1.6 if j==0 else 1.6)+x,y,lerp(z+3,z,s))
    CUB[0].location=(0,0,-90);cm(p,(-1.2,-8.2,3.2),(0,0,1.3),(1.0,-7.8,2.9),(0,0,1.35),35,8);tag(0,'LOOSE  250-300 LB',(-1.6,-1,2),(0,0,.75),1.1,clamp((u-.8)*4));tag(1,'CRUSHED  UP TO 900+ LB',(1.6,-1,2),(.2,0,.75),1.1,clamp((u-d*.5)*4))
@shot(WA+TR_,'day',True)
def w_three(u,p,d):T.pose(e=5.35);cm(p,(-7,-9.6,3.0),(2.2,0,2.1),(-2.8,-11,2.8),(3,0,2.1),33,9);tag(0,'UP TO 11 TONS',(3,-1.2,3.5),(-.4,0,1.35),1.4,clamp((u-1.2)*4))
def juice(u,c=(-1.0,-1.0,.72)):
    for i,(o,a,b_,k)in enumerate(JU):
        if i>34:o.location=(0,0,-90);continue
        t=(u*1.1+a)%1;o.location=(c[0]+(b_-.5)*1.1,c[1]+.5*k-.2,c[2]+1.1-1.05*t*t);s=1-.4*t;o.scale=(s*.42,s*.42,s*1.1)
    PUD.location=(c[0]-.05,c[1]+.9,c[2]+.03);PUD.scale=(.62*clamp(u*.6),.95,1)
@shot(ST+TR_+['JUGO'],'studio',True)
def w_juice(u,p,d):T.pose(q=3.35+.3*ease(p),e=2.8,hop=.9);juice(u);cm(p,(-2.6,-3.6,1.7),(-.8,0,1.4),(-2.0,-3.2,1.4),(-.8,0,1.2),34,4)
@shot(WA+['T','T_near','T_cov','JUGO'],'day',False)
def w_smell(u,p,d):x=lerp(1,17,ease(p*.7));T.pose(x=x,e=4,hop=.3);PUD.location=(-1.3,-.2,.014);PUD.scale=(1.3,.5,1);[setattr(o,'location',V((0,0,-90)))for o,*_ in JU];cm(p,(-6.2,-3.8,1.0),(.6,0,.8),(-5.4,-3.2,.9),(1.4,0,.9),32,4)
# --- 5
@shot(ST+TR_,'studio',True)
def b_find(u,p,d):T.pose(e=3.4,batt=bt(1.7,2.15,-1.12,.33));cm(p,(1.2,-7.4,2.6),(1.9,0,2.2),(1.6,-3.0,2.25),(1.7,-1,2.15),36,3);tag(0,'BATTERY',(1.7,-1.2,2.3),(.55,0,.5),1,clamp((u-1.6)*4))
@shot(ST+['PILA'],'studio')
def b_layers(u,p,d):cm(p,(-8.5,-9.5,8.5),(0,0,3.2),(-6.0,-9.2,8.6),(0,0,3.6),36,11);tag(0,'POSITIVE LAYER',(-1.7,-1.55,5.6),(-1.6,0,1.5),1,clamp((u-2.3)*4));tag(1,'NEGATIVE LAYER',(-.9,-1.55,5.4),(3.2,0,2.3),1,clamp((u-3.6)*4))
@shot(ST+['CAPAS'],'studio')
def b_film(u,p,d):sparks(0,0);layers(0);O((0,0,3));cm(p,(-7,-8,5.4),(0,0,2.9),(-5.4,-8.2,4.7),(0,0,3.0),36,9);tag(0,'PLASTIC FILM',(-2.6,-2.4,3.0),(-.3,-.4,-1.35),1.1,clamp((u-.4)*4))
def O(v):
    for o,_,_ in LAY:o.location=v
@shot(ST+['CAPAS'],'studio')
def b_tear(u,p,d):layers(1.15*ease((u-d*.45)/(d*.4)));O((0,0,3));sparks(u,clamp((u-d*.82)*3),(.4,-.2,2.9));cm(p,(-4.2,-7.6,4.4),(.2,0,2.9),(-2.4,-6.2,4.0),(.3,0,2.9),36,7)
@shot(ST+['CAPAS','FX'],'studio')
def b_heat(u,p,d):layers(1.15);O((0,0,3));sparks(u+1,1.2,(.4,-.2,2.8));flash.location=(.4,-1.2,3.6);flash.data.energy=260+140*math.sin(u*31)*math.sin(u*17);cm(p,(-1.8,-5.6,4.2),(.3,0,2.9),(-1.2,-4.8,3.9),(.3,0,2.9),36,5)
@shot(ST+['PILA','FX'],'studio')
def b_run(u,p,d):k=ease(p*1.3);fire([(-1.4,1.4,-1.4,1.0,4.6,1.5*k+.15)],u,.3+k,.35*k,h=3.6);flash.location=(-1.5,-3.6,5.5);flash.data.energy=2200*k*(1+.2*math.sin(u*23));cm(p,(-6.0,-9.4,8.2),(0,0,3.8),(-5.2,-8.8,6.6),(0,0,4.4),34,10);tag(0,'THERMAL RUNAWAY',(.4,-.6,5.4),(3.4,0,1.2),1.1,clamp((u-d*.55)*4))
@shot(ST+['SOLA'],'studio')
def b_dead(u,p,d):HB2.location=(0,0,.29);HB2.scale=(1,)*3;HB2.rotation_euler=(pi/2,0,1.0+.15*p);cm(p,(-1.2,-2.7,1.15),(0,0,.3),(-.6,-2.3,.9),(0,0,.3),40,2.5)
@shot(ST+TR_,'studio',True)
def b_paper(u,p,d):T.pose(e=3.4,batt=bt(1.7,2.15,-1.12,.33));cm(p,(1.7,-2.4,2.2),(1.7,-1,2.15),(2.1,-5.2,2.4),(1.9,0,2.15),34,3.5)
@shot(['VERT','L_day','FX'],'dusk')
def b_count(u,p,d):fire([(-14+i*4.4,-13+i*4.4,7+(i*2.7)%4,8+(i*2.7)%4,.8+(i*.9)%1.2,clamp(u*2.2-i*.5))for i in range(8)],u,1,.9);cm(p,(-10,-8,3.6),(-2,9,1.6),(-2,-10,4.4),(1,9,1.6),30,9);tag(0,'966 FIRES',(-2,8,1.8),(0,0,3.2),1.4,clamp((u-1.2)*4))
@shot(WA+['T','T_near','T_cov','FX'],'dusk',False)
def b_truck(u,p,d):T.pose(e=3,hop=.8);fire([(-1.9,-.7,-.9,.9,1.6,.9)],u+2,.9,.8);cm(p,(-9,-5.8,1.9),(0,0,2),(-7.4,-4.6,1.8),(0,0,2.1),32,5);tag(0,'312 OF 966 FIRES',(-.6,-1.1,3.5),(1.6,0,.95),1.3,clamp((u-.6)*4))
# --- 6
@shot(WA+['T','T_near','T_cov','OBRERO'],'dusk',False)
def a_est(u,p,d):T.pose(x=-4+2*ease(p),e=3.4,hop=.6);pp(WK[0],-6.0+2*ease(p),-2.3,-1.57,u*5);cm(p,(-24,-19,13),(0,0,1),(-17,-15,9),(0,0,1.4),30,14)
@shot(WA+['T','T_near','T_cov','FX','OBRERO'],'dusk',False)
def a_smoke(u,p,d):T.pose(e=3.4,hop=.6);fire([(-1.8,-.7,-.8,.8,1.5,.15+.35*p)],u+4,.3+.4*p,.25+.6*p);pp(WK[0],lerp(5.4,-2.6,ease(p*1.1)),-2.9,pi/2 if p<.85 else -.9,u*8 if p<.88 else None,None if p<.88 else(1.2,.3));cm(p,(-7.4,-6.6,1.8),(.6,-.6,1.7),(-6.8,-5.6,1.8),(-.4,-.4,1.8),32,5)
@shot(ST+TR_+['FX'],'studio',True)
def a_crush(u,p,d):T.pose(q=cyc(u,d*.85,1,4),e=3.2+.2*ease((u-d*.7)));fire([(.1,1.7,-1.15,-.3,1.5,.35+.65*p),(-1.6,-.6,-1.15,-.3,.9,max(0,1-1.35*p))],u,1,.0,h=1.2);flash.location=(.3,-1.5,2);flash.data.energy=90;cm(p,(-3.0,-5.6,2.6),(-.1,0,1.9),(-2.0,-5.0,2.3),(.2,0,1.9),33,6)
@shot(ST+TR_+['FX'],'studio',True)
def a_spread(u,p,d):T.pose(q=3.6,e=3.4,hop=.9);fire([(-1.2,-.1,-1.05,.2,1.15,.8),(.1,lerp(1.0,3.2,p),-1.1,-.2,1.5,.5+.6*p),(.2,lerp(.8,3.0,p),-1.0,.2,2.6,.9*p)],u,.8+.3*p,.6*p,h=1.4);flash.location=(.8,-1.8,2.4);flash.data.energy=140+140*p;cm(p,(-2.6,-5.0,2.0),(-.1,0,1.7),(-.8,-6.4,2.5),(1.1,0,2.1),33,6)
@shot(WA+['T','T_near','T_cov','FX','CARTERO'],'dusk',False)
def a_mail(u,p,d):T.pose(x=22,e=3.4,hop=.6);fire([(20.2,21.4,-.8,.8,2,.9),(22.3,24,-.8,.8,3.5,.6)],u+4,.8,1);pp(MC,lerp(-1.5,1.6,p),-6.4,-pi/2+.2,u*7 if p>.35 else None,None if p>.35 else(.1,2.2));cm(p,(-4.6,-8.8,1.7),(4,-4.6,1.7),(-3.6,-8.6,1.7),(5,-4.4,1.9),34,4)
@shot(['COLE','L_day','CARTERO','NINOS'],'dusk')
def a_school(u,p,d):
    pp(MC,lerp(-9,-2.8,p),-11.5,-pi/2+.3,u*9)
    for i,k in enumerate(KD):x=-1.8+(i%6)*1.15;y=-8.4-(i//6)*1.3;pp(k,x+.2*math.sin(i*3),y,pi*.62+.3*math.sin(i),None if i%3 else u*3,(.1,.1 if i%4 else 1.8+.3*math.sin(u*7)))
    cm(p,(-7,-20.5,3.0),(-1,-7,2.6),(-5.4,-19.5,2.8),(0,-7,2.8),30,7)
FA=[(-1.9,-.6,-.9,.9,2.1,1),(.3,2.4,-.8,.8,3.6,.7)]
@shot(WA+['T','T_near','T_cov','FX','EMER'],'dusk',False)
def a_fire(u,p,d):
    T.pose(e=3.4,hop=.6);fire(FA,u+4,1,1);FE.location=(lerp(-34,-17,ease(p*1.25)),0,0);pc.location=(-14,3.3,0);emer(u)
    for i,P in enumerate(FF):pp(P,-90,0)
    cm(p,(-7.4,-8.6,2.0),(-15,0,1.8),(-25,-8.5,3.8),(-6,0,2),30,8)
def emer(u):PLB.location=(pc.location.x-.2,pc.location.y-.3,1.62);PLB.scale=(1,1,1+.8*(int(u*7)%2));lampb.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=22 if int(u*7)%2 else 2;lampr.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=4
def crew(u,mode=0):
    for i,P in enumerate(FF):pp(P,-7.6-(i%2)*1.6,-1.9+i*1.15,-pi/2,None,[(1.2,1.2),(1.0,1.2),(.2,.2),(.2,1.9)][i])
    for i,P in enumerate(PO):pp(P,-10.5-i*1.2,-3.0+.3*i,-pi/2,None,(.1,.1+.9*i))
@shot(WA+['T','T_near','T_cov','FX','EMER'],'dusk',False)
def a_plan(u,p,d):T.pose(e=3.4,hop=.6);fire(FA,u+7,1,1);FE.location=(-17,0,0);emer(u);crew(u);FF[1][1][1].rotation_euler=(1.5,0,0);cm(p,(-12.4,-3.8,2.4),(-2,0,2.2),(-11.6,-3.2,2.3),(-1,0,2.3),34,5)
@shot(ST+TR_,'studio',True)
def a_eject(u,p,d):k=ease((u-d*.42)/(d*.14));e=lerp(3.6,.35,clamp((u-d*.56)/(d*.42)));T.pose(tail=k,e=e,hop=0,fallv=1.0);cm(p,(-4.6,-9.6,3.4),(1.4,0,2),(-6.4,-10,3.4),(.4,0,1.9),32,9);tag(0,'WALL',(T.wall.location.x+.2,-1.0,3.2),(.5,0,.7),1.1,clamp((u-d*.55)*4))
@shot(WA+['T','T_near','T_cov','FX','EMER'],'dusk',False)
def a_stuck(u,p,d):T.pose(e=3.4,hop=.6,tail=.03*abs(math.sin(u*9))*(u<1.6));fire(FA,u+9,1.05,1);FE.location=(-17,0,0);emer(u);crew(u);cm(p,(-6.6,-5.2,1.8),(-.6,0,2.2),(-5.8,-4.7,1.8),(-.5,0,2.3),34,5)
@shot(ST+TR_+['FX'],'studio',True)
def a_line(u,p,d):T.pose(e=3.4,q=0,hop=.6);fire([(-1.3,-.4,-1.05,-.4,1.9,.9),(.2,2.6,-1.1,-.2,1.6,.9)],u,1,.5,h=1.5);flash.location=(-.6,-1.9,2.4);flash.data.energy=170;cm(p,(-2.6,-3.6,2.9),(-.6,-.4,2.6),(-1.9,-3.1,2.9),(-.5,-.5,2.7),34,4);tag(0,'HYDRAULIC LINE',(-.5,-1.0,2.9),(-.9,0,.75),1.1,clamp((u-.4)*4));tag(1,'SAFETY SENSOR',(-.05,-1.15,3.42),(1.0,0,.6),1.1,clamp((u-d*.55)*4))
@shot(WA+['T','T_near','FX'],'dusk',False)
def a_roof(u,p,d):T.pose(e=3.4,hop=.6);fire([(-1.9,-.6,-.9,.9,2.3,1),(.1,.6,-.8,.8,3.5,.7)],u+9,1,.9);cm(p,(-6.8,-6.4,2.2),(.4,0,2.6),(-1.6,-5.2,6.0),(2.2,0,3.7),32,6)
@shot(ST+['T'],'studio',True)
def a_tanks(u,p,d):T.pose(e=3.4,hop=.6);cm(p,(6.2,-5.8,5.6),(2.4,0,3.6),(3.0,-4.6,5.2),(2.4,0,3.7),33,7);tag(0,'5 GAS TANKS',(2.34,-.6,4.0),(0,0,.9),1.2,clamp((u-.8)*4))
@shot(ST+['T','FX'],'studio',True)
def a_psi(u,p,d):T.pose(e=3.4,hop=.6);fire([(.2,2.9,-1.0,.0,2.7,1)],u,.9,0,h=.9);flash.location=(1.5,-1.9,3.0);flash.data.energy=180;cm(p,(-.4,-3.8,4.6),(1.9,-.3,3.7),(.4,-3.4,4.4),(2.2,-.3,3.75),34,5);tag(0,'UP TO 3,600 PSI',(1.82,-.9,3.95),(.5,0,.7),1.3,clamp((u-.5)*4))
def valve(k,u,gasn=0):
    PLUG.location=(0,0,lerp(.95,.45,k));PLUG.scale=(1,1,max(.02,1-.95*k))
    for o,a,b_,c in GAS:
        t=(u*1.6+a)%1
        if b_>gasn:o.location=(0,0,-90);continue
        o.location=(.0+(c-.5)*.4,-.12+(b_-.5)*.2,.5+1.4*t/.45)if t<.45 else(.0+4.2*(t-.45)/.55,(c-.5)*(.2+.7*(t-.45)),1.9+(b_-.5)*(.2+.9*(t-.45)));o.scale=(1.3,)*3
@shot(ST+['VALV'],'studio')
def a_prd(u,p,d):k=ease((u-d*.62)/(d*.16));valve(k,u,.95*k);cm(p,(-3.6,-5.2,3.0),(.2,0,1.0),(-1.9,-4.8,2.3),(.5,0,1.1),36,6);tag(0,'MELTS AROUND 212-220 F',(0,-.4,1.0),(-1.0,-.2,-1.0),1.05,clamp((u-1.6)*4)*(k<.9));tag(1,'GAS OUT',(1.8,0,1.9),(.3,0,.75),1.1,clamp((u-d*.8)*4))
@shot(WA+['T','T_near','T_cov','FX'],'dusk',False)
def a_jet(u,p,d):
    T.pose(e=3.4,hop=.6);fire([(-1.9,-.6,-.9,.9,2.1,.9)],u+3,.9,.8);
    for i,(o,a,b_,c,dd,m)in enumerate(FL[60:]):
        t=(u*2.6+a)%1;o.location=(2.3+(c-.5)*(.2+1.6*t),(dd-.5)*(.2+1.6*t),4.1+7.5*t);s=(.5+1.5*t)*(1-t)**.5*clamp(u*2);o.scale=(max(.001,s*.8),max(.001,s*.8),max(.001,s*1.7));o.rotation_euler=(0,0,i)
    cm(p,(-10,-12,2.0),(1.4,0,4.6),(-9,-11,1.9),(1.6,0,5.2),28,8);tag(0,'WHAT SHOULD HAVE HAPPENED',(2.3,0,4.2),(5.2,0,2.6),1.05,clamp(u*3))
@shot(WA+['T','T_near','T_cov','FX','EMER'],'dusk',False)
def a_hose(u,p,d):T.pose(e=3.4,hop=.6);fire(FA,u+12,1.05,1);FE.location=(-17,0,0);emer(u);crew(u);hose((-6.9,-1.6,1.1),(-1.4,0,2.1),u);cm(p,(-10.8,-6.6,2.1),(-2.8,0,2.0),(-9.6,-6.2,2.0),(-2.2,0,2.1),33,6)
@shot(WA+['T','T_near','FX','EMER'],'dusk',False)
def a_listen(u,p,d):T.pose(e=3.4,hop=.6);fire(FA,u+15,1.05,1);emer(u);crew(u);cm(p,(-.6,-3.4,4.9),(1.7,-1.0,3.8),(.4,-2.7,4.4),(1.5,-1.1,3.8),36,3);tag(0,'STILL CLOSED',(1.3,-1.15,3.85),(-.3,0,.6),1,clamp((u-.7)*4))
@shot(WA+['T','T_near','T_cov','FX','EMER'],'dusk',False)
def a_never(u,p,d):T.pose(e=3.4,hop=.6);fire(FA,u+18,1.15,1);emer(u);crew(u);look((-11.4,-1.6,1.75),(-1,0,2.6),42-4*p,3)
@shot(WA+['T','T_near','T_cov','FX','EMER'],'dusk',False)
def a_boom(u,p,d):
    t=u-.5;T.pose(e=3.4,hop=.6);FE.location=(-17,0,0);emer(u);crew(u)
    if t<.12:fire(FA,u+20,1.2,1)
    else:T.root.location.z=-60;COL['RUINA'].hide_render=False
    boom(t);look((-24,-15,4.2),(0,0,3.6),30,10,.32*math.exp(-max(0,t)*2)*(t>0),int(u*24))
@shot(WA+['FX','RUINA'],'dusk',False)
def a_boom2(u,p,d):T.pose();T.root.location.z=-60;boom(.12+u*.55);look((-20+2*p,-32,19),(0,2,4),30,14,.1*math.exp(-u*2),int(u*24))
@shot(WA+['RUINA','FX','EMER'],'dusk')
def a_after(u,p,d):FE.location=(-17,0,0);emer(u);[pp(P,-90,0)for P in FF+PO];fire([(-.5,3.2,-.9,.9,1.1,.55)],u+4,.55,.9,h=1.0);cm(p,(-9.4,-9.6,2.6),(1.5,0,1.4),(-8.0,-10.2,2.5),(1.6,0,1.5),32,7)
@shot(WA+['FX','RESTO','RUINA'],'dusk')
def a_debris(u,p,d):fire([(0,3,-.9,.9,1,.5)],u,.4,.8);cm(p,(26,-6,1.0),(8,1,.9),(24,-6,1.1),(8,1,1.0),32,4)
@shot(WA+['TANQUE'],'dusk')
def a_garage(u,p,d):
    t=clamp((u-.4)/.42);TKG.location=V((22.4,2,5.5)).lerp(V((22.4,12.25,3.35)),t);TKG.rotation_euler=(0,0,pi/2);HOLE.location=(22.4,12.58,3.35)if t>=.85 else(0,0,-90)
    look((17.2,2.6,2.0),(22.4,12.8,2.2),34-3*p,6,.12*math.exp(-max(0,u-.8)*4)*(u>.8),int(u*24))
@shot(WA+['EMER','RUINA','FX'],'dusk')
def a_resp(u,p,d):
    FE.location=(-17,0,0);emer(u);fire([(-.5,3.2,-.9,.9,1.1,.4)],u+4,.4,.7)
    pp(PO[0],-9.9,-2.6,-1.9,None,(.1,.1));PO[0][0].location.z=-.32;PO[0][1][2].rotation_euler=(1.4,0,0);PO[0][1][3].rotation_euler=(1.4,0,0);pp(PO[1],-11.4,-1.2,-.6,None,(.4,.2));pp(FF[0],-9.0,-2.3,2.0,None,(1.0,1.0));pp(FF[1],-10.6,-3.6,-.3,None,(.9,.9));pp(FF[2],-7,1.6,-1.6,None,(.1,.1));pp(FF[3],-6,2.6,-1.6,None,(.1,.1))
    cm(p,(-13.4,-7.4,2.1),(-9.0,-1.6,1.1),(-12.6,-6.9,2.0),(-8.8,-1.4,1.1),34,4.5)
@shot(ST+['VALV','FX'],'studio')
def a_water(u,p,d):
    valve(0,u,0);hose((-4.5,-2.0,2.4),(-.1,-.3,1.7),u,240);cm(p,(-3.6,-5.8,3.0),(0,0,1.0),(-2.4,-5.2,2.6),(0,0,1.0),36,6);tag(0,'COOLED = STAYS SHUT',(0,-.4,1.0),(1.9,-.2,.9),1.1,clamp((u-1.4)*4)*(u<d*.5));tag(1,'WHY ALL 10 FAILED: UNKNOWN',(0,-.4,1.0),(1.7,-.2,.9),1.1,clamp((u-d*.62)*4))
@shot(ST+['SOLA'],'studio')
def a_batt(u,p,d):b_dead(u,p,d);tag(0,'"WE CAN\'T PROVE IT"',(0,-.2,.55),(.0,0,.62),1.0,clamp((u-1.1)*4)*(u<d*.55))
# --- 7
@shot(WA+['T','T_near','T_cov','FX','OBRERO'],'day',False)
def z_rules(u,p,d):x=lerp(-14,0,ease(u/(d*.6)));T.pose(x=x,e=3,hop=.7,tail=ease((u-d*.72)/1.2),fallv=1);fire([(x-1.8,x-.7,-.8,.8,1.7,.3)],u,.3*(u<d*.75),.7);pp(WK[0],-90,0);cm(p,(8,-15,6.5),(-2,0,1.5),(2,-14,5.0),(0,0,1.6),31,10);tag(0,'NEW RULE: DUMP IT',(x,0,3.6),(1.2,0,1.6),1.2,clamp((u-d*.62)*4))
@shot(WA+['T','T_near','T_cov','FX','DRON'],'day',False)
def z_drone(u,p,d):T.pose(e=3.4,hop=.6);fire(FA,u+3,1,1);DRN.location=(lerp(-12,-6,ease(p)),-3+.2*math.sin(u*2),5.2+.15*math.sin(u*3));DRN.rotation_euler=(.05*math.sin(u*3),.12,u*.1);DRN.scale=(1.5,)*3;l=DRN.location;cm(p,(-17,-7,5.6),(-6,-1,4.2),(-11,-7,6.2),(-2,0,3.8),32,5);tag(0,'DRONE LISTENS FOR GAS',l,(-.4,0,1.1),1.1,clamp((u-1)*4)*(u<d*.75))
@shot(WA+['CARTERO','T','T_near','T_cov','FX'],'day',False)
def z_mail(u,p,d):T.pose(x=30,e=3,hop=.6);fire([(28.2,29.4,-.8,.8,1.8,.2)],u+3,.2,1);pp(MC,lerp(-3.4,-1.0,clamp(p*1.6)),-6.4,-pi/2+.1,u*5 if p<.62 else None,None if p<.62 else(.1,.2));cm(p,(3.2,-9.6,1.7),(-1.5,-6,1.45),(-5.2,-8.6,1.9),(6,-3.5,1.7),34,4)
@shot(WA+['T','T_near','T_cov','FX'],'day',False)
def z_est(u,p,d):T.pose(e=3.4,hop=.6);fire([(-1.8,-.7,-.8,.8,1.7,.55)],u+5,.5,1);cm(p,(-15,-13,8),(0,0,1.6),(-10,-9.5,4),(0,0,1.9),30,9)
@shot(['COLE','L_day','NINOS','CARTERO'],'day')
def z_kids(u,p,d):
    pp(MC,-5.0,-12.2,-1.2,None,(.4,2.0+.4*math.sin(u*8)))
    for i,k in enumerate(KD):
        x0=-4+(i%6)*1.9;y0=-17+(i//6)*2;f=ease((u-d*.42)/(d*.6));x=lerp(x0,(i%4-1.5)*.5,f);y=lerp(y0,-6.8-(i%3)*.5,f);pp(k,x,y,(0 if f>0 else math.sin(i+u*1.5)*2),u*9+i,None if f>0 else(1.5+math.sin(u*6+i),1.5))
    cm(p,(-8,-25,4.2),(0,-11,1.4),(-6,-23,3.8),(0,-9,1.8),32,8)
@shot(WA+TR_+['FX'],'day',True)
def z_up(u,p,d):T.pose(tail=ease(u/(d*.9)),e=3.6,hop=.0);fire([(.1,1.2,-1,.3,1.6,.45)],u,.45,.7,h=1.1);cm(p,(-6.0,-9,2.6),(.6,0,2.2),(-6.6,-9,2.7),(.3,0,2.2),32,8)
def pushx(u,d):return lerp(3.6,.35,clamp(u/d))
@shot(WA+TR_+['FX'],'day',True)
def z_push(u,p,d):T.pose(tail=1,e=pushx(u,d*1.05),hop=0,fallv=1.1);fire([(-2.0,-.6,-1,.6,.9,.4)],u,.35,.3,h=1);cm(p,(-6.6,-9,2.7),(.3,0,2.1),(-5.4,-8.6,2.4),(.2,0,1.9),32,8);tag(0,'WALL',(T.wall.location.x+.2,-1.0,3.2),(.6,0,.7),1.1,clamp(u*4))
@shot(WA+['T','T_near','T_cov','FX'],'day',False)
def z_load(u,p,d):T.pose(tail=1,e=.35,hop=0,fallv=1.1,x=0);fire([(-4.2,-2.0,-1.7,-.5,.35,.6)],u+5,.12,.75,h=.8);cm(p,(-9.2,-5.0,2.0),(-1.2,0,1.4),(-8.6,-5.6,2.2),(-1.2,0,1.5),33,6)
@shot(WA+['T','T_near','T_cov','FX','EMER'],'day',False)
def z_out(u,p,d):
    T.pose(tail=1,e=.35,hop=0,fallv=1.1,x=2.5);fire([(-3.2,-.8,-1.7,-.4,.35,.6)],u+5,0,.8-.6*p);FE.location=(-17,0,0);emer(u);crew(u);hose((-6.9,-1.6,1.1),(-.6,0,1.0),u);T.root.location.x=0
    cm(p,(-13.5,-7.4,2.8),(-2,0,1.4),(-12,-7.6,2.7),(-2,0,1.5),32,7)
@shot(ST+['SOLA'],'studio')
def z_cause(u,p,d):HB2.location=(0,0,.62);HB2.scale=(1,)*3;HB2.rotation_euler=(.1,.35,2.6+u*.6);cm(p,(-.4,-3.0,1.1),(0,0,.6),(.3,-2.6,.95),(0,0,.6),40,2.6)
# --- 8
@shot(['VERT','L_day','T','T_near','T_cov'],'day',False)
def l_dump(u,p,d):T.pose(x=0,tail=ease((u-.5)/1.8),e=lerp(5.2,.35,clamp((u-2.0)/(d-2.4))),hop=0,fallv=1.3);cm(p,(-11,-9,4.2),(0,0,2),(-13,-8,4.4),(-1,0,1.8),31,9)
@shot(['VERT','L_day','CAMA','COMPAC'],'day')
def l_comp(u,p,d):
    x=lerp(-7,3,p);CMP.location=(x,0,.3+.05*math.sin(u*6));CMP.rotation_euler=(0,.015*math.sin(u*5),0)
    for w in CW:w.rotation_euler=(0,x/1.05,0)
    cm(p,(10,-8,2.0),(0,0,1.9),(10.5,-6.4,1.7),(3,0,2.0),31,6);tag(0,'60 TONS',(x+.8,0,4.7),(.4,0,1.0),1.3,clamp((u-.4)*4))
@shot(['VERT','L_day','CAMA','SUELO'],'dusk')
def l_soil(u,p,d):SOIL.location=(-15*1.0+lerp(-14,15,ease(p*1.2)),0,.72);cm(p,(-8,-9,4.0),(0,1,.4),(-5,-9.6,3.6),(1,1,.5),31,8);tag(0,'6 INCHES OF SOIL',(min(SOIL.location.x+13,1.5),-1,.8),(0,0,1.6),1.1,clamp((u-.8)*4))
@shot(ST+TR_,'studio',True)
def l_reset(u,p,d):T.pose(e=.75,load=0,hop=0);cm(p,(3.6,-10.2,3.3),(2.6,0,2.1),(0,-6.4,2.7),(.7,0,2.1),33,8)
@shot(WA+['T','T_near','T_cov','FX'],'night',False)
def l_night(u,p,d):
    T.pose(x=lerp(-14,1,ease(p*1.1)),e=2.2,hop=.5);x=T.root.location.x;flash.location=(x+10.5,0,1.6);flash.data.energy=900;cm(p,(12,-9.5,3.4),(-3,1,2),(11,-10,3.6),(3,1,2),30,7)
@shot(ST+['CAJA'],'studio')
def l_tape(u,p,d):BXV(0);TB.location=(0,0,.62);TB.scale=(1,)*3;k=ease((u-.9*d/2)/.7);TB.rotation_euler=(.25,.2,u*.5);TAPE.rotation_euler=TB.rotation_euler;TAPE.location=TB.location;s=lerp(1.9,1,k);TAPE.scale=(s,s,1)if k>0 else(.001,)*3;cm(p,(-.6,-3.0,1.3),(0,0,.62),(.2,-2.5,1.1),(0,0,.62),40,2.8)
def BXV(z):D.objects['caja'].location=(0,0,z if z else -90)
@shot(ST+['CAJA'],'studio')
def l_box(u,p,d):D.objects['caja'].location=(0,0,0);t=ease(u/(d*.6));TB.scale=TAPE.scale=(.42,)*3;TB.location=V((-1.5,-1.7,2.2)).lerp(V((0,-.35,1.55)),t);TB.rotation_euler=(1.4*t,.3,.4);TAPE.rotation_euler=TB.rotation_euler;TAPE.location=TB.location;(t>.97)and(setattr(TB,'location',V((0,0,-90))),setattr(TAPE,'location',V((0,0,-90))));cm(p,(-2.6,-4.8,2.3),(0,0,1.2),(-1.8,-4.4,2.0),(0,0,1.2),36,5)
@shot(WA+['BIN','T','T_near','T_cov'],'day',False)
def l_end(u,p,d):bins(x=-3.2);T.pose(x=lerp(3,17,ease(p*.9)),e=1.5,hop=.3);cm(p,(-7.2,-10.5,1.9),(1,0,1.5),(-9.0,-12.5,3.4),(4,0,2.2),31,7);tag(0,'11 MINUTES',(T.root.location.x+3,0,4),(0,0,1.6),1.3,clamp((u-2.6)*4)*clamp((6.2-u)*4))
# restos por la calle y tanque del garaje
for i in range(60):o=inst(q.choice(dm[:4]),'RESTO',None,(q.uniform(-4,24),q.uniform(-5,8),.1));o.rotation_euler=(q.uniform(-.2,.2),q.uniform(-.2,.2),q.uniform(0,6))
o=inst(tk,'RESTO',None,(19.4,-1.6,.22));o.rotation_euler=(0,0,.7);o.scale=(1.2,)*3
TKG=inst(tk,'TANQUE');HOLE=B().cyl(.52,.08,(0,0,0),blk,(pi/2,0,0),9).obj('hole','TANQUE')
