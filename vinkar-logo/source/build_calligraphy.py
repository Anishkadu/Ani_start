"""Calligraphy logo: broad-nib विnkar over a crochet doily.
Needs: pip install fonttools uharfbuzz skia-pathops"""
import random, pathops
from build import *
from build_marathi import P,D
from build_line import ball
INK,CHERRY,LILAC,BUTTER,PINK='#33204F','#D4145A','#CDB2FF','#FFF0A3','#FFD3E6'
DIFF,UNI=pathops.PathOp.DIFFERENCE,pathops.PathOp.UNION
def union(ps):
    r=pathops.Path()
    for p in ps: r=pathops.op(r,p,UNI)
    return r
def poly(q): return P('M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in q)+'Z')
def nib(ctrl,w,ang,edge=5,taper=((0,1),(1,1))):
    """sweep a flat pen nib (width w, held at ang degrees) along the path"""
    pts=bez(ctrl,60); at,L=warp(pts); n=max(6,int(L/4)); q=[at(L*i/n,0) for i in range(n+1)]
    a=math.radians(ang); ux,uy=math.cos(a),math.sin(a); vx,vy=-uy*edge/2,ux*edge/2; ux*=w/2;uy*=w/2
    box=[(ux+vx,uy+vy),(ux-vx,uy-vy),(-ux-vx,-uy-vy),(-ux+vx,-uy+vy)]; out=[]
    def hull(p):
        p=sorted(set(p)); lo=[];up=[]
        for s,it in((lo,p),(up,p[::-1])):
            for c in it:
                while len(s)>1 and (s[-1][0]-s[-2][0])*(c[1]-s[-2][1])-(s[-1][1]-s[-2][1])*(c[0]-s[-2][0])<=0: s.pop()
                s.append(c)
        return lo[:-1]+up[:-1]
    def k(t):
        for (a,x),(b,y) in zip(taper,taper[1:]):
            if t<=b: u=(t-a)/(b-a); return x+(y-x)*u*u*(3-2*u)
        return taper[-1][1]
    for i in range(n): out.append(poly(hull([(q[j][0]+d[0]*k(j/n),q[j][1]+d[1]*k(j/n)) for j in(i,i+1) for d in box])))
    return union(out)
def inked(p,seed,amp=.42):
    """re-draw the outline with the slight wobble of ink on paper"""
    rnd=random.Random(seed); out=''
    for c in p.contours:
        pts=[tuple(z) for _,a in c.segments for z in a[-1:]]
        q=[a for a,b in zip(pts,pts[1:]+pts[:1]) if math.dist(a,b)>.01]
        if len(q)<3 or abs(c.area)<30: continue
        at,L=warp(q+[q[0]]); n=max(8,int(L/5)); N=[rnd.gauss(0,1) for _ in range(n)]
        N=[sum(N[(i+k)%n] for k in range(-4,5))/3*amp for i in range(n)]
        raw=[at(L*i/n,N[i]) for i in range(n)]
        out+=closed([tuple((raw[i-1][k]+2*raw[i][k]+raw[(i+1)%n][k])/4 for k in(0,1)) for i in range(n)])
    return P(out)
M,LN=46,-40                    # Devanagari nib leans one way, Latin the other: true to each script
NIB=64
def l(*q): return [q[0],tuple(q[0][k]*2/3+q[1][k]/3 for k in(0,1)),tuple(q[0][k]/3+q[1][k]*2/3 for k in(0,1)),q[1]]
FULL=((0,1),(1,1))
VI=[([(36,266),(150,246),(330,262),(500,238)],FULL),                                             # headline
    ([(122,258),(134,340),(130,420),(104,506)],((0,1),(.6,.95),(1,.62))),                      # stem of ि
    ([(122,262),(64,150),(84,14),(214,8),(330,4),(404,120),(440,250)],((0,.9),(.35,1.12),(.8,.8),(1,.62))),   # its arch
    ([(438,392),(396,322),(330,292),(272,322),(196,364),(192,470),(268,492),(334,508),(402,456),(438,404)],((0,.7),(.4,1.12),(1,.7))),  # bowl of व
    ([(438,250),(450,340),(450,420),(440,500),(424,620),(330,704),(212,704),(96,704),(36,628),(84,576),(122,538),(180,566),(166,612)],
     ((0,1),(.35,1),(.6,.92),(.85,.62),(1,.34)))]                                              # stem, running out into a yarn curl
def L_(ox,*q): return [(ox+x+12,492-y) for x,y in q]
LAT=[(516,[[(-14,134),(0,146),(10,154),(18,156),(20,100),(20,50),(18,2)],[(20,84),(44,134),(84,160),(108,150),(134,140),(126,90),(124,50),(123,8),(136,-4),(156,14)]]),
     (712,[[(-10,262),(0,270),(8,272),(14,272),(18,180),(16,90),(12,2)],[(18,76),(44,130),(84,164),(104,146),(122,122),(78,92),(40,82)],[(40,82),(78,70),(84,8),(142,10)]]),
     (884,[[(116,140),(76,172),(18,132),(14,70),(12,2),(62,-10),(112,70)],[(118,154),(112,100),(110,60),(112,34),(114,6),(130,-4),(152,14)]]),
     (1072,[[(-14,134),(0,146),(10,154),(18,156),(20,100),(20,50),(18,2)],[(20,80),(40,128),(72,166),(112,144)]])]
CX,CY,DR=880,214,262
def ring(r,w): 
    p=P(circle(CX,CY,r)); p.stroke(w,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,4); p.convertConicsToQuads(); return p
def circle(x,y,r): k=.5523*r; return f'M{x-r} {y}C{x-r} {y-k} {x-k} {y-r} {x} {y-r}C{x+k} {y-r} {x+r} {y-k} {x+r} {y}C{x+r} {y+k} {x+k} {y+r} {x} {y+r}C{x-k} {y+r} {x-r} {y+k} {x-r} {y}Z'
def doily():
    pol=lambda r,t:(CX+r*math.cos(t),CY+r*math.sin(t)); ps=[]
    def path(q,w):
        p=P(f'M{q[0][0]:.2f} {q[0][1]:.2f}C'+' '.join(f'{x:.2f} {y:.2f}' for x,y in q[1:])); p.stroke(w,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,4); p.convertConicsToQuads(); ps.append(p)
    def loops(n,r0,r1,w,off=0,spread=.5):      # chain-stitch arches
        for i in range(n):
            t=2*math.pi*(i+off)/n; d=math.pi/n; path([pol(r0,t-d),pol(r1,t-d*spread*1.5),pol(r1,t+d*spread*1.5),pol(r0,t+d)],w)
    def posts(n,r0,r1,w):                      # treble-stitch posts
        for i in range(n): t=2*math.pi*i/n; path([pol(r0,t),pol(r0+(r1-r0)/3,t),pol(r0+(r1-r0)*2/3,t),pol(r1,t)],w)
    for i in range(12):                        # flower
        t=2*math.pi*i/12; path([pol(50,t),pol(92,t-.30),pol(126,t-.13),pol(126,t)],5); path([pol(50,t),pol(92,t+.30),pol(126,t+.13),pol(126,t)],5)
    ps+= [ring(50,6),ring(132,5),ring(166,5)]; posts(48,134,164,4.5); loops(24,168,196,5); loops(24,190,222,5,.5); loops(24,214,254,5.5)
    for i in range(24): ps.append(P(circle(*pol(DR-8,2*math.pi*i/24),7.5)))   # picots
    return union(ps)
def build_art():
    v=[nib(c,NIB,M,4,t) for c,t in VI]; n=[nib([(x,y) for x,y in L_(ox,*c)],50,LN) for ox,cs in LAT for c in cs]
    ink=inked(union(v+n),4); rnd=random.Random(11)
    # a little dry-brush where the pen runs out of ink
    for (x,y),s in(((236,706),34),((478,242),10),((222,8),22)):
        for _ in range(int(s*.6)):
            a,b=rnd.gauss(x,s*.9),rnd.gauss(y,12); r=rnd.uniform(.8,2.9)
            ink=pathops.op(ink,poly([(a+r*1.8*math.cos(k*math.pi/4)*rnd.uniform(.6,1.2),b+r*math.sin(k*math.pi/4)*rnd.uniform(.6,1.2)) for k in range(8)]),DIFF)
    return ink,doily(),ball(CX,CY,39),inked(union(v),4)
ART=build_art()
BB=(40,-90,1190,740)
def logo(i,d,b,sub='Crochet',subc=None):
    ink,do,ba,_=ART; p=lambda c,q:f'<path fill="{c}" d="{D(q)}"/>'
    s=p(d,do)
    s+=p(i,ink)+p(b,ba)
    if sub: s+=text(sub,80,1000,618,subc or i,430,9,'middle')[0]
    return s
if __name__=='__main__':
    print(ART[0].bounds,ART[1].bounds)
    x0=min(ART[0].bounds[0],ART[1].bounds[0])-40; y0=min(ART[0].bounds[1],ART[1].bounds[1])-40
    w=max(ART[0].bounds[2],ART[1].bounds[2])+40-x0; h=ART[0].bounds[3]+40-y0
    for n,a in(('color',(INK,LILAC,CHERRY)),('on-dark',('#fff','#7B5BB8','#FF7DB4')),):
        for t,sub in(('','Crochet'),('-no-text',None)): save(f'vinkar-calligraphy{t}-{n}',w,h,g(-x0,-y0,1,logo(*a,sub)))
    # one colour: the doily is cleared away around the letters so nothing merges
    halo=pathops.Path(ART[0]); halo.stroke(18,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,4); halo.convertConicsToQuads()
    clear=pathops.op(pathops.op(ART[1],halo,DIFF),ART[0],DIFF)
    clear=pathops.op(clear,poly([(500,322),(1300,322),(1300,900),(500,900)]),DIFF)      # and never sits inside them
    for n,c in(('black','#000'),('white','#fff')):
        save(f'vinkar-calligraphy-{n}',w,h,g(-x0,-y0,1,f'<path fill="{c}" d="{D(clear)}{D(ART[2])}"/><path fill="{c}" d="{D(ART[0])}"/>'+text('Crochet',80,1000,618,c,430,9,'middle')[0]))
    # वि on a doily
    def icon(i,d,b): 
        return g(500-CX*1.72,500-CY*1.72,1.72,f'<path fill="{d}" d="{D(ART[1])}"/>')+g(500-258*.92,500-354*.92,.92,f'<path fill="{i}" d="{D(ART[3])}"/>')+g(735-CX*1.25,690-CY*1.25,1.25,f'<path fill="{b}" d="{D(ART[2])}"/>')
    save('vinkar-calligraphy-icon',1000,1000,icon(INK,'#DCC8FF',CHERRY))
    save('vinkar-calligraphy-app-icon',1000,1000,icon(INK,'#D9C2FF',CHERRY),'#F6EEFF')
    paper=('<filter id="p" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="4" seed="3" result="n"/>'
           '<feDiffuseLighting in="n" surfaceScale="1.6" lighting-color="#fff"><feDistantLight azimuth="50" elevation="62"/></feDiffuseLighting></filter>')
    cx,cy=x0+w/2,y0+h/2; put=lambda X,Y,k,c:g(X-cx*k,Y-cy*k,k,c)
    o=paper+'<rect width="2400" height="1800" fill="#FBF7FF"/><rect width="2400" height="1180" filter="url(#p)" opacity=".28"/>'+put(1200,590,1.16,logo(INK,LILAC,CHERRY))
    for i,(bg,a) in enumerate(((INK,('#fff','#7050AE','#FF7DB4')),(PINK,(CHERRY,'#FFB0D3','#8450DB')),(BUTTER,(INK,'#D9BFFF',CHERRY)))):
        o+=f'<rect x="{i*800}" y="1180" width="800" height="620" fill="{bg}"/>'+put(i*800+400,1490,.55,logo(*a))
    save('vinkar-calligraphy-sheet',2400,1800,o)
