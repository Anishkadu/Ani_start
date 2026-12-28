"""Full Marathi wordmark (विणकर). Needs: pip install fonttools uharfbuzz skia-pathops"""
import re
import pathops
from fontTools.svgLib.path import parse_path
from fontTools.pens.svgPathPen import SVGPathPen
from build import *
SIZE,WGHT,BASE,CUT=930,520,745,253   # letters hang from CUT, just below the chain
def P(d): p=pathops.Path(); parse_path(d,p.getPen()); return p
def D(p): s=SVGPathPen(None,ntos=lambda v:f'{v:.1f}'); p.draw(s); return s.getCommands()
def box(x0,y0,x1,y1): return P(f'M{x0} {y0}L{x1} {y0}L{x1} {y1}L{x0} {y1}Z')
def letters(s,left):
    """outlines of s with the font's own headline cut off, ink starting at x=left"""
    c,_=text(s,SIZE,0,BASE,'',WGHT); p=P(re.search(r' d="([^"]*)"',c)[1])
    p=pathops.op(p,box(-500,CUT,6000,2000),pathops.PathOp.INTERSECTION)
    dx=left-p.bounds[0]; q=pathops.Path(); 
    from fontTools.pens.transformPen import TransformPen
    p.draw(TransformPen(q.getPen(),(1,0,0,1,dx,0))); return q
def marathi(y,h,rest=(('ण',58),('क',40),('र',0))):
    n=letters('ण',0); r=n.bounds[2]   # the matra's stem is ण's right-hand stem
    n=letters('ण',94-r); stem=pathops.op(n,box(-20,0,200,2000),pathops.PathOp.INTERSECTION)
    sx=(stem.bounds[0]+stem.bounds[2])/2; sw=stem.bounds[2]-stem.bounds[0]
    arc=P(f'M{sx} 127L{sx} 96C{sx} -44 150 -104 290 -104C450 -104 590 -40 668 78'); arc=pathops.Path(arc)
    arc.stroke(sw,pathops.LineCap.BUTT_CAP,pathops.LineJoin.ROUND_JOIN,4)
    tip=P(f'M668 78L668.1 78'); tip.stroke(sw,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,4)
    tip.convertConicsToQuads(); arc.convertConicsToQuads()
    arc=pathops.op(arc,tip,pathops.PathOp.UNION)
    arc=pathops.op(arc,box(-500,-900,3000,127),pathops.PathOp.INTERSECTION)
    x=716+62; body=[]
    for ch,gap in rest:
        q=letters(ch,x); body.append(D(q)); x=q.bounds[2]+gap
    end=x+10 if rest else 790; x0=-60
    c=f'<path fill="{y}" d="{BOWL}{line(x0,end)}"/><path fill="{h}" d="{HOOK}{D(stem)}{D(arc)}{"".join(body)}"/>'
    return c,x0,end
if __name__=='__main__':
    for n,y,h in(('color',PINK,TEAL),('black','#000','#000'),('white','#fff','#fff')):
        c,a,b=marathi(y,h); save(f'vinkar-marathi-{n}',b-a+120,1190,g(60-a,208,1,c))
    s=f'<rect width="2400" height="1800" fill="#fff"/><rect y="1080" width="1200" height="720" fill="{PINK}"/><rect x="1200" y="1080" width="1200" height="720" fill="{TEAL}"/>'
    for cx,cy,k,y,h in((1200,540,.78,PINK,TEAL),(600,1440,.42,'#fff',GOLD),(1800,1440,.42,GOLD,'#fff')):
        c,a,b=marathi(y,h); s+=g(cx-(a+b)/2*k,cy-387*k,k,c)
    save('vinkar-marathi-sheet',2400,1800,s)
    # वि monogram; ink spans y -150..920
    def vi(y,h,size,k):
        c,a,b=marathi(y,h,()); return g(size/2-(a+b)/2*k,size/2-385*k,k,c)
    for n,y,h in(('color',PINK,TEAL),('black','#000','#000'),('white','#fff','#fff')):
        save(f'vinkar-vi-monogram-{n}',1000,1000,vi(y,h,1000,.84))
    save('vinkar-vi-app-icon',1000,1000,vi('#fff',GOLD,1000,.60),PINK)
    s=''
    for i,(bg,y,h) in enumerate((('#fff',PINK,TEAL),(PINK,'#fff',GOLD),(TEAL,GOLD,'#fff'),(BLUSH,PINK,TEAL))):
        s+=f'<rect x="{i%2*1000}" y="{i//2*1000}" width="1000" height="1000" fill="{bg}"/>'+g(i%2*1000,i//2*1000,1,vi(y,h,1000,.66))
    save('vinkar-vi-sheet',2000,2000,s)
    # fusion wordmark: वि + nkar
    def fusion(y,h):
        t,adv=text('nkar',705,770,BASE,h,600,6); end=770+adv+6
        c,a,_=marathi(y,h,()); c=c.replace(line(a,790),line(a,end)); return c+t,a,end
    for n,y,h in(('color',PINK,TEAL),('black','#000','#000'),('white','#fff','#fff')):
        c,a,b=fusion(y,h); save(f'vinkar-fusion-{n}',b-a+120,1190,g(60-a,208,1,c))
    s=f'<rect width="2400" height="1800" fill="#fff"/><rect y="1080" width="1200" height="720" fill="{PINK}"/><rect x="1200" y="1080" width="1200" height="720" fill="{TEAL}"/>'
    for cx,cy,k,y,h in((1200,540,.78,PINK,TEAL),(600,1440,.4,'#fff',GOLD),(1800,1440,.4,GOLD,'#fff')):
        c,a,b=fusion(y,h); s+=g(cx-(a+b)/2*k,cy-387*k,k,c)
    save('vinkar-fusion-sheet',2400,1800,s)
