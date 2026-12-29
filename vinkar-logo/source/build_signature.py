"""Signature Vinkar logo: every letter brush-drawn, one thread from व to the yarn ball.
Needs: pip install fonttools uharfbuzz skia-pathops"""
from build import *
from build_script import ball
def stroke(ctrl,width,step=9):
    """width(t,dx,dy) -> pen width; smoothed along the stroke, soft round ends"""
    at,L=warp(bez(ctrl,60)); N=max(8,int(L/step)); T=[]
    for i in range(N+1):
        s=L*i/N; a,b=at(max(s-2,0),0),at(min(s+2,L),0); q=math.dist(a,b)
        T.append(width(i/N,(b[0]-a[0])/q,(b[1]-a[1])/q))
    R=4; W=[sum(T[min(max(i+k,0),N)] for k in range(-R,R+1))/(2*R+1) for i in range(N+1)]
    l=[at(L*i/N,-W[i]/2) for i in range(N+1)]; r=[at(L*i/N,W[i]/2) for i in range(N+1)]
    def cap(i,d):
        c=at(L*i/N,0); a,b=at(L*max(i-.2,0)/N,0),at(L*min(i+.2,N)/N,0); q=math.dist(a,b); u=((b[0]-a[0])/q*d,(b[1]-a[1])/q*d); h=W[i]/2
        if h<2.5: return [(c[0]+u[0]*2,c[1]+u[1]*2)]
        return [(c[0]+u[0]*h*math.cos(p)-u[1]*h*math.sin(p),c[1]+u[1]*h*math.cos(p)+u[0]*h*math.sin(p)) for p in(-1.05,-.5,0,.5,1.05)]
    return closed(l+cap(N,1)+r[::-1]+cap(0,-1))
def ramp(*k):
    def f(t,*_):
        for (a,x),(b,y) in zip(k,k[1:]):
            if t<=b: u=(t-a)/(b-a); return x+(y-x)*u*u*(3-2*u)
        return k[-1][1]
    return f
def pen(thin,thick): return lambda t,dx,dy: thin+(thick-thin)*max(0,dy)**1.3   # down = heavy, up = hairline
NKAR=[ # drawn upright, baseline 0, y up
 [(-42,52),(-22,112),(2,168),(20,168),(36,168),(32,130),(32,108),(32,70),(31,35),(30,0)],
 [(31,40),(44,112),(82,170),(114,170),(144,170),(147,140),(146,110),(145,80),(140,52),(141,32),(142,4),(158,-3),(176,6),(204,22),(222,60),(240,104)],
 [(240,104),(268,170),(312,292),(300,334),(290,362),(264,342),(258,300),(250,240),(253,100),(252,0)],
 [(253,52),(272,118),(312,172),(342,167),(372,160),(362,116),(326,99),(306,90),(290,88),(276,90)],
 [(276,90),(318,92),(322,60),(332,34),(342,6),(360,-4),(380,6),(404,20),(418,42),(432,66)],
 [(546,138),(530,168),(500,174),(478,166),(430,148),(412,72),(430,28),(446,-10),(486,-4),(510,30),(530,60),(542,110),(550,166)],
 [(550,168),(546,110),(540,62),(542,34),(544,4),(560,-4),(580,6),(612,24),(632,84),(650,140)],
 [(650,140),(658,168),(672,172),(674,150),(676,110),(672,50),(671,0)],
 [(672,44),(684,112),(716,170),(752,168),(768,166),(774,154),(768,142)],
]
OX,BY,K,SH=668,578,1.10,.20
def nkar():
    w=pen(12,37); out=[]
    for i,q in enumerate(NKAR):
        q=[(OX+(x+y*SH)*K,BY-y*K) for x,y in q]
        f=w if i<8 else (lambda t,dx,dy:max(w(t,dx,dy),13+20*max(0,(t-.72)/.28)))   # r ends in a soft drop
        out.append(stroke(q,f))
    return out
BX,BYY,BR=1640,500,84
def vi():
    return [
     stroke([(24,266),(200,238),(470,256),(700,222)],ramp((0,20),(.12,36),(.8,34),(1,16))),
     stroke([(140,250),(150,370),(150,480),(118,612)],ramp((0,42),(.6,38),(1,5))),
     stroke([(141,256),(112,96),(208,18),(330,28),(454,38),(548,112),(574,236)],ramp((0,42),(.3,22),(.68,44),(1,22))),
     stroke([(572,412),(506,322),(424,298),(354,336),(262,386),(250,520),(330,562),(412,600),(516,524),(572,430)],ramp((0,12),(.42,60),(.74,32),(1,11))),
     # stem of व becomes the yarn: under the word, then into the ball
     stroke([(572,244),(580,380),(562,500),(570,612),(582,748),(690,806),(840,786),(1060,756),(1290,650),(1470,640),(1540,636),(1590,610),(BX+8,BYY+BR-5)],
            ramp((0,44),(.12,40),(.25,50),(.42,30),(.62,11),(1,9)))]
def logo(l,e):
    p=lambda c,d:f'<path fill="{c}" d="{d}"/>'
    return ''.join(p(l,d) for d in vi()+nkar())+p(e,ball(BX,BYY,BR))
def mono(l,e):   # वि alone, thread winding into the ball
    p=lambda c,d:f'<path fill="{c}" d="{d}"/>'
    t=stroke([(572,244),(580,380),(562,500),(570,612),(578,716),(650,772),(740,748),(790,734),(810,716),(836,688)],ramp((0,44),(.2,40),(.45,50),(.7,28),(1,9)))
    return ''.join(p(l,d) for d in vi()[:4]+[t])+p(e,ball(826,606,84))
if __name__=='__main__':
    pal=(('color',TEAL,PINK),('black','#000','#000'),('white','#fff','#fff'))
    for n,l,e in pal:
        save(f'vinkar-signature-{n}',1780,860,g(20,24,1,logo(l,e)))
        save(f'vinkar-signature-icon-{n}',1000,1000,g(33,97,1,mono(l,e)))
    save('vinkar-signature-app-icon',1000,1000,g(500-467*.74,500-403*.74,.74,mono('#fff',GOLD)),PINK)
    o=f'<rect width="2400" height="1700" fill="{TEAL}"/>'+g(1200-870*1.08,520-405*1.08,1.08,logo('#fff',GOLD))
    for i,(bg,l,e) in enumerate(((BLUSH,TEAL,PINK),(PINK,'#fff',GOLD),('#fff',TEAL,PINK))):
        o+=f'<rect x="{i*800}" y="1040" width="800" height="660" fill="{bg}"/>'
        o+=g(i*800+400-467*.55,1370-403*.55,.55,mono(l,e)) if i==1 else g(i*800+400-870*.38,1370-405*.38,.38,logo(l,e))
    save('vinkar-signature-sheet',2400,1700,o)
