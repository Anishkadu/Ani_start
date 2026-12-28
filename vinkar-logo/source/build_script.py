"""Handwritten Vinkar logo: brush-drawn वि + cursive Latin + yarn-ball emblem.
Needs: pip install fonttools uharfbuzz skia-pathops"""
import build
from build import *
from build_marathi import P,D
import pathops
def smooth(svg,step=2.5,sigma=6.5):
    """redraw the font's rough outlines as soft pen curves"""
    import re
    from fontTools.pens.recordingPen import RecordingPen
    p=P(re.search(r' d="([^"]*)"',svg)[1]); p.simplify(); rec=RecordingPen(); p.draw(rec)
    out='';pts=[]
    def flush():
        q=[a for a,b in zip(pts,pts[1:]+pts[:1]) if math.dist(a,b)>1e-6]
        if len(q)<3: return ''
        at,L=warp(q+[q[0]]); n=int(L/step); d=[at(i*L/n,0) for i in range(n)]
        R=int(3*sigma/step); w=[math.exp(-(k*step/sigma)**2/2) for k in range(-R,R+1)]; W=sum(w)
        g=[tuple(sum(w[k+R]*d[(i+k)%n][a] for k in range(-R,R+1))/W for a in(0,1)) for i in range(n)]
        return closed(g[::3])
    for op,a in rec.value:
        if op=='moveTo': pts=[a[0]]
        elif op=='lineTo': pts.append(a[0])
        elif op=='qCurveTo':
            from fontTools.pens.basePen import decomposeQuadraticSegment
            for c,e in decomposeQuadraticSegment(a):
                b=pts[-1]; pts+=[tuple((1-t)**2*b[k]+2*t*(1-t)*c[k]+t*t*e[k] for k in(0,1)) for t in(i/12 for i in range(1,13))]
        elif op=='curveTo': b=pts[-1]; pts+=bez([b,*a],16)[1:]
        else: out+=flush(); pts=[]
    return out
def latin(s,size,x,y,fill):
    keep=build._face
    build._face=hb.Face(hb.Blob.from_file_path(os.path.join(HERE,'CedarvilleCursive.ttf')))
    try: t,adv=text(s,size,x,y,fill,400); return f'<path fill="{fill}" d="{smooth(t)}"/>',adv
    finally: build._face=keep
def brush(ctrl,widths,cap0=True,cap1=True,n=14):
    """variable-width pen stroke; widths = [(t 0..1, width), ...]"""
    pts=bez(ctrl,60); at,L=warp(pts); N=n*((len(ctrl)-1)//3)
    def w(t):
        for (a,x),(b,y) in zip(widths,widths[1:]):
            if t<=b: u=(t-a)/(b-a); u=u*u*(3-2*u); return x+(y-x)*u
        return widths[-1][1]
    l=[];r=[]
    for i in range(N+1):
        t=i/N; h=w(t)/2; l.append(at(t*L,-h)); r.append(at(t*L,h))
    def cap(s,h,d): return [at(s,0) if h<3 else (lambda c,e:(c[0]+(e[0]-c[0]),c[1]+(e[1]-c[1])))(at(s,0),ext(s,h*k,o*h,d)) for k,o in((.6,-.75),(.85,0),(.6,.75))]
    def ext(s,f,o,d):
        a=at(s,o); b0=at(max(s-1,0),0) ; b1=at(min(s+1,L),0); q=math.dist(b0,b1)
        return a[0]+d*f*(b1[0]-b0[0])/q, a[1]+d*f*(b1[1]-b0[1])/q
    if not cap0: l.insert(0,l[0]); r.insert(0,r[0])      # square ends: no overshoot
    if not cap1: l.append(l[-1]); r.append(r[-1])
    q=l+(cap(L,w(1)/2,1) if cap1 else [])+r[::-1]+(cap(0,w(0)/2,-1)[::-1] if cap0 else [])
    return closed(q)
def vi():
    return [
      'M34 236L664 226L652 262L30 272Z',                                             # headline
      brush([(137,246),(142,380),(140,480),(128,596)],[(0,46),(.6,40),(1,22)],False),  # matra stem
      brush([(137,240),(118,96),(214,26),(326,34),(448,42),(540,120),(568,240)],[(0,44),(.35,24),(.7,44),(1,26)],False,False), # matra arc
      brush([(566,404),(500,322),(420,300),(352,336),(262,384),(250,520),(330,560),(410,596),(512,520),(566,436)],[(0,14),(.42,58),(.72,34),(1,12)]),  # bowl
      brush([(566,242),(574,380),(556,500),(566,612),(578,742),(668,792),(800,776),(960,756),(1090,700),(1210,640)],
            [(0,46),(.2,40),(.42,50),(.62,30),(1,3)],False),                            # stem + yarn tail
    ]
def ball(cx,cy,r):
    c=P(f'M{cx-r} {cy}C{cx-r} {cy-.552*r} {cx-.552*r} {cy-r} {cx} {cy-r}C{cx+.552*r} {cy-r} {cx+r} {cy-.552*r} {cx+r} {cy}C{cx+r} {cy+.552*r} {cx+.552*r} {cy+r} {cx} {cy+r}C{cx-.552*r} {cy+r} {cx-r} {cy+.552*r} {cx-r} {cy}Z')
    X=lambda *q:' '.join(f'{cx+a*r:.1f} {cy+b*r:.1f}' for a,b in q)
    # wound strands: one bundle sweeping down, one tucked behind it
    cuts=[((-.75,-.85),(.0,-.75),(.75,-.1),(.78,.8)),((-1.0,-.5),(-.25,-.5),(.4,.15),(.42,1.05)),((-1.1,-.08),(-.5,-.1),(.02,.35),(.02,1.1)),
          ((-.02,-1.1),(.2,-.95),(.35,-.8),(.46,-.6)),]
    cuts2=[((1.05,-.42),(.85,-.42),(.62,-.36),(.44,-.24)),((1.1,.02),(.95,-.02),(.82,.0),(.70,.08))]
    for q in cuts+cuts2:
        s=P(f'M{X(q[0])}C{X(*q[1:])}'); s.stroke(r*.085,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,4); s.convertConicsToQuads()
        c=pathops.op(c,s,pathops.PathOp.DIFFERENCE)
    return D(c)
def logo(s,letter,word,emblem,x=640):
    t,adv=latin(s,470,x,560,word); end=x+adv
    ex=(x+end)/2+20
    c=''.join(f'<path fill="{letter}" d="{d}"/>' for d in vi())+t
    c+=f'<path fill="{emblem}" d="{ball(ex,96,74)}{brush([(ex+52,146),(ex+84,184),(ex+128,176),(ex+158,140)],[(0,9),(1,3)])}"/>'
    return c,end
if __name__=='__main__':
    for key,s,x in(('viinkar','inkar',652),('vinkar','nkar',640)):
        c,e=logo(s,TEAL,TEAL,PINK,x); w=e+60
        for n,a in(('color',(TEAL,TEAL,PINK)),('black',('#000',)*3),('white',('#fff',)*3)):
            c,_=logo(s,*a,x); save(f'vinkar-script-{key}-{n}',w+20,880,g(20,40,1,c))
        W,H=2400,1600; o=f'<rect width="{W}" height="{H}" fill="{TEAL}"/><rect y="1000" width="1200" height="600" fill="#fff"/><rect x="1200" y="1000" width="1200" height="600" fill="{PINK}"/>'
        for cx,cy,k,a in((1200,500,.92,('#fff',)*3),(600,1300,.5,(TEAL,TEAL,PINK)),(1800,1300,.5,('#fff','#fff',GOLD))):
            c,e=logo(s,*a,x); o+=g(cx-(e+30)/2*k,cy-405*k,k,c)
        save(f'vinkar-script-{key}-sheet',W,H,o)
