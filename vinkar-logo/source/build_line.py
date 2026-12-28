"""Line logo: monoline वि + typewriter 'nkar' on one headline that ends in a crochet hook.
Needs: pip install fonttools uharfbuzz skia-pathops"""
import re, build, pathops
from fontTools.pens.transformPen import TransformPen
from build import *
from build_marathi import P,D,box
MADDER,INK,CREAM='#A8434A','#1F1A1A','#F3EADB'
TOP,BASE,T=200,500,20          # headline centre, baseline, line weight
def out(s,size,wt=0,track=0):
    keep=build._face; build._face=hb.Face(hb.Blob.from_file_path(os.path.join(HERE,'CutiveMono.ttf')))
    try: svg,adv=text(s,size,0,0,'',400,track)
    finally: build._face=keep
    p=P(re.search(r' d="([^"]*)"',svg)[1]); p.simplify()
    if wt:                       # embolden to match the line weight
        o=pathops.Path(p); o.stroke(wt,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,4); o.convertConicsToQuads(); p=pathops.op(p,o,pathops.PathOp.UNION)
    return p,adv
def move(p,dx,dy): q=pathops.Path(); p.draw(TransformPen(q.getPen(),(1,0,0,1,dx,dy))); return q
def line_(d,w=T,cap=pathops.LineCap.BUTT_CAP):
    p=P(d); p.stroke(w,cap,pathops.LineJoin.ROUND_JOIN,4); p.convertConicsToQuads(); return p
def union(*ps):
    r=ps[0]
    for p in ps[1:]: r=pathops.op(r,p,pathops.PathOp.UNION)
    return r
SPLIT=372
VI=union(line_(f'M0 {TOP}L{SPLIT} {TOP}'),line_(f'M48 {TOP}L48 {BASE}'),line_(f'M340 {TOP}L340 {BASE}'),
         line_(f'M48 {TOP}C48 108 104 62 182 62C268 62 332 116 340 {TOP}'),
         line_('M340 318C304 276 268 262 232 262C172 262 132 304 132 356C132 410 172 450 230 450C278 450 314 428 340 388'))
def nkar():
    size=530; x=414; ps=[]
    for ch,gap in(('n',28),('k',24),('a',26),('r',0)):
        p,_=out(ch,size); p=move(p,x-p.bounds[0],BASE); 
        if ch=='k':              # ascender hangs from the headline
            sx=[c for c in (p.bounds,)][0]
            stem=pathops.op(p,box(x-5,BASE-250,x+200,BASE-245),pathops.PathOp.INTERSECTION).bounds
            p=pathops.op(p,box(x-50,BASE-248,x+600,BASE+50),pathops.PathOp.INTERSECTION)
            p=union(p,box(stem[0],TOP,stem[2],BASE-240))
        ps.append(p); x=p.bounds[2]+gap
    return ps
def hook(E): a,b=TOP-T/2,TOP+T/2; return P(
    f'M{SPLIT-2} {a}L{E+8} {a}C{E+26} {a} {E+32} {a+9} {E+44} {a+11}C{E+58} {a+13} {E+64} {a+3} {E+57} {a-8}'
    f'C{E+50} {a-19} {E+60} {a-27} {E+73} {a-22}C{E+100} {a-12} {E+118} {a+4} {E+112} {a+17}C{E+107} {b+3} {E+88} {b} {E+64} {b}L{SPLIT-2} {b}Z')
def ball(cx,cy,r):
    c=P(f'M{cx-r} {cy}C{cx-r} {cy-.552*r} {cx-.552*r} {cy-r} {cx} {cy-r}C{cx+.552*r} {cy-r} {cx+r} {cy-.552*r} {cx+r} {cy}C{cx+r} {cy+.552*r} {cx+.552*r} {cy+r} {cx} {cy+r}C{cx-.552*r} {cy+r} {cx-r} {cy+.552*r} {cx-r} {cy}Z')
    X=lambda q:' '.join(f'{cx+a*r:.1f} {cy+b*r:.1f}' for a,b in q)
    for q in ([(-.8,-.8),(0,-.72),(.72,-.1),(.72,.85)],[(-1.05,-.45),(-.28,-.45),(.36,.15),(.38,1.05)],[(-1.1,-.05),(-.5,-.05),(0,.4),(0,1.1)],
              [(0,-1.1),(.18,-.95),(.34,-.78),(.44,-.56)],[(1.1,-.38),(.85,-.4),(.62,-.34),(.46,-.24)],[(1.1,.06),(.95,.02),(.8,.04),(.70,.12)]):
        c=pathops.op(c,line_(f'M{X(q[:1])}C{X(q[1:])}',r*.055,pathops.LineCap.ROUND_CAP),pathops.PathOp.DIFFERENCE)
    return c
def logo(m,i,yarn,tag=None,cut=False):
    ps=nkar(); E=ps[-1].bounds[2]+18; h=hook(E); cx=(ps[2].bounds[0]+ps[2].bounds[2])/2+34; b=ball(cx,TOP-26,84)
    if cut:                      # one-colour: clear a gap around the headline so it stays visible
        gap=pathops.Path(h); gap.stroke(20,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,4); gap.convertConicsToQuads()
        b=pathops.op(b,union(h,gap),pathops.PathOp.DIFFERENCE)
    p=lambda c,*q:f'<path fill="{c}" d="{"".join(D(k) for k in q)}"/>'
    s=p(yarn,b)+p(m,VI)+p(i,h)+''.join(p(i,q) for q in ps)
    if tag:
        t,_=out(tag,62,2.2,15); w=E+112; s+=p(i,move(t,w/2-(t.bounds[0]+t.bounds[2])/2,632))
    return s,E+112
def icon(m,yarn):
    b=ball(436,430,70); return f'<path fill="{m}" d="{D(VI)}"/><path fill="{yarn}" d="{D(b)}"/>'
if __name__=='__main__':
    for n,a in(('color',(MADDER,INK,MADDER)),('black',('#000',)*3),('white',('#fff',)*3)):
        mono=n!='color'
        for t,tag,h in(('',None,600),('-tagline','HANDMADE CROCHET',720)):
            c,w=logo(*a,tag,mono); save(f'vinkar-line{t}-{n}',w+80,h,g(40,30,1,c))
    for n,a in(('color',(MADDER,INK)),('black',('#000','#000')),('white',('#fff','#fff'))):
        save(f'vinkar-line-icon-{n}',1000,1000,g(500-253*1.6,500-276*1.6,1.6,icon(*a)))
    save('vinkar-line-app-icon',1000,1000,g(500-253*1.2,500-276*1.2,1.2,icon(MADDER,INK)),CREAM)
    paper=('<filter id="p" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".02 .06" numOctaves="4" seed="7"/>'
           '<feColorMatrix values="0 0 0 0 .62  0 0 0 0 .50  0 0 0 0 .34  0 0 0 1.5 -.62"/></filter>')
    o=f'{paper}<rect width="2400" height="1700" fill="{CREAM}"/><rect width="2400" height="1060" filter="url(#p)" opacity=".3"/>'
    c,w=logo(MADDER,INK,MADDER,'HANDMADE CROCHET'); k=1.28; o+=g(1200-w/2*k,520-340*k,k,c)
    for i,(bg,a,cut) in enumerate(((INK,(CREAM,CREAM,'#D0666B'),False),(MADDER,(CREAM,CREAM,CREAM),True),('#fff',(MADDER,INK,MADDER),False))):
        o+=f'<rect x="{i*800}" y="1060" width="800" height="640" fill="{bg}"/>'; c,w=logo(*a,None,cut); k=.4; o+=g(i*800+400-w/2*k,1380-280*k,k,c)
    save('vinkar-line-sheet',2400,1700,o)
