"""Three clean, flat Vinkar logos: A thread script, B elegant serif, C modern sans.
Needs: pip install fonttools uharfbuzz skia-pathops"""
import re, build, pathops
from fontTools.pens.transformPen import TransformPen
from build import *
from build_marathi import P,D
from build_thread import fat,T,sh,stick,MAIN,BOWL,HUMP,KARM,KLEG,AOVAL,ADOWN,SY,BASE,OX,K,SH
import build_signature
from build_signature import ramp
stroke=lambda c,w:P(build_signature.stroke(c,w))
DIFF=pathops.PathOp.DIFFERENCE; RC=pathops.LineCap.ROUND_CAP; BC=pathops.LineCap.BUTT_CAP
def union(*ps):
    r=pathops.Path()
    for p in ps: r=pathops.op(r,p,pathops.PathOp.UNION)
    return r
def sub(a,*b): return pathops.op(a,union(*b),DIFF)
def aff(p,*m): q=pathops.Path(); p.draw(TransformPen(q.getPen(),m)); return q
def ln(d,w,cap=RC): p=P(d); p.stroke(w,cap,pathops.LineJoin.ROUND_JOIN,4); p.convertConicsToQuads(); return p
def grow(p,w): q=pathops.Path(p); q.stroke(2*w,RC,pathops.LineJoin.ROUND_JOIN,4); q.convertConicsToQuads(); return union(p,q)
def type_(s,font,size,x,y,track=0,anchor='start'):
    keep=build._face; build._face=hb.Face(hb.Blob.from_file_path(os.path.join(HERE,font)))
    try: svg,_=text(s,size,0,0,'',400,track)
    finally: build._face=keep
    p=P(re.search(r' d="([^"]*)"',svg)[1]); p.simplify(); b=p.bounds
    return aff(p,1,0,0,1,x-(b[0] if anchor=='start' else (b[0]+b[2])/2 if anchor=='middle' else b[2]),y)
def disc(x,y,r): k=.5523*r; return P(f'M{x-r} {y}C{x-r} {y-k} {x-k} {y-r} {x} {y-r}C{x+k} {y-r} {x+r} {y-k} {x+r} {y}C{x+r} {y+k} {x+k} {y+r} {x} {y+r}C{x-k} {y+r} {x-r} {y+k} {x-r} {y}Z')
def yarnball(cx,cy,r,ring,band,tail=None):
    """outlined ball: one bundle of strands sweeping over another"""
    X=lambda q:f'M{cx+q[0][0]*r:.1f} {cy+q[0][1]*r:.1f}C'+' '.join(f'{cx+a*r:.1f} {cy+b*r:.1f}' for a,b in q[1:])
    front=[[(-1.0,.18),(-.62,-.42),(-.02,-.82),(.62,-.84)],[(-.92,.52),(-.52,-.12),(.12,-.52),(.9,-.52)],[(-.70,.80),(-.36,.26),(.22,-.16),(1.02,-.14)]]
    back=[[(-.16,.40),(.02,.62),(.12,.84),(.14,1.05)],[(.16,.18),(.36,.42),(.48,.70),(.50,.95)],[(.52,.02),(.68,.24),(.78,.44),(.82,.62)]]
    inner=disc(cx,cy,r-ring*.4)
    s=pathops.op(union(*[ln(X(q),band) for q in front+back]),inner,pathops.PathOp.INTERSECTION)
    out=union(sub(disc(cx,cy,r),disc(cx,cy,r-ring)),s)
    return union(out,ln(tail,ring)) if tail else out

def seg(x0,y0,x1,y1): return [(x0+(x1-x0)*t/3,y0+(y1-y0)*t/3) for t in range(4)]
def nkr(x,top=200,base=500):
    """pen paths for ण क र; the stem of क is returned separately"""
    m=lambda dx,q:[(x+dx+a,b) for a,b in q]
    na=[m(0,[(0,top),(0,270),(-4,316),(6,352),(20,398),(100,398),(114,352),(124,316),(120,270),(120,top)]),m(0,seg(210,top,210,base))]
    k=300; ka=[m(k,[(130,326),(96,284),(66,274),(36,276),(-24,280),(-46,326),(-44,366),(-42,416),(-6,446),(36,444),(82,442),(112,414),(130,382)]),
               m(k,[(130,344),(156,296),(196,274),(232,280),(286,290),(300,340),(290,386),(280,432),(238,446),(206,424)])]
    e=k+398; ra=[m(e,[(84,top),(122,250),(118,334),(20,330),(6,329),(-6,326),(-14,320)]),m(e,[(34,332),(58,400),(100,462),(148,500)])]
    return na,ka,m(k,seg(130,top,130,base)),ra,x+e+206
# ---------- A: one line of thread, and the stem of k is the crochet hook
def A():
    e=1.5; f=lambda c:fat(c,extra=e,cap=RC)
    hump=T((38,82))+HUMP[1:]; oval=AOVAL[:-1]+sh(24,(546,92)); R=sh(34,(696,78),(704,132),(734,172),(772,170),(814,168),(808,118),(846,112),(886,106),(910,136),(922,176))
    thread=union(f([(-26,214),(100,190),(260,206),(402,186)]),*[f(c) for c in(MAIN,BOWL,hump,KARM,KLEG,oval,ADOWN,R)])
    hk,end=stick(400); kx,ky=T((262,0))[0]
    # stand the hook upright, head at the top, leaning with the script
    hook=aff(hk,SH*1.0,-1.0,1.42,0,kx-SH*150-1.42*SY,ky+150)
    return sub(thread,grow(hook,8)),hook
def A_mr():
    """the crochet hook is the headline and the letters hang from it. (A hook standing in क would read as the vowel sign े.)"""
    e=1.5; f=lambda c:fat(c,extra=e,cap=RC); na,ka,ks,ra,end=nkr(444)
    main=MAIN[:7]+[(270,58),(340,112),(340,SY),(340,300),(340,400),(340,500)]
    hook,_=stick(end+20)
    return sub(union(*[f(c) for c in(main,BOWL,*na,*ka,ks,*ra)]),grow(hook,7)),hook,end
# ---------- B: high-contrast letters; the bowl of व is a yarn ball
def Bb():
    s=[stroke([(-6,204),(120,198),(260,198),(424,200)],ramp((0,6),(.1,13),(.9,13),(1,6))),
       ln('M58 200L58 500',37,BC),ln('M362 200L362 500',37,BC),ln('M30 496L86 496',8),ln('M334 496L390 496',8),
       stroke([(58,206),(52,96),(112,34),(200,38),(296,42),(352,110),(364,200)],ramp((0,37),(.28,12),(.6,34),(1,10)))]
    n=type_('nkar','Elsie.ttf',412,414,500,2)
    b=yarnball(246,366,101,11,9.5,'M262 464C312 492 270 540 214 534C150 527 120 560 158 580C190 596 232 584 262 574')
    return union(*s,n),b,n.bounds[2]
def B_mr():
    na,ka,ks,ra,end=nkr(470); w=lambda t,dx,dy:9+28*abs(dy)**1.6
    s=[stroke([(-6,204),(300,197),(700,197),(end,200)],ramp((0,6),(.05,13),(.95,13),(1,6)))]
    s+=[ln(f'M{x} 200L{x} 500',37,BC) for x in(58,362,na[1][0][0],ks[0][0])]+[ln(f'M{x-28} 496L{x+28} 496',8) for x in(58,362,na[1][0][0],ks[0][0])]
    s+=[stroke([(58,206),(52,96),(112,34),(200,38),(296,42),(352,110),(364,200)],ramp((0,37),(.28,12),(.6,34),(1,10)))]
    s+=[stroke(na[0],w),*[stroke(c,w) for c in ka],stroke(ra[0],w),stroke(ra[1],ramp((0,22),(.5,34),(1,15)))]
    top=P(f'M400 100L{end+60} 100L{end+60} 198L400 198Z')      # nothing pokes above the headline
    return union(sub(union(*s[1:]),top),s[0]),yarnball(246,366,101,11,9.5,'M262 464C312 492 270 540 214 534C150 527 120 560 158 580C190 596 232 584 262 574'),end
# ---------- C: bold name, light word, one colour
def C():
    w=46
    s=union(ln('M0 206L402 206',w,BC),ln('M52 206L52 500',w,BC),ln('M344 206L344 500',w,BC),ln('M52 214C52 112 104 62 184 62C274 62 340 118 344 214',w,BC))
    s=sub(s,P('M-60 214L29 214L29 100L-60 100Z')) if False else s
    b=yarnball(218,378,112,20,11,None)
    n=type_('nkar','Poppins-SemiBold.ttf',372,410,500,-4); x=n.bounds[2]+22
    c=type_('crochet','Poppins-Light.ttf',372,x,500,-6)
    return union(s,b,n),c,c.bounds[2]
def C_mr():
    w=46; na,ka,ks,ra,end=nkr(448)
    path=lambda c:'M%f %fC'%c[0]+' '.join('%f %f'%z for z in c[1:])
    n=union(ln(f'M380 206L{end-4} 206',w,BC),*[ln(path(c),w,BC) for c in(*na,*ka,ks,*ra)])
    s=union(ln('M0 206L402 206',w,BC),ln('M52 206L52 500',w,BC),ln('M344 206L344 500',w,BC),ln('M52 214C52 112 104 62 184 62C274 62 340 118 344 214',w,BC),yarnball(218,378,112,20,11),n)
    c=type_('crochet','Poppins-Light.ttf',372,n.bounds[2]+18,500,-6)
    return s,c,c.bounds[2]
am,amh,amx=A_mr(); bm,bmb,bmx=B_mr(); cm,cml,cmx=C_mr()
a_,ah=A(); b_,bb,bx=Bb(); c_,cl,cx=C()
p=lambda c,*q:f'<path fill="{c}" d="{"".join(D(k) for k in q)}"/>'
TA=T((560,0))[0][0]+20
def logo(kind,mr,c,tag=True):
    """kind A/B/C, mr: full Marathi, c: colours"""
    if kind=='A':
        t,h=(am,amh) if mr else (a_,ah); x=amx-240 if mr else TA
        o=p(c[0],t)+p(c[1],h); y=type_('crochet','Elsie.ttf',74,x,632,3); k=c[0]
    elif kind=='B':
        t,h,x=(bm,bmb,bmx) if mr else (b_,bb,bx)
        o=p(c[0],t)+p(c[1],h); y=type_('crochet','Poppins-SemiBold.ttf',62,x,592,3,'end'); k=c[1]
    else:
        t,h,x=(cm,cml,cmx) if mr else (c_,cl,cx)
        o=p(c[0],t)+p(c[0],h); y=type_('HANDMADE WITH LOVE','Poppins-Light.ttf',62,x/2,642,14,'middle'); k=c[0]
    b=union(t,h,y).bounds if tag else union(t,h).bounds
    return o+(p(k,y) if tag else ''),b
if __name__=='__main__':
    CREAM,BLUSH,MIST='#FFF6E9','#FFDCE6','#F8F3FF'; GRAPE,CORAL,PLUM,PINK,CHERRY='#7B4DDB','#FF6F61','#3B2163','#F0679E','#C9134F'
    COL=dict(A=(GRAPE,CORAL),B=(PLUM,PINK),C=(CHERRY,)); NAME=dict(A='script',B='serif',C='modern'); BG=dict(A=CREAM,B=MIST,C=BLUSH); o=''
    for i,k in enumerate('ABC'):
        for j,mr in enumerate((0,1)):
            nm=f"vinkar-{NAME[k]}{'-marathi' if mr else ''}"
            for v,c,tag in(('color',COL[k],1),('black',('#000',)*2,1),('white',('#fff',)*2,1),('no-text-color',COL[k],0)):
                x,b=logo(k,mr,c,tag); save(f'{nm}-{v}',b[2]-b[0]+100,b[3]-b[1]+100,g(50-b[0],50-b[1],1,x))
            x,b=logo(k,mr,COL[k]); z=min(1180/(b[2]-b[0]),1.05)
            o+=f'<rect x="{j*1500}" y="{i*900}" width="1500" height="900" fill="{BG[k]}"/>'+g(j*1500+750-(b[0]+b[2])/2*z,i*900+450-(b[1]+b[3])/2*z,z,x)
    save('vinkar-simple-sheet',3000,2700,o)
