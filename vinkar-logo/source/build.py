"""Builds every Vinkar logo SVG. Needs: pip install fonttools uharfbuzz"""
import math, os
import uharfbuzz as hb
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.dirname(HERE)
PINK,TEAL,GOLD,BLUSH='#D4145A','#0B3B40','#FFB52E','#FFEFF3'

# ---------- text to outlines
_face=hb.Face(hb.Blob.from_file_path(os.path.join(HERE,'Baloo2.ttf')))
def text(s,size,x,y,fill,wght=600,track=0,anchor='start'):
    f=hb.Font(_face); f.set_variations({'wght':wght}); k=size/_face.upem
    b=hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(f,b,{})
    adv=sum(p.x_advance for p in b.glyph_positions)*k+track*(len(b.glyph_infos)-1)
    if anchor=='middle': x-=adv/2
    d=[];cx=x
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        ox,oy=cx+p.x_offset*k,y-p.y_offset*k
        P=lambda a,c:f'{ox+a*k:.1f} {oy-c*k:.1f}'
        fn=hb.DrawFuncs()
        fn.set_move_to_func(lambda a,c,_:d.append('M'+P(a,c)))
        fn.set_line_to_func(lambda a,c,_:d.append('L'+P(a,c)))
        fn.set_quadratic_to_func(lambda a,c,e,g,_:d.append('Q'+P(a,c)+' '+P(e,g)))
        fn.set_cubic_to_func(lambda a,c,e,g,h,j,_:d.append('C'+P(a,c)+' '+P(e,g)+' '+P(h,j)))
        fn.set_close_path_func(lambda _:d.append('Z'))
        f.draw_glyph(i.codepoint,fn); cx+=p.x_advance*k+track
    return f'<path fill="{fill}" d="{"".join(d)}"/>',adv

# ---------- chain stitch along a path
def bez(p,n=200):
    out=[]
    for i in range(0,len(p)-1,3):
        a,b,c,e=p[i:i+4]
        for j in range(n+1):
            if i and not j: continue
            t=j/n;u=1-t
            out.append(tuple(u**3*a[k]+3*u*u*t*b[k]+3*u*t*t*c[k]+t**3*e[k] for k in(0,1)))
    return out
def warp(pts):
    L=[0]
    for a,b in zip(pts,pts[1:]): L.append(L[-1]+math.dist(a,b))
    def at(s,o):
        s0=min(max(s,0),L[-1]); i=1
        while i<len(L)-1 and L[i]<s0:i+=1
        a,b=pts[i-1],pts[i]; l=L[i]-L[i-1]; tx,ty=(b[0]-a[0])/l,(b[1]-a[1])/l
        r=s-L[i-1]
        return a[0]+tx*r-ty*o, a[1]+ty*r+tx*o
    return at,L[-1]
def closed(q):
    n=len(q); d=f'M{q[0][0]:.1f} {q[0][1]:.1f}'
    for i in range(n):
        a,b,c,e=q[i-1],q[i],q[(i+1)%n],q[(i+2)%n]
        d+='C'+' '.join(f'{v:.1f}' for v in(b[0]+(c[0]-a[0])/6,b[1]+(c[1]-a[1])/6,c[0]-(e[0]-b[0])/6,c[1]-(e[1]-b[1])/6,c[0],c[1]))
    return d+'Z'
def rounded(P,R,n=8):
    out=[]
    for i,(x,y) in enumerate(P):
        def to(q):
            l=math.dist((x,y),q); r=min(R[i],l/2); return x+(q[0]-x)*r/l,y+(q[1]-y)*r/l
        a,c=to(P[i-1]),to(P[(i+1)%len(P)])
        out+=[((1-t)**2*a[0]+2*t*(1-t)*x+t*t*c[0],(1-t)**2*a[1]+2*t*(1-t)*y+t*t*c[1]) for t in(j/n for j in range(n+1))]
    return out
def chain(ctrl,H=52,pitch=68,gap=11,lean=34):
    """interlocking heart-shaped stitches, separated by one even cut"""
    at,L=warp(bez(ctrl)); n=round((L-lean)/pitch); p=(L-lean+gap)/n; w=p-gap; d=''
    P=[(0,0),(lean,-H),(lean+w,-H),(w,0),(lean+w,H),(lean,H)]; R=[8,26,26,5,26,26]
    q=[]
    R=rounded(P,R)
    for a,b in zip(R,R[1:]+R[:1]):      # subdivide so stitches bend with the curve
        m=max(1,int(math.dist(a,b)/6)); q+=[(a[0]+(b[0]-a[0])*j/m,a[1]+(b[1]-a[1])*j/m) for j in range(m)]
    for i in range(n):
        pts=[at(i*p+x,o) for x,o in q]
        d+='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in pts)+'Z'
    return d
def line(x1,x0): return chain([(x0,190),(x0+(x1-x0)/3,190),(x0+(x1-x0)*2/3,190),(x1,190)])
BOWL=chain([(690,408),(580,336),(430,314),(330,364),(186,436),(186,616),(330,688),(430,738),(580,716),(690,640)])
# crochet hook: straight shaft, throat cut on the left, rounded head
HOOK=('M632 253 L716 253 L716 842 C716 890 698 920 667 920 C630 920 602 884 600 834 '
      'C599 812 616 806 627 821 C637 835 652 838 660 827 C668 815 661 800 648 786 C637 774 632 762 632 746 Z')
def mark(yarn,hook,x1=850): return f'<path fill="{hook}" d="{HOOK}"/><path fill="{yarn}" d="{line(150,x1)}"/>'.replace('<path',f'<path fill="{yarn}" d="{BOWL}"/><path',1)
def small(yarn,hook):   # favicon cut: no stitches
    return (f'<g fill="none" stroke="{yarn}" stroke-width="104" stroke-linecap="round"><path d="M665 400C540 310 400 310 320 362C200 436 200 604 320 678C400 728 540 720 665 640"/></g>'
            f'<path fill="{hook}" stroke="{hook}" stroke-width="16" d="{HOOK.replace('253','200')}"/><path stroke="{yarn}" stroke-width="104" stroke-linecap="round" d="M180 190H820"/>')
def g(x,y,s,c): return f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.4f})">{c}</g>'
def save(n,w,h,c,bg=None):
    r=f'<rect width="{w:.0f}" height="{h:.0f}" fill="{bg}"/>' if bg else ''
    open(f'{OUT}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" role="img"><title>Vinkar</title>{r}{c}</svg>')

def wordmark(y,h,t):
    c,adv=text('inkar',705,792,745,t,600,6)
    end=792+adv+6
    return mark(y,h,end)+c, end      # one chain runs over the whole word
if __name__=='__main__':
    for n,y,h in(('color',PINK,TEAL),('black','#000','#000'),('white','#fff','#fff')):
        c,w=wordmark(y,h,h); save(f'vinkar-wordmark-{n}',w-150+120,910,g(-90,-73,1,c))
        save(f'vinkar-monogram-{n}',1000,1000,g(0,-27,1,mark(y,h)))
    save('vinkar-app-icon',1000,1000,g(150,119,.70,mark('#fff',GOLD)),PINK)
    save('vinkar-favicon',1000,1000,'<rect width="1000" height="1000" rx="220" fill="%s"/>'%PINK+g(80,73,.84,small('#fff',GOLD)))
    # presentation sheet
    W,H=2400,1800; s=f'<rect width="{W}" height="{H}" fill="#fff"/>'
    c,w=wordmark(PINK,TEAL,TEAL); k=.72; s+=g(1200-(w+150)*k/2,150,k,c)
    s+=f'<rect y="1000" width="800" height="800" fill="{PINK}"/><rect x="800" y="1000" width="800" height="800" fill="{BLUSH}"/><rect x="1600" y="1000" width="800" height="800" fill="{TEAL}"/>'
    s+=g(100,1084,.6,mark('#fff',GOLD))+g(900,1084,.6,mark(PINK,TEAL))
    c,w=wordmark(GOLD,'#fff','#fff'); s+=g(2000-(w+150)*.265/2,1260,.265,c)
    save('vinkar-logo-sheet',W,H,s)
