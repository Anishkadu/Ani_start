"""Everything the विinkar branding is drawn with: colours, logos, granny squares, thread icons, yarn letters and Marathi words on the hook.
All functions give SVG markup in pixels (y down). Needs: pip install numpy shapely fonttools uharfbuzz"""
import os, re, sys, math, functools
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0,os.path.join(ROOT,'source','final'))
from build_final import *
import shapely, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen
FONTS=os.path.join(ROOT,'branding','fonts')
n1=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.') if abs(v)>.05 else '0'

# ---------- logos, taken from the finished files
@functools.lru_cache(None)
def _logo(name):
    s=open(os.path.join(ROOT,'final',name+'.svg')).read(); w,h=map(int,re.search(r'width="(\d+)" height="(\d+)"',s).groups())
    return w,h,re.search(r'aria-label="([^"]*)"',s)[1],''.join(re.findall(r'<path[^>]*/>',s))
def recolour(s,ink,pink): return s.replace(f'"{VIOLET}"',f'"{ink}"').replace(f'"{PINK}"',f'"{pink}"')
def logo(name,width,ink=VIOLET,pink=PINK,style='',at=None):
    """one of the files in final/ without its white margin. at=(x,y): a group to put inside another picture (x,y = top left corner)"""
    w,h,label,b=_logo(name); b=recolour(b,ink,pink); k=width/(w-80); H=(h-80)*k
    if at: return f'<g transform="translate({n1(at[0]-40*k)} {n1(at[1]-40*k)}) scale({k:.5f})">{b}</g>'
    return f'<svg viewBox="40 40 {w-80} {h-80}" width="{n1(width)}" height="{n1(H)}" style="display:block;overflow:visible;{style}" role="img" aria-label="{label}">{b}</svg>'      # visible: a box this tight would shave the round ends
def ratio(name): w,h,*_=_logo(name); return (h-80)/(w-80)

# ---------- granny squares
SETS=[((BUTTER,PINK,VIOLET,WHITE),VIOLET),((WHITE,VIOLET,PINK,WHITE),PINK),((PINK,BUTTER,VIOLET,WHITE),WHITE),((VIOLET,WHITE,PINK,WHITE),BUTTER)]
NIGHTSETS=[((BUTTER,PINK,LILAC,WHITE),PINK),((WHITE,ROSE,PINK,WHITE),PINK),((PINK,BUTTER,ROSE,WHITE),WHITE),((LILAC,WHITE,PINK,WHITE),BUTTER)]      # for violet backgrounds
PINKSETS=[((BUTTER,VIOLET,WHITE,WHITE),PINK),((WHITE,BUTTER,VIOLET,WHITE),VIOLET),((VIOLET,WHITE,BUTTER,WHITE),BUTTER),((BUTTER,WHITE,LILAC,WHITE),VIOLET)]        # for hot pink backgrounds
key=lambda ground:'p' if ground=='pink' else 'n' if ground else 'g'                # which squares: False = light, True = violet, 'pink'
def granny(cols,eye):
    """one square, 200 wide, centred on 0,0: every round is made of clusters of three stitches, with an open corner on the diagonal"""
    n=len(cols); t=100/(n+.42); o=''
    for k in range(1,n+1):
        hi=t*(k+.42); lo=hi-t; w=t*.5; e=hi-t*.8; gap=t*.26; step=(2*e-(k-1)*gap)/(3*k-1); d=''
        for side in range(4):
            r=lambda x,y:[(x,y),(-y,x),(-x,-y),(y,-x)][side]
            for i in range(k):
                xs=[-e+(3*i+q)*step+i*gap for q in range(3)]; mid=xs[1]; foot=mid*(lo+w*.15)/hi if k>1 else mid*.3
                for x in xs: a,b=r(foot+(x-foot)*.3,-lo-w*.34),r(x,-hi+w*.52+(w*.1 if x!=mid else 0)); d+=f'M{n1(a[0])} {n1(a[1])}L{n1(b[0])} {n1(b[1])}'
        o+=f'<path d="{d}" stroke="{cols[k-1]}" stroke-width="{n1(w)}"/>'
    return f'<g fill="none" stroke-linecap="round">{o}</g><circle r="{n1(t*.36)}" fill="{eye}"/>'
def defs(night=False): return '<defs>'+''.join(f'<g id="{key(night)}{i}">{granny(*s)}</g>' for i,s in enumerate(dict(g=SETS,n=NIGHTSETS,p=PINKSETS)[key(night)]))+'</defs>'
def one(i,x,y,half,rot=0,night=False): return f'<use href="#{key(night)}{i%4}" transform="translate({n1(x)} {n1(y)})'+(f' rotate({rot})' if rot else '')+f' scale({half/100:.4f})"/>'
def patch(w,h,d,y0=None,down=True,rows=None,shift=0,x0=None,night=False):
    """joined patchwork of squares standing on their points. d = half diagonal. With y0: a border whose last row has its centre on y0, points down or up.
    Without y0: the whole area. Colours repeat every four squares along a row and every four rows, so it can be repeated without a seam."""
    s=1 if down else -1; half=d/math.sqrt(2)*.965; o=''; x0=w/2 if x0 is None else x0; full=y0 is None
    if full: y0=0; s=-1; rows=int(h/d)+2
    for r in range(rows):
        y=y0-s*r*d; first=x0+(d if r%2 else 0); a=math.ceil((-d-first)/(2*d)); b=math.floor((w+d-first)/(2*d))
        for i in range(a,b+1): o+=one(i+2*(r//2)+(r%2)+shift,first+2*d*i,y,half,45,night)
    return o
def picture(w,h,body,style='',label=None):
    a=f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return f'<svg viewBox="0 0 {n1(w)} {n1(h)}" width="{n1(w)}" height="{n1(h)}" style="display:block;{style}" {a}>{body}</svg>'

# ---------- icons drawn with one round thread, in a 200 x 200 box: (d, second colour?)
def _petals(n=6,r=78,b=30,c=100,r0=17):
    o=''
    for i in range(n):
        a=math.radians(i*360/n-90); q=lambda u,v:(c+u*math.cos(a)-v*math.sin(a),c+u*math.sin(a)+v*math.cos(a)); p=[q(r0,0),q(r*.55,-b*1.25),q(r*1.12,-b*1.05),q(r*1.06,0),q(r*1.12,b*1.05),q(r*.55,b*1.25)]
        f=lambda z:f'{n1(z[0])} {n1(z[1])}'; o+=f'M{f(p[0])}C{f(p[1])} {f(p[2])} {f(p[3])}C{f(p[4])} {f(p[5])} {f(p[0])}Z'
    return o
def _twist(y=100,a=25,x0=20,x1=180,k=3):
    o='';m=(x1-x0)/k
    for s in(1,-1):
        o+=f'M{x0} {y+s*a}'
        for i in range(k): z=s*(-1)**i; o+=f'C{n1(x0+m*(i+.42))} {y+z*a} {n1(x0+m*(i+.58))} {y-z*a} {n1(x0+m*(i+1))} {y-z*a}'
    return o+f'M{x0} {y-a}V{y+a}M{x1} {y-a}V{y+a}'
ICONS=dict(
 new=[(_petals(),0),('M100 100h.01',2)],
 shop=[('M46 80H154L166 160Q168 178 150 178H50Q32 178 34 160Z',0),('M70 80V56C70 14 130 14 130 56V80',0),('M88 152C96 147 128 133 128 117C128 102 106 100 100 114C94 100 72 102 72 117C72 133 104 147 112 152',1)],
 order=[('M62 30H138C164 30 180 46 180 72V96C180 122 164 138 138 138H104L66 174V138H62C36 138 20 122 20 96V72C20 46 36 30 62 30Z',0),('M67 84h.01M100 84h.01M133 84h.01',2)],
 love=[('M60 184C76 177 88 169 100 159C132 132 178 106 178 66C178 40 159 24 137 24C119 24 106 35 100 52C94 35 81 24 63 24C41 24 22 40 22 66C22 106 68 132 100 159C112 169 124 177 140 184',0)],
 care=[('M20 66L38 160Q41 176 57 176H143Q159 176 162 160L180 66',0),('M41 104Q55.750 88 70.500 104T100 104T129.500 104T159 104',1),('M76 54h.01M110 34h.01M136 60h.01',2)],
 wring=[(_twist(100,33,16,184),0),('M50 34L150 166M150 34L50 166',1)],
 flat=[('M32 44Q32 32 44 32H156Q168 32 168 44V156Q168 168 156 168H44Q32 168 32 156Z',0),('M64 112H136',1),('M34 88L88 34M34 62L62 34',0)],
 hang=[('M80 48C80 24 120 24 120 48C120 64 100 62 100 82',0),('M100 82L176 136Q190 152 168 156H32Q10 152 24 136Z',0),('M54 44L146 176M146 44L54 176',1)],
 insta=[('M64 28H136C160 28 172 40 172 64V136C172 160 160 172 136 172H64C40 172 28 160 28 136V64C28 40 40 28 64 28Z',0),('M134 100A34 34 0 1 1 66 100A34 34 0 1 1 134 100Z',1),('M141 60h.01',2)],
 wa=[('M28 172L41 134A73 73 0 1 1 68 160Z',0),('M77 78C76 106 92 122 120 122',1),('M76 80L86 68M118 122L130 112',2)],
 mail=[('M40 44H160Q176 44 176 60V140Q176 156 160 156H40Q24 156 24 140V60Q24 44 40 44Z',0),('M34 60L88 103Q100 112 112 103L166 60',1)],
 gift=[('M34 92H166V164Q166 176 154 176H46Q34 176 34 164Z',0),('M24 62H176V92H24Z',0),('M100 62V176',0),('M100 62C84 62 50 58 50 36C50 14 92 18 100 62C108 18 150 14 150 36C150 58 116 62 100 62Z',1)],
)
def icon(name,size,c=VIOLET,c2=PINK,w=12,at=None):
    """thread icon; w = thickness of the thread in the 200 box"""
    if name=='make': b=_making(c,c2,w)
    else: b=''.join(f'<path d="{d}" stroke="{c2 if k else c}"'+(f' stroke-width="{n1(w*1.75)}"' if k==2 else '')+'/>' for d,k in ICONS[name])
    b=f'<g fill="none" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{b}</g>'
    if at: return f'<g transform="translate({n1(at[0])} {n1(at[1])}) scale({size/200:.4f})">{b}</g>'
    return f'<svg viewBox="0 0 200 200" width="{n1(size)}" height="{n1(size)}" style="display:block;flex:none" aria-hidden="true">{b}</svg>'
@functools.lru_cache(None)
def hook_path(): return svg(hook(0,560,y=0,t=50),1,0,0)
MAKE='M14 160C46 184 92 184 118 152C144 118 130 74 98 74C66 74 52 118 78 152C104 184 154 184 186 160'
def _making(c,c2,w):
    """a hook catching a loop of yarn"""
    return (f'<path d="{MAKE}" stroke="{c}"/>'
        f'<g transform="translate(184 16) rotate(131) scale({.29*w/12:.4f})" stroke="none"><path d="{hook_path()}" fill="{c2}"/></g>')

@functools.lru_cache(None)
def icon_middle(name):
    """the middle of what is drawn, in the 200 box: a drawing that stands alone is centred on this, not on its box"""
    b=BoundsPen(None)
    for d,_ in ICONS.get(name,((MAKE,0),)): parse_path(d,b)
    x0,y0,x1,y1=b.bounds
    if name=='make': h=move(affinity.rotate(affinity.scale(hook(0,560,y=0,t=50),.29,-.29,origin=(0,0)),131,origin=(0,0)),184,16).bounds; x0,y0,x1,y1=min(x0-6,h[0]),min(y0-6,h[1]),max(x1+6,h[2]),max(y1+6,h[3])
    return (x0+x1)/2,(y0+y1)/2

# ---------- yarn letters (the letters of "handmade with love", plus k u y s p f g)
def yarn_word(s,xh,w,track,x=0,y=0,space=.58):
    """shape (y up) and width; letters from the logo, others added here in the same way"""
    out=[]; X=x; r=(xh-w)/2; lo,hi,m,asc=y+w/2,y+xh-w/2,y+xh/2,y+xh*1.52
    ln=lambda *q:LineString(q).buffer(w/2,quad_segs=24)
    arc=lambda cx,cy,rx,ry,a,b:[(cx+rx*math.cos(math.radians(t)),cy+ry*math.sin(math.radians(t))) for t in np.linspace(a,b,40)]
    side=dict(L.SIDE,k=(0,.1),u=(0,0),y=(0,0),s=(.07,.07),p=(0,.09),f=(.05,.1),g=(.09,0)); prev=None; k=r*.92
    for ch in s:
        if ch==' ': X+=xh*space; prev=None; continue
        if prev: X+=track-xh*(side.get(prev,(0,0))[1]+side.get(ch,(0,0))[0])
        a=X+w/2; g=None
        if ch=='k': g=[ln((a,lo),(a,asc)),ln((a+1.5*r,hi),(a,m-.12*xh)),ln((a+.52*r,m+.02*xh),(a+1.62*r,lo))]; adv=1.62*r+w
        elif ch=='u': g=[LineString([(a,hi),(a,lo+k)]+arc(a+k,lo+k,k,k,180,360)+[(a+2*k,hi)]).buffer(w/2,quad_segs=24),ln((a+2*k,hi),(a+2*k,lo))]; adv=2*k+w
        elif ch=='y': g=[LineString([(a,hi),(a,lo+k)]+arc(a+k,lo+k,k,k,180,360)+[(a+2*k,hi)]).buffer(w/2,quad_segs=24),LineString([(a+2*k,hi),(a+2*k,lo-.16*xh)]+arc(a+k,lo-.16*xh,k,k*.92,0,-140)).buffer(w/2,quad_segs=24)]; adv=2*k+w
        elif ch=='s': q=r/2; g=[LineString(arc(a+r*.78,hi-q,r*.74,q,28,270)[:-1]+arc(a+r*.78,lo+q,r*.74,q,90,-152)).buffer(w/2,quad_segs=24)]; adv=1.56*r+w
        elif ch=='p': g=[LineString(arc(a+r,m,r,r,0,360)).buffer(w/2,quad_segs=24),ln((a,hi),(a,y-.45*xh))]; adv=2*r+w
        elif ch=='g': g=[LineString(arc(a+r,m,r,r,0,360)).buffer(w/2,quad_segs=24),LineString([(a+2*r,hi),(a+2*r,lo-.16*xh)]+arc(a+r,lo-.16*xh,r,r*.86,0,-140)).buffer(w/2,quad_segs=24)]; adv=2*r+w
        elif ch=='f': q=r*.62; g=[LineString([(a+q,lo),(a+q,asc-q)]+arc(a+2*q,asc-q,q,q,180,80)).buffer(w/2,quad_segs=24),ln((a,hi),(a+2*q,hi))]; adv=2.2*q+w
        if g is not None: n=8/20*w; z=unary_union(g).buffer(n,quad_segs=16).buffer(-n,quad_segs=16); out.append(z)
        else: z,e=caption(ch,X,y,xh,w,0); out.append(z); adv=e-X
        X+=adv; prev=ch
    return unary_union(out),X-x

# ---------- Marathi headings: Rozha One hanging from the crochet hook; every व is a ball of yarn
@functools.lru_cache(None)
def _rozha():
    f=os.path.join(FONTS,'RozhaOne-Regular.ttf'); t=TTFont(f); return t,t.getGlyphSet(),hb.Font(hb.Face(hb.Blob.from_file_path(f)))
def shape_run(text):
    """[(glyph name, x, y)], width, with the font's own Marathi shaping"""
    t,gs,font=_rozha(); b=hb.Buffer(); b.add_str(text); b.guess_segment_properties(); b.language='mr'; hb.shape(font,b); x=0; o=[]; order=t.getGlyphOrder()
    for i,p in zip(b.glyph_infos,b.glyph_positions): o.append((order[i.codepoint],x+p.x_offset,p.y_offset)); x+=p.x_advance
    return o,x
def glyph(name):
    t,gs,_=_rozha(); p=SVGPathPen(gs); gs[name].draw(p); d=p.getCommands(); return P(d) if d else None
VA,DHA='uni0935','uni0927'; MH,MT=550,40            # height of the top line in Rozha One, thickness of the hook on it
def marathi_word(text,tail=142,under=None):
    """(layers, end of the letters, ball) in font units, y up. The hook replaces the top line. ध keeps the gap in its top line (closed, it would
    read as घ), so on a word that begins with ध the hook starts at its upright. under(ball centre, radius) -> thread path to join to the ball"""
    run,_=shape_run(text); ink=[]; dx=0; start=None; ball=None; cuts=[]; end=0
    for i,(name,x,y) in enumerate(run):
        if name==VA:
            dx+=34 if i else 0; cx,cy,r=x+dx+345+46-191,249,191; ink.append(box(x+dx+345,0,x+dx+485,MH)); d,l=yarnball(cx,cy,r); cuts.append((d,l,x+dx)); ball=ball or(cx,cy,r)
        else:
            g=glyph(name)
            if g is None: continue
            g=move(g,x+dx,y)
            if name==DHA and i==0: start=x+dx+404
            ink.append(sub(g,box(-999,MH-11,9999,MH+11)))
        end=max(end,ink[-1].bounds[2])
    last=run[-1][0]; right=end-(20 if last not in('uni0940',) else 0); x0=(start-14) if start else -34
    hk=hook(x0,right+tail,y=MH,t=MT); yarn=None
    for d,l,x in cuts: p=d if under is None or yarn is not None else union(d,under(*ball)); yarn=union(yarn,sub(p,l))
    return [(yarn,PINK),(soften(union(*ink),4,3),VIOLET),(hk,PINK)],right,ball
def shapes_svg(layers,k=1,x=0,y=0,ink=VIOLET,pink=PINK):
    """layers (y up) as SVG paths; x,y = where their origin goes"""
    c={VIOLET:ink,PINK:pink}; return ''.join(f'<path d="{svg(p,k,x,y)}" fill="{c.get(f,f)}"/>' for p,f in layers if p is not None)
def headline(text,words,xh=136,turn=300,gap=60,first=False,drop=0):
    """a Marathi word on the hook whose yarn writes English words below, as in the logo. The words stand at the right; first=True: at the left,
    when the ball sits far to the right. turn = distance from the ball (or from the words) to the loop, drop = lower, to clear signs under the letters. Layers in font units, y up"""
    w=xh*25/136; _,end,(cx,cy,r)=marathi_word(text); g,wd=yarn_word(words,xh,w,xh*.16); y=-(158 if first else 144)-xh/2-drop; q=r-w/2
    rim=lambda a:(cx+q*math.cos(a),cy+q*math.sin(a)); way=lambda a:(-math.sin(a),math.cos(a)); x=40 if first else end-wd
    if first:
        xs=x+wd+50; a0,a1=math.radians(-50),math.radians(-14); lp,q0,q1=loop(xs+turn,y,h=xh*.94)
        path=bridge((xs,y),(1,0),0,*q0)+lp[1:]+bridge(*q1,rim(a0),way(a0),1/q,n=16)[1:]+trace(rim,a0,a1,3)[1:]
    else:
        a0=math.radians(192); lp,q0,q1=loop(cx+turn,y,h=xh*.94)
        path=trace(rim,a0-.3,a0,3)+bridge(rim(a0),way(a0),1/q,*q0,n=16)[1:]+lp[1:]+bridge(*q1,(x-gap,y),(1,0),0)[1:]
    return [(move(g,x,y-xh/2),PINK)]+marathi_word(text,under=lambda *b:pen(path,w))[0]
# Marathi, English, shape of the yarn, background, letters, yarn, squares
WORDS=[('नवीन','new',dict(turn=420),PINK,WHITE,BUTTER,'pink'),('लवकरच','coming soon',dict(xh=112,turn=270),VIOLET,WHITE,ROSE,True),('सवलत','offer',dict(turn=420),BUTTER,VIOLET,PINK,False),
       ('धन्यवाद','thank you',dict(turn=250,first=True),LILAC,VIOLET,PINK,False),('शुभ नववर्ष','happy new year',dict(xh=136,turn=215,first=True,drop=130),PINK,WHITE,BUTTER,'pink'),('दिवाळी','happy diwali',dict(xh=112,turn=300),VIOLET,WHITE,BUTTER,True)]
@functools.lru_cache(None)
def lockup(i): t,e,o,*_=WORDS[i]; return headline(t,e,**o)
def thanks(): return lockup(3)
def fit(layers,width,ink=VIOLET,pink=PINK,at=None,label=''):
    """layers (y up) scaled to a width, as a picture or, with at=(x,y), as a group"""
    x0,y0,x1,y1=bounds([l for l in layers if l[0] is not None]); k=width/(x1-x0); H=(y1-y0)*k; b=shapes_svg(layers,k,-x0*k,y1*k,ink,pink)
    if at: return f'<g transform="translate({n1(at[0])} {n1(at[1])})">{b}</g>'
    return picture(width,H,b,'overflow:visible;',label or None),H
def around(text,R,xh,w,low=False,track=None):
    """yarn letters on a circle, y up, always reading from left to right and the right way up: over the top, or with low=True along the bottom
    (there the letters stand on the outer side). R = radius of the line they stand on"""
    g,wd=yarn_word(text,xh,w,xh*.2 if track is None else track)
    def bend(p):
        q=R-p[:,1] if low else R+p[:,1]; t=(-math.pi/2+(p[:,0]-wd/2)/R) if low else (math.pi/2-(p[:,0]-wd/2)/R); return np.c_[q*np.cos(t),q*np.sin(t)]
    return shapely.transform(g,bend),math.degrees(wd/R)
