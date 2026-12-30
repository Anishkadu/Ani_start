"""The parts of the logos and Marathi headings one by one, so that they can move: each letter, the hook, the ball, and the line the yarn is
written along. Font units, y pointing down (ready for SVG). Used by build_film.py"""
from pieces import *
from build_final import W as THREAD
def line_d(q): return 'M'+'L'.join(f'{n1(x)} {n1(-y)}' for x,y in q)
def curve_d(c): return 'M'+f'{n1(c[0][0])} {n1(-c[0][1])}'+''.join('C'+' '.join(f'{n1(x)} {n1(-y)}' for x,y in c[i:i+3]) for i in range(1,len(c)-1,3))
def length(q): return sum(math.dist(a,b) for a,b in zip(q,q[1:]))
def shape(p): return svg(p,1,0,0)
def pen_lines(ch,X,y,xh,w):
    """the line a pen follows to write one yarn letter: strokes in writing order, dot of the i, width. Same shapes as caption() and yarn_word()"""
    r=(xh-w)/2; a=X+w/2; lo,hi,m,asc=y+w/2,y+xh-w/2,y+xh/2,y+xh*1.52; k=r*.92; c=a+r
    arc=lambda cx,cy,rx,ry,s,e:[(cx+rx*math.cos(math.radians(t)),cy+ry*math.sin(math.radians(t))) for t in np.linspace(s,e,max(8,int(abs(e-s)/4)))]
    ring=arc(c,m,r,r,40,400); arch=lambda x,k:[(x,hi-k)]+arc(x+k,hi-k,k,k,180,0)+[(x+2*k,lo)]; dot=None
    if ch=='c': g=[arc(c,m,r,r,48,312)]; adv=2*r*.93
    elif ch=='o': g=[ring]; adv=2*r
    elif ch=='a': g=[ring,[(c+r,hi),(c+r,lo)]]; adv=2*r
    elif ch=='d': g=[ring,[(c+r,asc),(c+r,lo)]]; adv=2*r
    elif ch=='e': z=.02*xh; q=math.degrees(math.asin(z/r)); g=[[(c-r*math.cos(math.radians(q)),m-z)]+arc(c,m,r,r,-q,301)]; adv=2*r
    elif ch=='r': g=[[(a,hi),(a,lo)],[(a,m)]+arc(a+k,m,k,r,180,72)]; adv=r*1.2
    elif ch=='h': g=[[(a,asc),(a,lo)],arch(a,k)]; adv=2*k
    elif ch=='n': g=[[(a,hi),(a,lo)],arch(a,k)]; adv=2*k
    elif ch=='m': k=r*.80; g=[[(a,hi),(a,lo)],arch(a,k),arch(a+2*k,k)]; adv=4*k
    elif ch=='t': k=r*.62; g=[[(a+k,y+xh*1.34),(a+k,lo+k)]+arc(a+2*k,lo+k,k,k,180,285),[(a,hi),(a+2.1*k,hi)]]; adv=2.2*k
    elif ch=='l': g=[[(a,asc),(a,lo)]]; adv=0
    elif ch=='i': g=[[(a,hi),(a,lo)]]; dot=(a,y+xh*1.37,w*.64); adv=0
    elif ch=='v': k=r*.94; g=[[(a,hi),(a+k,lo),(a+2*k,hi)]]; adv=2*k
    elif ch=='w': k=r*.74; g=[[(a,hi),(a+k,lo),(a+2*k,hi),(a+3*k,lo),(a+4*k,hi)]]; adv=4*k
    elif ch=='k': g=[[(a,asc),(a,lo)],[(a+1.5*r,hi),(a,m-.12*xh)],[(a+.52*r,m+.02*xh),(a+1.62*r,lo)]]; adv=1.62*r
    elif ch=='u': g=[[(a,hi),(a,lo+k)]+arc(a+k,lo+k,k,k,180,360)+[(a+2*k,hi)],[(a+2*k,hi),(a+2*k,lo)]]; adv=2*k
    elif ch=='y': g=[[(a,hi),(a,lo+k)]+arc(a+k,lo+k,k,k,180,360)+[(a+2*k,hi)],[(a+2*k,hi),(a+2*k,lo-.16*xh)]+arc(a+k,lo-.16*xh,k,k*.92,0,-140)]; adv=2*k
    elif ch=='s': q=r/2; g=[arc(a+r*.78,hi-q,r*.74,q,28,270)[:-1]+arc(a+r*.78,lo+q,r*.74,q,90,-152)]; adv=1.56*r
    elif ch=='p': g=[[(a,hi),(a,y-.45*xh)],arc(c,m,r,r,180,-180)]; adv=2*r
    elif ch=='g': g=[ring,[(a+2*r,hi),(a+2*r,lo-.16*xh)]+arc(a+r,lo-.16*xh,r,r*.86,0,-140)]; adv=2*r
    elif ch=='f': q=r*.62; g=[arc(a+2*q,asc-q,q,q,80,180)+[(a+q,lo)],[(a,hi),(a+2*q,hi)]]; adv=2.2*q
    return g,dot,adv+w
def written(s,xh,w,track,x=0,y=0,logo=False):
    """[letter: strokes with their lengths, finished shape], and the width. logo=True: spaced as the line under the logo, else as yarn_word()"""
    side=L.SIDE if logo else dict(L.SIDE,k=(0,.1),u=(0,0),y=(0,0),s=(.07,.07),p=(0,.09),f=(.05,.1),g=(.09,0)); X=x; prev=None; out=[]
    for i,ch in enumerate(s):
        if ch==' ': X+=xh*.58+(track if logo else 0); prev=None; continue
        if prev: X+=track-xh*(side.get(prev,(0,0))[1]+side.get(ch,(0,0))[0])
        elif logo and out: X-=xh*side.get(ch,(0,0))[0]                        # caption() also closes up next to a word space
        g,dot,adv=pen_lines(ch,X,y,xh,w); done=caption(ch,X,y,xh,w,0)[0] if ch in 'coaderhnmtlivw' else yarn_word(ch,xh,w,0,X,y)[0]
        out.append(dict(lines=[dict(d=line_d(q),n=round(length(q),1)) for q in g],dot=[round(dot[0],1),round(-dot[1],1),round(dot[2],1)] if dot else None,shape=shape(done),_g=done)); X+=adv
        if logo and i+1<len(s) and s[i+1]==' ': X-=xh*side.get(ch,(0,0))[1]
        prev=ch
    return out,X-x
def ball_part(cx,cy,r): return dict(x=round(cx,1),y=round(-cy,1),r=r)
def letter_part(p,py): x0,y0,x1,y1=p.bounds; return dict(d=shape(p),x=round((x0+x1)/2,1),y=round(-py,1))
def logo_parts():
    """विinkar with its line"""
    v=Vi(); g,pos,end=word(dict(i=v.end+146,n=172,k=172,a=70,r=100)); a=vinkar(); t,h,w=TAG; y,start=-196,1345
    track=(lambda e:(end-start-e[0])/(e[1]-e[0])*10)([caption(t,0,0,h,w,z)[1] for z in(0,10)]); path=under(v,start-54,y,950,1270,665); q=[p for p,_ in chain(path,20)]
    cp,_=caption(t,start,y-h/2,h,w,track); let,wd=written(t,h,w,track,start,y-h/2,True)
    off=unary_union([l['_g'] for l in let]).symmetric_difference(cp).area/cp.area; assert off<.02,('letters moved',off)
    ink=sorted(parts(a.ink),key=lambda p:p.bounds[0]); x0,y0,x1,y1=bounds(a.colour())
    return dict(ink=[dict(letter_part(p,HEAD if p.bounds[2]<v.end+5 else 0),up=p.bounds[2]>=v.end+5) for p in ink],hook=shape(a.hook),balls=[ball_part(v.bx,BY,R)],thread=dict(d=curve_d(path),n=round(length(q),1)),w=THREAD,ww=w,letters=clean(let),box=[x0,-y1,x1,-y0])
def clean(let): return [{k:v for k,v in l.items() if k!='_g'} for l in let]
def word_parts(text,words,xh=136,turn=300,tail=142,edge=None,gap=60):
    """a Marathi word on the hook. With a ball (व), its yarn writes the words; without one the thread comes in from the left, from x=edge"""
    w=xh*25/136; layers,end,b=marathi_word(text,tail); run,_=shape_run(text); y=-144-xh/2; let,wd=written(words,xh,w,xh*.16); x=end-wd; let,_=written(words,xh,w,xh*.16,x,y-xh/2)
    ink=[]; dx=0
    for i,(name,gx,gy) in enumerate(run):                       # the letters one by one, as marathi_word() sets them
        if name==VA: dx+=34 if i else 0; ink.append(box(gx+dx+345,0,gx+dx+485,MH))
        elif glyph(name) is not None: ink.append(sub(move(glyph(name),gx+dx,gy),box(-999,MH-11,9999,MH+11)))
    ink=[soften(p,4,3) for p in ink]; whole=union(*[p for p,c in layers if c==VIOLET]); off=union(*ink).symmetric_difference(whole).area/whole.area; assert off<.01,('letters moved',off)
    if b:
        cx,cy,r=b; q=r-w/2; rim=lambda a:(cx+q*math.cos(a),cy+q*math.sin(a)); way=lambda a:(-math.sin(a),math.cos(a)); a0=math.radians(192); lp,q0,q1=loop(cx+turn,y,h=xh*.94)
        path=trace(rim,a0-.3,a0,3)+bridge(rim(a0),way(a0),1/q,*q0,n=16)[1:]+lp[1:]+bridge(*q1,(x-gap,y),(1,0),0)[1:]
    else:
        lp,q0,q1=loop(x-turn,y,h=xh*.94); path=bridge((edge,y+40),(1,-.1),0,*q0)+lp[1:]+bridge(*q1,(x-gap,y),(1,0),0)[1:]
    g=union(*[p for p,_ in layers],*[l['_g'] for l in let]); x0,y0,x1,y1=g.bounds
    return dict(ink=[letter_part(p,MH) for p in ink],hook=shape(layers[-1][0]),balls=[ball_part(*b)] if b else [],thread=dict(d=curve_d(path),n=round(length([p for p,_ in chain(path,20)]),1)),w=w,ww=w,letters=clean(let),box=[x0,-y1,x1,-y0])
def text_part(s,font='Baloo2-SemiBold'):
    """a line of ordinary text as one shape, its middle at 0,0; k = 1 is a letter size of 1"""
    f=os.path.join(FONTS,font+'.ttf'); t=TTFont(f); gs=t.getGlyphSet(); order=t.getGlyphOrder(); up=t['head'].unitsPerEm; b=hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(hb.Font(hb.Face(hb.Blob.from_file_path(f))),b); x=0; o=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        q=SVGPathPen(gs); gs[order[i.codepoint]].draw(q); d=q.getCommands()
        if d: o.append((d,x+p.x_offset))
        x+=p.x_advance
    return dict(letters=[dict(d=d,x=round(a-x/2)) for d,a in o],w=x,up=up,mid=t['OS/2'].sxHeight/2)
BALL=None
def ball_d():
    d,l=yarnball(0,0,100); return shape(sub(d,l))
