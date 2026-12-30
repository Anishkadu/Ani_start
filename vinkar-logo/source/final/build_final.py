"""The final Vinkar logo: विinkar, the short mark वि and the all-Marathi विणकर.
One idea in all of them: the top line of the Marathi letters is a crochet hook and the round part of व is a ball of yarn.
In विinkar the tip of the hook is also the dot of the i.

Run: python3 build_final.py, then node export_png.js ../../final   (SVG and PNG files in vinkar-logo/final)"""
import os
import letters as L
from letters import *
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.join(os.path.dirname(os.path.dirname(HERE)),'final')
R,HIDE,GAPL,BY=222,52,62,290       # ball radius, part tucked behind the upright, white next to ि, height of the ball's centre
T,W=36,20                          # thickness of hook and thread
TAG=('handmade with love',86,18)   # line under the name: words, letter height, thickness
LILAC,VIOLET,PINK,BUTTER='#DCCBFF','#4F20BC','#FF3385','#FFD45C'
NIGHT,WHITE,ROSE='#3A1490','#FFFFFF','#FF8FC1'                 # for dark backgrounds

# ---------- वि
class Vi:
    def __init__(k):
        s=L.S; k.bx=s+GAPL+R; k.x2=x2=k.bx+R-HIDE; k.end=x2+s
        up=lambda x:P(f'M{x} 34L{x+s} -6L{x+s} {HEAD}L{x} {HEAD}Z')              # hangs from the top line, foot cut at the pen angle
        arch=P(f'M18 {HEAD}L8 656C-14 692 -24 728 -24 768C-24 864 66 918 200 918C{x2*.68:.1f} 918 {x2-44} 816 {x2+44} 682L{x2+26} 671'
               f'C{x2-62} 778 {x2*.69:.1f} 864 236 864C130 864 80 820 80 754C80 718 88 690 102 656L108 {HEAD}Z')
        k.stem=up(x2); k.ink=[up(0),k.stem,arch]; k.disc,k.lines=yarnball(k.bx,BY,R)
    def yarn(k,path,w): return sub(union(k.disc,pen(path,w)),k.lines)
    def leave(k,angle,w):
        """the thread lies on the rim of the ball up to `angle`: path so far, end point, direction, curvature"""
        q=R-w/2; pt=lambda a:(k.bx+q*math.cos(a),BY+q*math.sin(a)); A=math.radians(angle)
        return trace(pt,A-.3,A,3),pt(A),(-math.sin(A),math.cos(A)),1/q

# ---------- thread
def loop(a,y,h=146,wide=1.5,lean=.18,s=2.5):
    """one loop at x=a: the shape a springy thread takes by itself when it is pulled into a loop.
    Path, and point, direction and curvature at both ends"""
    f=lambda t:np.array((a+h/2*wide*(t-2*math.tanh(t))+lean*h/math.cosh(t),y+h/math.cosh(t)))
    def end(t,e=1e-3):
        v=(f(t+e)-f(t-e))/(2*e); w=(f(t+e)-2*f(t)+f(t-e))/e**2; return f(t),v/np.hypot(*v),(v[0]*w[1]-v[1]*w[0])/np.hypot(*v)**3
    return trace(f,-s,s,24),end(-s),end(s)
def under(v,e,y,a,flat,low=None,angle=188,**o):
    """thread from the ball, down under the letters (lowest point at x=low) and into one loop at x=a, like a chain stitch;
    level again from x=flat to x=e"""
    rim,*p=v.leave(angle,W); lp,q0,q1=loop(a,y,**o); mid=((low,y-9),(1,0),1/1500) if low else None
    down=bridge(*p,*mid)+bridge(*mid,*q0)[1:] if low else bridge(*p,*q0,n=16)
    return rim+down[1:]+lp[1:]+bridge(*q1,(flat,y),(1,0),0)[1:]+([(flat+(e-flat)/3,y),(e-(e-flat)/3,y),(e,y)] if e>flat+1 else [])

# ---------- the three logos: layers from back to front
class Logo:
    def __init__(k,v,ink,yarn,hook,text=None): k.v,k.ink,k.yarn,k.hook,k.text=v,ink,yarn,hook,text
    def colour(k,ink=VIOLET,pink=PINK): return [(union(k.yarn,k.text),pink),(k.ink,ink),(k.hook,pink)]
    def solid(k,c,gap=13):
        """one colour: a fine gap keeps the ball apart from the upright in front of it"""
        return [(union(k.ink,k.hook,sub(k.yarn,box(k.v.x2-gap,0,k.v.end+gap,HEAD)),k.text),c)]
def finish(v,letters,hk,end,tag,start,thread,y=-196):
    """tag=True: the thread stops in front of the words, which run from x=start to the end of the name"""
    ink=soften(union(*v.ink,*letters),5,4)
    if not tag: return Logo(v,ink,v.yarn(under(v,end,y,1272,1700,760),W),hk)
    t,h,w=TAG; e=[caption(t,0,0,h,w,z)[1] for z in(0,10)]; cp,_=caption(t,start,y-h/2,h,w,(end-start-e[0])/(e[1]-e[0])*10)      # spaced to end exactly with the name
    return Logo(v,ink,v.yarn(under(v,start-54,y,**thread),W),hk,cp)
def vinkar(tag=True):
    """विinkar; the thread runs on to the words"""
    v=Vi(); g,pos,end=word(dict(i=v.end+146,n=172,k=172,a=70,r=100))
    return finish(v,g,hook(-70,pos['i']+L.S/2+4,t=T),end,tag,1345,dict(a=950,flat=1270,low=665))
def marathi(tag=True):
    """विणकर: all the letters hang from one long hook"""
    v=Vi(); x=v.end; g=[]
    for f,s in((nna_,112),(ka_,84),(ra_,74)): q,adv=f(); x+=s; g.append(move(q,x)); x+=adv
    return finish(v,g,hook(-70,x+20,t=T),x+86,tag,1040,dict(a=745,flat=980,h=136))
OUT_BY=110                         # the short mark: how far the head of the hook stands beyond the letter
def middle_hook(v): return hook(-OUT_BY-66,v.end+OUT_BY,t=T+2)                      # sticks out by the same length on both sides, so the letter is in the middle of its own box
def short():
    """वि alone: the profile picture and every very small place"""
    v=Vi(); return Logo(v,soften(union(*v.ink),5,4),sub(v.disc,v.lines),middle_hook(v))
def in_circle(l,size=1080,share=.82):
    """scale and middle for a square that apps cut into a circle: the letter stands exactly in the middle, with free space all around"""
    g=union(*[p for p,_ in l.colour()]); x=l.v.end/2; q=np.array(g.convex_hull.exterior.coords); far=lambda y:np.hypot(q[:,0]-x,q[:,1]-y).max()
    y=(min(np.arange(300,601,1.),key=far)+(g.bounds[1]+g.bounds[3])/2)/2          # half way between the middle of the circle around it and the middle of its height: looks right in a circle and in a square
    return dict(size=(size,size),k=size/2*share/far(y),centre=(x,y))
CY,RING=428,672
def monogram(w=26):
    """the badge: वि in the middle, with the yarn unwinding from the ball and running once round the letter"""
    v=Vi(); cx=v.end/2; q=lambda t:(cx+RING*math.cos(t),CY+RING*math.sin(t)); rim,p,d,c=v.leave(184,w); u,z=math.radians(-28),math.radians(234)
    path=rim+bridge(p,d,c,q(u),(-math.sin(u),math.cos(u)),1/RING,16)[1:]+trace(q,u,z,14)[1:]
    return Logo(v,soften(union(*v.ink),5,4),v.yarn(path,w),middle_hook(v))
def ring_in_circle(l,size=1080,share=.86): return dict(size=(size,size),k=size/2*share/(RING+13),centre=(l.v.end/2,CY))

# ---------- files
_paths={}
def path(p,*a):
    """the same outline is written on many grounds: worked out once"""
    key=(p.wkb,*a)
    if key not in _paths: _paths[key]=svg(p,*a)
    return _paths[key]
def draw(layers,k,ox,oy): return ''.join(f'<path fill="{c}" d="{path(p,k,ox,oy)}"/>' for p,c in layers)
def bounds(layers): return union(*[p for p,_ in layers]).bounds
def page(name,title,layers,k=.5,margin=40,bg=None,size=None,centre=None):
    """write one SVG; without `size` the page fits the drawing, otherwise the drawing is centred on it"""
    x0,y0,x1,y1=bounds(layers); w,h=size or(round((x1-x0)*k+2*margin),round((y1-y0)*k+2*margin)); cx,cy=centre or((x0+x1)/2,(y0+y1)/2)
    back=f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ''
    open(os.path.join(OUT,name+'.svg'),'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{title}"><title>{title}</title>{back}{draw(layers,k,w/2-cx*k,h/2+cy*k)}</svg>\n')
# grounds: name, colour, and the colours of the logo on it (one colour alone: the drawing for one-colour printing)
ON=(('on-lilac',LILAC,(VIOLET,PINK)),('on-violet',VIOLET,(WHITE,ROSE)),('on-pink',PINK,(WHITE,)),('on-butter',BUTTER,(VIOLET,PINK)),('on-white',WHITE,(VIOLET,PINK)),('black-on-white',WHITE,('#000',)))
CLEAR=(('',(VIOLET,PINK)),('-for-dark',(WHITE,ROSE)),('-black',('#000',)),('-white',(WHITE,)))                 # without a ground
def main():
    os.makedirs(os.path.join(OUT,'on-colour'),exist_ok=True); A,N,M,B='विinkar, handmade with love','विinkar','वि','विणकर, handmade with love'; s,m=short(),monogram()
    paint=lambda l,c:l.colour(*c) if len(c)>1 else l.solid(*c); wide=dict(size=(1800,960)); marathi_=dict(wide,k=.54); tall=dict(size=(1800,1020),k=.56)
    for n,t,l,how in(('logo',A,vinkar(),wide),('logo-no-tagline',N,vinkar(False),wide),('marathi',B,marathi(),marathi_),('marathi-no-tagline','विणकर',marathi(False),marathi_),('vi',M,s,in_circle(s)),('monogram',M,m,ring_in_circle(m))):
        for v,c in CLEAR: page(f'viinkar-{n}{v}',t,paint(l,c))
        for g,bg,c in ON: page(f'on-colour/viinkar-{n}-{g}',t,paint(l,c),bg=bg,**how)
        if n=='logo': page('viinkar-logo-lilac',t,l.colour(),bg=LILAC,**how); page('viinkar-logo-white-background',t,l.colour(),bg=WHITE,**how); page('viinkar-logo-dark',t,l.colour(WHITE,ROSE),bg=NIGHT,**how)
        if n=='marathi': page('viinkar-marathi-lilac',t,l.colour(),bg=LILAC,**tall); page('viinkar-marathi-white-background',t,l.colour(),bg=WHITE,**tall)
        if n=='vi': page('viinkar-profile-picture',t,l.colour(),bg=LILAC,**how)
if __name__=='__main__': main()
