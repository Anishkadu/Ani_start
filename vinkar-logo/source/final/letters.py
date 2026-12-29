"""Custom letters for Vinkar. Units: baseline 0, small-letter height 480, top line (the hook) 640, tall letters 706."""
from geometry import *
S=99         # thick strokes
H=21         # thin strokes and feet
XH,ASC,HEAD=480,706,640
FOOT=62

def foot(x,l=FOOT,r=FOOT): return P(f'M{x-l} 0L{x+S+r} 0L{x+S+r} {H}L{x-l} {H}Z')
def stem(x,top,l=FOOT,r=FOOT):
    """upright with a flag at the top left, as in ı n k r"""
    a=P(f'M{x} 0L{x+S} 0L{x+S} {top}C{x+S-52} {top-11} {x+10} {top-15} {x-46} {top-15}L{x-68} {top-15}L{x-68} {top-15-H}L{x} {top-15-H}Z')
    return union(a,foot(x,l,r))

# ---------- i n k a r
def i_(): return stem(0,XH),S
def n_():
    c=204; x1=S; x2=S+c; x3=x2+S
    arch=P(f'M{x1-20} 384L{x1+5} 384C{x1+34} 447 {x1+92} 492 {x1+166} 492C{x1+268} 492 {x3} 420 {x3} 288L{x3} 0L{x2} 0L{x2} 286'
           f'C{x2} 398 {x2-26} 461 {x2-84} 461C{x1+58} 461 {x1} 338 {x1} 212L{x1-20} 212Z')
    return union(stem(0,XH),arch,foot(x2)),x3
def k_():
    arm=P('M-20 244L0 247C120 266 222 312 222 398C222 452 188 492 141 492C94 492 58 456 58 408C58 373 84 347 118 347C152 347 176 372 176 404C176 428 163 446 145 452'
          'C133 456 135 471 149 471C180 471 201 440 201 398C201 332 112 288 0 268L-20 265Z')
    leg=P(f'M92 270L111 275C195 271 {138+S} 212 {138+S} 112L{138+S} 78C{138+S} 28 {152+S} 6 {178+S} 6C{185+S} 6 {191+S} 8 {197+S} 11L{202+S} -8C{186+S} -13 {162+S} -15 {138+S} -15'
          'C168 -15 138 24 138 92L138 146C138 230 106 271 69 261.7L60 266Z')
    return union(stem(0,ASC),move(union(arm,leg),S)),S+138+S+18
def a_():
    s=298; t=s+S
    arch=P(f'M{t} 60L{t} 250C{t} 410 {t-84} 492 {t-212} 492C96 492 36 436 36 362C36 320 64 292 104 292C143 292 168 318 168 350C168 384 144 408 112 408'
           f'C90 408 76 396 72 377C69 363 57 364 57 377C59 428 118 471 196 471C266 471 {s} 402 {s} 300L{s} 60Z')
    bowl=sub(P(f'M{s+20} 256C196 256 0 236 0 108C0 30 60 -14 146 -14C232 -14 298 26 {s+18} 104Z'),
             P(f'M{s} 235C178 235 102 204 102 114C102 52 134 8 184 8C250 8 {s} 82 {s} 166Z'))
    tail=P(f'M{s+4} 120L{s+8} 92C{s+8} 24 {s+34} -14 {s+86} -14C{s+152} -14 {s+186} 48 {s+196} 134L{s+175} 137C{s+166} 64 {s+146} 21 {s+124} 21C{s+110} 21 {t} 36 {t} 68L{t} 130Z')
    return union(arch,bowl,tail),t+90
def r_():
    arm=P('M-20 384L5 384C34 447 88 492 150 492C206 492 238 446 238 378C238 340 210 312 172 312C135 312 108 339 108 374C108 407 132 431 164 431C187 431 204 416 208 396'
          'C211 382 217 384 217 396C214 440 188 471 146 471C58 471 0 340 0 206L-20 206Z')
    return union(stem(0,XH),move(arm,S)),S+238

# ---------- hook, yarn ball, thread
def hook(x0,X,y=HEAD,t=34):
    """crochet hook lying along the top line: round handle end at x0, head centred on X. Its lip points down and back."""
    a=t/2; q=a; c=q*.5523
    return P(f'M{x0+q} {y+q}C{x0+q-c} {y+q} {x0} {y+c} {x0} {y}C{x0} {y-c} {x0+q-c} {y-q} {x0+q} {y-q}'
             f'L{X-214} {y-a}C{X-160} {y-a} {X-122} {y-13} {X-88} {y-4}C{X-64} {y+2} {X-45} {y+1} {X-41} {y-9}C{X-38} {y-18} {X-48} {y-23} {X-60} {y-27}'
             f'C{X-73} {y-31} {X-77} {y-40} {X-68} {y-48}C{X-53} {y-61} {X-22} {y-66} {X+4} {y-64}C{X+41} {y-61} {X+66} {y-37} {X+66} {y-11}C{X+66} {y+10} {X+46} {y+a+4} {X+12} {y+a+4}'
             f'C{X-20} {y+a+4} {X-52} {y+a} {X-96} {y+a}Z')
class Sphere:
    """a bundle of yarn wound round one axis of a unit ball: th = direction on screen, el = tilt of the axis"""
    def __init__(k,th,el):
        a,e=math.radians(th),math.radians(el); v=[(0,math.cos(e),math.sin(e)),(1,0,0),(0,-math.sin(e),math.cos(e))]
        k.n,k.u,k.w=[np.array([p[0]*math.cos(a)-p[1]*math.sin(a),p[0]*math.sin(a)+p[1]*math.cos(a),p[2]]) for p in v]
    def ring(k,lat,back=.0):
        """visible part of a circle of latitude, left to right"""
        t=np.radians(np.arange(-180,180.1,.4)); s,c=math.sin(math.radians(lat)),math.cos(math.radians(lat))
        q=s*k.n[None]+c*(np.sin(t)[:,None]*k.u[None]+np.cos(t)[:,None]*k.w[None]); v=q[q[:,2]>-back]
        return v[:,:2] if len(v)>8 else None
    def above(k,lat):
        """part of the visible disc on the pole side of a latitude"""
        from shapely.ops import split
        disc=circle(0,0,1.0); v=k.ring(lat)
        if lat<=-90: return disc
        if v is None: return Polygon()
        g=(v[0]-v[1]); e=(v[-1]-v[-2]); ln=LineString(np.vstack([v[0]+g/np.hypot(*g)*.2,v,v[-1]+e/np.hypot(*e)*.2])); keep=[]
        for p in parts(split(disc,ln)):
            q=p.representative_point(); z=math.sqrt(max(0,1-q.x**2-q.y**2))
            if math.degrees(math.asin(max(-1,min(1,k.n@np.array([q.x,q.y,z])))))>lat: keep.append(p)
        return unary_union(keep) if keep else Polygon()
WIND=[(34,-30,[-22,-5,12,29,90]),(-62,26,[-90,-60,-42,-24,-6,12,30,48,90])]
def yarnball(cx,cy,r,wind=WIND,gap=3.7,rim=.075,least=.036):
    """a perfect circle and, separately, the thread lines to cut out of it. Lines are real circles on a sphere, so they thin out towards the
    rim; they stop just inside it with round ends. gap in degrees, rim and least (thinnest line) as a share of r"""
    front=Polygon(); cuts=[]
    for th,el,lats in wind:
        s=Sphere(th,el); band=s.above(lats[0]).difference(s.above(lats[-1]) if lats[-1]<90 else Polygon())
        for l in lats:
            if abs(l)>=90: continue
            t=np.radians(np.arange(-180,180.1,.5)); q=lambda b:(math.sin(math.radians(b))*s.n[None]+math.cos(math.radians(b))*(np.sin(t)[:,None]*s.u[None]+np.cos(t)[:,None]*s.w[None]))
            m,a_,b_=q(l),q(l-gap/2),q(l+gap/2); ok=m[:,2]>0; d=np.roll(m,-1,0)-np.roll(m,1,0); d=d[:,:2]/np.maximum(np.hypot(d[:,0],d[:,1]),1e-9)[:,None]
            w=np.maximum(np.abs((a_-b_)[:,0]*-d[:,1]+(a_-b_)[:,1]*d[:,0]),least)          # width across the line
            keep=ok&(np.hypot(m[:,0],m[:,1])<1-rim-w/2); idx=np.where(keep)[0]
            if len(idx)<6: continue
            pts=m[idx,:2]; W=w[idx]; g=[]
            for i in range(len(idx)-1):
                g.append(unary_union([Point(*pts[i]).buffer(W[i]/2,quad_segs=32),Point(*pts[i+1]).buffer(W[i+1]/2,quad_segs=32)]).convex_hull)
            line_=unary_union(g).difference(front)                       # lines of the bundle behind run under this one
            cuts+=[c for c in parts(line_) if c.area>.006]
        front=unary_union([front,band])
    cuts=unary_union(cuts).buffer(.006,quad_segs=8).buffer(-.006,quad_segs=8)
    put=lambda g:move(affinity.scale(g,r,r,origin=(0,0)),cx,cy); return put(circle(0,0,1.0)),put(cuts)

# ---------- small caption, drawn with the same round thread
# white taken away next to round and slanted sides, as a share of the letter height: (left side, right side)
SIDE=dict(a=(.09,0),c=(.09,.12),d=(.09,0),e=(.09,.10),o=(.09,.09),r=(0,.14),t=(.05,.12),v=(.13,.13),w=(.12,.12))
def caption(s,x,y,xh=96,w=20,track=44,space=.58):
    """monoline round letters; xh = height of small letters, w = thread thickness. Returns shape and right edge"""
    r=(xh-w)/2; out=[]; X=x+w/2; lo=y+w/2; hi=y+xh-w/2; m=y+xh/2; asc=y+xh*1.52
    def arc(cx,cy,rx,ry,a,b): return [(cx+rx*math.cos(math.radians(t)),cy+ry*math.sin(math.radians(t))) for t in np.linspace(a,b,max(8,int(abs(b-a)/3)))]
    arch=lambda X,k:[(X,hi-k)]+arc(X+k,hi-k,k,k,180,0)+[(X+2*k,lo)]
    for i,ch in enumerate(s):
        c=X+r; dot=[]
        if ch=='c': g=[arc(c,m,r,r,48,312)]; adv=2*r*.93
        elif ch=='o': g=[arc(c,m,r,r,0,360)]; adv=2*r
        elif ch=='a': g=[arc(c,m,r,r,0,360),[(c+r,hi),(c+r,lo)]]; adv=2*r
        elif ch=='d': g=[arc(c,m,r,r,0,360),[(c+r,asc),(c+r,lo)]]; adv=2*r
        elif ch=='e': z=.02*xh; q=math.degrees(math.asin(z/r)); g=[[(c-r*math.cos(math.radians(q)),m-z)]+arc(c,m,r,r,-q,301)]; adv=2*r      # bar a little low, for an open eye
        elif ch=='r': g=[[(X,lo),(X,hi)],[(X,m)]+arc(X+r*.92,m,r*.92,r,180,72)]; adv=r*1.2
        elif ch=='h': k=r*.92; g=[[(X,lo),(X,asc)],arch(X,k)]; adv=2*k
        elif ch=='n': k=r*.92; g=[[(X,lo),(X,hi)],arch(X,k)]; adv=2*k
        elif ch=='m': k=r*.80; g=[[(X,lo),(X,hi)],arch(X,k),arch(X+2*k,k)]; adv=4*k
        elif ch=='t': k=r*.62; g=[[(X+k,y+xh*1.34),(X+k,lo+k)]+arc(X+2*k,lo+k,k,k,180,285),[(X,hi),(X+2.1*k,hi)]]; adv=2.2*k
        elif ch=='l': g=[[(X,lo),(X,asc)]]; adv=0
        elif ch=='i': g=[[(X,lo),(X,hi)]]; dot=[circle(X,y+xh*1.37,w*.64)]; adv=0
        elif ch=='v': k=r*.94; g=[[(X,hi),(X+k,lo),(X+2*k,hi)]]; adv=2*k
        elif ch=='w': k=r*.74; g=[[(X,hi),(X+k,lo),(X+2*k,hi),(X+3*k,lo),(X+4*k,hi)]]; adv=4*k
        else: g=[]; adv=xh*space-w-track                       # word space
        one=unary_union([LineString(q).buffer(w/2,quad_segs=24) for q in g]+dot); n=dict(e=2,v=3,w=3).get(ch,8)/20*w
        out.append(one.buffer(n,quad_segs=16).buffer(-n,quad_segs=16)); X+=adv+w+track      # closes the tiny nicks where strokes meet
        if i<len(s)-1: X-=xh*(SIDE.get(ch,(0,0))[1]+SIDE.get(s[i+1],(0,0))[0])
    return unary_union(out),X-w/2-track

def word(gap,letters='inkar'):
    """set the English letters in a row; `gap` = white in front of each letter, measured between uprights"""
    F=dict(i=i_,n=n_,k=k_,a=a_,r=r_); x=0; out=[]; pos={}
    for ch in letters:
        g,adv=F[ch](); x+=gap[ch]; pos[ch]=x; out.append(move(g,x)); x+=adv
    return out,pos,x

# ---------- ण क र, hanging from the same top line, with the round ends of k a r
def nna_():
    c=148; a=S; b=S+c; d=b+S; m=d/2; st=d+112
    u=P(f'M0 {HEAD}L0 326C0 194 60 128 {m} 128C{d-60} 128 {d} 194 {d} 326L{d} {HEAD}L{b} {HEAD}L{b} 318C{b} 208 {b-22} 152 {m} 152C{a+22} 152 {a} 208 {a} 318L{a} {HEAD}Z')
    return union(u,P(f'M{st} 34L{st+S} -6L{st+S} {HEAD}L{st} {HEAD}Z')),st+S
def ka_():
    x=292; y=x+S
    left=sub(P(f'M{x+10} 372C{x-36} 466 {x-84} 512 {x-148} 512C58 512 0 424 0 300C0 172 58 84 {x-146} 84C{x-82} 84 {x-34} 130 {x+10} 224Z'),
             P(f'M{x} 346C{x-34} 436 {x-76} 488 {x-124} 488C116 488 {S} 410 {S} 300C{S} 190 118 108 {x-122} 108C{x-70} 108 {x-28} 160 {x} 250Z'))
    # right side: hairline out of the stem, heavy curve, thin again at the bottom, and the round end of the a turned over
    q=y+322
    right=P(f'M{y-10} 330L{y} 356C{y+30} 456 {y+84} 512 {y+162} 512C{y+260} 512 {q} 430 {q} 304C{q} 172 {q-60} 80 {y+168} 80C{y+92} 80 {y+40} 122 {y+40} 182C{y+40} 217 {y+66} 243 {y+100} 243'
            f'C{y+133} 243 {y+157} 219 {y+157} 187C{y+157} 156 {y+134} 133 {y+104} 133C{y+88} 133 {y+79} 141 {y+75} 152C{y+71} 162 {y+61} 160 {y+62} 148C{y+66} 121 {y+112} 101 {y+160} 101'
            f'C{y+206} 101 {q-S} 188 {q-S} 304C{q-S} 418 {q-S-28} 488 {y+148} 488C{y+82} 488 {y+24} 420 {y} 300L{y-10} 280Z')
    return union(left,P(f'M{x} 34L{y} -6L{y} {HEAD}L{x} {HEAD}Z'),right),q
def ra_():
    """thick bow from the top line, hairline waist, and a leg like the leg of k"""
    return P(f'M30 {HEAD}L30 632C122 630 172 566 172 472C172 384 126 326 38 326L6 326C-2 326 -8 321 -8 313C-8 305 -2 302 6 300C54 290 78 238 98 176C126 88 172 -12 298 -12C340 -12 374 -2 398 16L389 35'
             f'C377 29 363 25 347 25C323 25 303 38 289 61C266 99 258 141 240 187C216 249 172 291 114 303C208 314 {172+S} 382 {172+S} 470C{172+S} 558 236 620 176 638L176 {HEAD}Z'),398
