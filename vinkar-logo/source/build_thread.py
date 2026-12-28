"""Thread logo: विnkar written in twisted yarn, looped over one crochet hook (the headline).
Needs: pip install fonttools uharfbuzz skia-pathops"""
import pathops
from build import *
from build_marathi import P,D
from build_line import out,move,ball
CHERRY,LILAC,GRAPE,BUTTER,PINK,MIST='#C9134F','#B98CFF','#8450DB','#FFF0A3','#FFBFDD','#FCF4FF'
H=15.5; GAP=6; SY=200; ST=24                 # yarn half-width, clearance, stick centre / thickness
OX,K,SH,BASE=500,1.12,.13,500
def sh(dx,*q): return T(*[(x+dx,y) for x,y in q])
def T(*q): return [(OX+(x+y*SH)*K,BASE-y*K) for x,y in q]
def union(ps):
    r=pathops.Path()
    for p in ps: r=pathops.op(r,p,pathops.PathOp.UNION)
    return r
def fat(ctrl,a=0,b=1,extra=GAP,cap=pathops.LineCap.BUTT_CAP):
    at,L=warp(bez(ctrl,60)); n=max(4,int(L*(b-a)/5)); q=[at(L*(a+(b-a)*i/n),0) for i in range(n+1)]
    p=P('M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in q)); p.stroke(2*(H+extra),cap,pathops.LineJoin.ROUND_JOIN,4); p.convertConicsToQuads(); return p
def yarn(ctrl,pitch=27,lean=27,cut=4):
    """two-ply twist: returns (plies, highlights), trimmed to a round-ended strand"""
    at,L=warp(bez(ctrl,90)); n=round(L/pitch); p=L/n; w=p-cut
    R=rounded([(0,-H-.5),(w,-H-.5),(w+lean,H+.5),(lean,H+.5)],[11,15,11,15],8); q=[]
    for a,b in zip(R,R[1:]+R[:1]):
        m=max(1,int(math.dist(a,b)/3)); q+=[(a[0]+(b[0]-a[0])*j/m,a[1]+(b[1]-a[1])*j/m) for j in range(m)]
    ax,ay=lean*.36,H*.72; l=math.hypot(ax,ay); hi=[]      # highlight: thin lens along each ply
    for j in range(24):
        t=2*math.pi*j/24; u,v=math.cos(t)*l*.62,math.sin(t)*2.1
        hi.append((w*.42+lean*.36+(ax*u-ay*v)/l,-H*.28+(ay*u+ax*v)/l))
    band=fat(ctrl,extra=0,cap=pathops.LineCap.ROUND_CAP); A=[];B=[]
    poly=lambda q,i:P('M'+'L'.join('%.2f %.2f'%at(i*p+x-lean/2,o) for x,o in q)+'Z')
    for i in range(-2,n+2):
        A.append(pathops.op(poly(q,i),band,pathops.PathOp.INTERSECTION)); B.append(pathops.op(poly(hi,i),band,pathops.PathOp.INTERSECTION))
    return union(A),union(B),band
def tidy(p,least=75):          # drop slivers left over at crossings
    r=pathops.Path()
    for c in p.contours:
        if abs(c.area)>=least: c.draw(r.getPen())
    return r
MAIN=[(48,BASE+4),(48,400),(48,300),(48,SY),(48,104),(104,58),(186,58),(270,58),(340,112),(340,SY),(340,290),(340,370),(340,430),(340,512),(398,530)]\
     +T((-46,40),(-22,96),(2,168),(20,168),(38,168),(33,130),(32,108),(32,70),(31,35),(30,-3))
BOWL=[(340,318),(304,276),(268,262),(232,262),(172,262),(130,304),(130,356),(130,412),(172,452),(230,452),(278,452),(314,428),(340,388)]
HUMP=T((31,78),(46,136),(82,172),(114,172),(146,172),(150,140),(149,110),(148,80),(142,58),(143,36),(145,2),(170,-4),(192,12),(218,32),(240,58),(262,96))
KSTEM=T((334,268),(338,292),(342,306),(341,322),(338,364),(296,374),(278,342),(264,314),(266,276),(265,236),(263,150),(262,90),(261,-3))   # one stitch over the hook
KARM=T((262,62),(284,126),(326,174),(358,168),(392,161),(380,110),(344,98),(324,92),(302,90),(284,92))
KLEG=T((312,92),(346,90),(342,58),(352,34),(362,4),(382,-4),(404,8),(424,19),(440,34),(454,54))
AOVAL=sh(34,(556,140),(536,168),(506,174),(482,166),(432,148),(414,72),(432,28),(448,-10),(488,-6),(512,20),(530,40),(544,62),(556,92))
ADOWN=sh(34,(561,172),(557,112),(547,66),(548,36),(550,2),(570,-4),(590,8),(622,28),(642,90),(658,138),(668,170),(690,178),(691,148),(692,110),(688,50),(687,-3))
RARM=sh(34,(689,74),(704,132),(734,172),(772,170),(812,168),(806,128),(842,124),(886,120),(896,190),(896,232),(896,264),(896,284),(897,300))
TH=RARM[-1][0]                 # the yarn is caught by the hook here
BC=(T((632,0))[0][0]+30,SY-30); BR=80
def stick(e=None,x=0):
    if e is None: e=TH+10
    a,b=SY-ST/2,SY+ST/2          # e: where the throat starts
    return P(f'M{x-28} {a+3}C{x-46} {a+3} {x-46} {b-3} {x-28} {b-3}L{x+20} {b}L{e+92} {b}C{e+128} {b} {e+146} {b-8} {e+146} {b-20}C{e+146} {a-14} {e+112} {a-32} {e+88} {a-34}'
             f'C{e+70} {a-35} {e+64} {a-22} {e+72} {a-10}C{e+78} {a} {e+70} {a+9} {e+56} {a+8}C{e+36} {a+7} {e+26} {a} {e} {a}L{x+20} {a}Z'),e+146
def halo_of(st):
    h=pathops.Path(st); h.stroke(2*GAP,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,4); h.convertConicsToQuads(); return union([st,h])
def layers():
    C=dict(MAIN=MAIN,BOWL=BOWL,HUMP=HUMP,KSTEM=KSTEM,KARM=KARM,KLEG=KLEG,AOVAL=AOVAL,ADOWN=ADOWN,RARM=RARM); y={n:list(yarn(c)) for n,c in C.items()}
    sub=pathops.PathOp.DIFFERENCE; RC=pathops.LineCap.ROUND_CAP
    def cut(n,*by): u=union(by); y[n]=[pathops.op(k,u,sub) for k in y[n]]
    X=lambda p,x0,x1:pathops.op(p,P(f'M{x0} -100L{x1} -100L{x1} 900L{x0} 900Z'),pathops.PathOp.INTERSECTION)
    st,end=stick()
    halo=pathops.Path(st); halo.stroke(2*GAP,RC,pathops.LineJoin.ROUND_JOIN,4); halo.convertConicsToQuads(); halo=union([st,halo])
    cut('BOWL',fat(MAIN)); cut('HUMP',fat(MAIN),fat(KSTEM)); cut('KARM',fat(KSTEM)); cut('KLEG',fat(KARM),fat(KSTEM),fat(AOVAL))
    cut('AOVAL',fat(ADOWN,cap=RC)); cut('RARM',fat(ADOWN,.5))
    # weave: वि goes up in front of the hook and down behind it; k is a stitch hanging on it; r is caught at the throat
    kx=T((300,0))[0][0]+300*SH*K                      # between the two legs of the k stitch
    front=union([X(fat(MAIN),-20,120),X(fat(KSTEM),kx-70,kx),fat(RARM,.6,1,cap=RC)])
    st0=st; st=pathops.op(st,front,sub)
    cut('MAIN',X(halo,200,420)); cut('KSTEM',X(halo,kx,kx+90))
    b=pathops.op(ball(*BC,BR),halo,sub)
    disc=P(f'M{BC[0]-BR} {BC[1]}'+''.join(f'L{BC[0]+BR*math.cos(t):.2f} {BC[1]+BR*math.sin(t):.2f}' for t in(math.pi+i*math.pi/60 for i in range(1,120)))+'Z')
    return {n:(tidy(a),tidy(h,14),tidy(u,260)) for n,(a,h,u) in y.items()},st,tidy(b,40),pathops.op(disc,halo,sub),end
_L=layers()
def logo(th,sk,tag=None,rich=None):
    """rich=(shadow, highlight) adds depth; without it the art is flat, for one-colour printing"""
    y,st,b,disc,end=_L; p=lambda c,*q:f'<path fill="{c}" d="{"".join(D(k) for k in q)}"/>'
    s=p(sk,st)
    if rich: s+=p(rich[0],*[v[2] for v in y.values()],disc)
    s+=''.join(p(th,v[0]) for v in y.values())+p(th,b)
    if rich: s+=p(rich[1],*[v[1] for v in y.values()])
    if tag:
        t,_=out(tag,58,2.2,18); s+=p(sk,move(t,(end-40)/2-(t.bounds[0]+t.bounds[2])/2,644))
    return s,end
def icon(th,sk,rich=None):
    """वि on a short hook"""
    main=MAIN[:7]+[(270,58),(340,112),(340,SY),(340,300),(340,400),(340,BASE+4)]; sub=pathops.PathOp.DIFFERENCE
    st,end=stick(346); h=halo_of(st); A=yarn(main); B=[pathops.op(k,fat(main),sub) for k in yarn(BOWL)]
    X=lambda p,x0,x1:pathops.op(p,P(f'M{x0} -100L{x1} -100L{x1} 900L{x0} 900Z'),pathops.PathOp.INTERSECTION)
    A=[pathops.op(k,X(h,200,420),sub) for k in A]; st=pathops.op(st,X(fat(main),-20,120),sub)
    p=lambda c,*q:f'<path fill="{c}" d="{"".join(D(tidy(k,14)) for k in q)}"/>'
    s=p(sk,st)
    if rich: s+=p(rich[0],A[2],B[2])
    s+=p(th,A[0],B[0])
    if rich: s+=p(rich[1],A[1],B[1])
    return s                       # spans x -42..492, y 42..520
def grad(i,a,b,c,w=1500): return f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="0" y1="500" x2="{w}" y2="60"><stop offset="0" stop-color="{a}"/><stop offset=".5" stop-color="{b}"/><stop offset="1" stop-color="{c}"/></linearGradient>'
LG=grad('lilac','#A874FF','#C795FF','#FF9CD0'); LL=grad('light','#D7BBFF','#EBC8FF','#FFC4E3')
IG=grad('ilac','#A874FF','#C795FF','#FF9CD0',480)
RICH=(GRAPE,'#FFFFFF')
if __name__=='__main__':
    for n,a,rich,df in(('color',('url(#lilac)',CHERRY),RICH,LG),('on-dark',('url(#light)',BUTTER),('#A35BD6','#FFFFFF'),LL),
                       ('flat',(LILAC,CHERRY),None,''),('black',('#000','#000'),None,''),('white',('#fff','#fff'),None,'')):
        for t,tag,h in(('',None,600),('-tagline','HANDMADE CROCHET',720)):
            c,e=logo(*a,tag,rich); save(f'vinkar-thread{t}-{n}',e+42+80,h,df+g(82,24,1,c))
    put=lambda k,c:g(500-225*k,500-281*k,k,c)
    save('vinkar-thread-icon',1000,1000,IG+put(1.62,icon('url(#ilac)',CHERRY,RICH)))
    save('vinkar-thread-app-icon',1000,1000,IG+put(1.4,icon('url(#ilac)',CHERRY,RICH)),BUTTER)
    save('vinkar-thread-icon-black',1000,1000,put(1.62,icon('#000','#000')))
    o=LG+LL+IG+f'<rect width="2400" height="1700" fill="{MIST}"/>'
    c,e=logo('url(#lilac)',CHERRY,'HANDMADE CROCHET',RICH); k=1.24; o+=g(1200-(e-42)/2*k,530-345*k,k,c)
    o+=f'<rect y="1060" width="800" height="640" fill="{BUTTER}"/>'+g(400-225*.92,1380-281*.92,.92,icon('url(#ilac)',CHERRY,RICH))
    for i,(bg,a,rich) in enumerate(((CHERRY,('#FFD3E8',BUTTER),('#E8619A','#fff')),(PINK,('#A874FF',CHERRY),('#7440CF','#fff'))),1):
        c,e=logo(*a,None,rich); k=.42; o+=f'<rect x="{i*800}" y="1060" width="800" height="640" fill="{bg}"/>'+g(i*800+400-(e-42)/2*k,1380-280*k,k,c)
    save('vinkar-thread-sheet',2400,1700,o)
