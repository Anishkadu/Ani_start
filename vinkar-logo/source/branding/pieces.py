"""All the pieces of the विinkar branding as HTML: fixed size in pixels, live text in Rozha One and Baloo 2, drawings from art.py.
Print pieces are drawn at 10 px = 1 mm; whatever reaches the edge runs 30 px (3 mm) past it."""
import json, os
from art import *
HEAD_='Rozha One',"serif"; BODY_='Baloo 2',"sans-serif"
def T(x,y,w,txt,size,c=VIOLET,weight=500,lh=1.3,align='left',head=False,extra=''):
    """a block of text"""
    f="'Rozha One',serif" if head else "'Baloo 2',sans-serif"; weight=400 if head else weight
    return f'<div style="position:absolute;left:{n1(x)}px;top:{n1(y)}px;width:{n1(w)}px;font-family:{f};font-weight:{weight};font-size:{n1(size)}px;line-height:{lh};color:{c};text-align:{align};{extra}">{txt}</div>'
def at(x,y,html,extra=''): return f'<div style="position:absolute;left:{n1(x)}px;top:{n1(y)}px;{extra}">{html}</div>'
def art(w,h,body,extra=''): return f'<div style="position:absolute;left:0;top:0;{extra}">{picture(w,h,body)}</div>'
def page_(w,h,bg,html): return dict(w=w,h=h,bg=bg,html=html)
def icon_at(name,size,x,y,*a): mx,my=icon_middle(name); return at(x-mx*size/200,y-my*size/200,icon(name,size,*a))       # x,y = where its middle goes
# How to reach the shop. This project is public on GitHub, so the phone number and the email are not in it: build_mine.py puts them in
CONTACT=dict(insta='vinkar.handmadewithlove',phone='[WhatsApp number]',wa='https://wa.me/[number]',mail='[email]')
if os.environ.get('CONTACT'): CONTACT.update(json.load(open(os.environ['CONTACT'])))

# ================= Instagram
W,H=1080,1350                     # 4:5; the profile grid shows the middle 1012 px, so nothing important sits closer than 60 px to the sides
# the four posts with words: Marathi first; en=True: the same post in English
def post_logo(en=False):
    k=ratio('viinkar-logo')*(880 if en else 860)
    if en: return page_(W,H,LILAC,art(W,H,defs()+patch(W,H,108,160,True,4)+patch(W,H,108,1190,False,4,shift=1))+at(100,675-k/2-3,logo('viinkar-logo',880)))
    return page_(W,H,LILAC,art(W,H,defs()+patch(W,H,108,52,True,2)+patch(W,H,108,1298,False,2,shift=1))+T(90,276,900,'नमस्कार! आम्ही',92,VIOLET,lh=1.25,head=True,align='center')
        +at(110,464,logo('viinkar-logo',860))+T(60,464+k+68,960,'धाग्याधाग्यात परंपरा,<br>टाक्याटाक्यात प्रेम.',80,VIOLET,lh=1.3,head=True,align='center'))
def post_meaning(en=False):
    b=patch(W,H,90,1300,False,3,shift=1,night=True)
    return page_(W,H,VIOLET,art(W,H,defs(True)+b)+at(86,112,logo('viinkar-marathi-no-tagline',780,WHITE,ROSE))
        +(T(90,560,900,'vin-kar &nbsp;·&nbsp; Marathi word',44,ROSE,600)
        +T(86,610,920,'weaver',216,WHITE,lh=1,head=True)
        +T(90,868,860,'Someone who turns thread<br>into something you can hold.<br>We just use a crochet hook.',52,LILAC,500,1.32) if en else
        T(90,540,900,'म्हणजे',58,ROSE,600)+T(86,620,940,'धाग्यातून गोष्टी<br>घडवणारे हात.',118,WHITE,lh=1.24,head=True)
        +T(90,944,900,'आमच्याकडे हातमाग नाही,<br>क्रोशाची सुई आहे.',58,LILAC,500,1.34)))
def post_look(en=False):
    line=lambda d,x,y:f'<path d="{d}" fill="none" stroke="{VIOLET}" stroke-width="5" stroke-linecap="round"/><circle cx="{x}" cy="{y}" r="10" fill="{VIOLET}"/>'
    a,hook_,yarn_,b=('Look closer','a crochet hook','a ball of yarn','Together they spell वि,<br>the first letter of our name.') if en else ('नीट बघा!','क्रोशाची सुई','लोकरीचा गोळा','दोन्ही मिळून होतो वि,<br>आमच्या नावाचं पहिलं अक्षर.')
    return page_(W,H,BUTTER,(T(90,84,900,a,132,VIOLET,lh=1,head=True) if en else T(88,56,900,a,166,VIOLET,lh=1.15,head=True))+at(90,326,logo('viinkar-vi',756))
        +art(W,H,line('M829 536C876 482 886 420 862 366',829,536)+line('M520 902C530 1010 590 1066 668 1076',520,902))
        +T(640,296 if en else 288,370,hook_,50 if en else 54,VIOLET,600,1.1 if en else 1.25,'center')+T(686,1048 if en else 1042,330,yarn_,50 if en else 54,VIOLET,600,1.1 if en else 1.25)
        +T(90,1168 if en else 1164,900,b,48 if en else 50,VIOLET,500,1.25 if en else 1.3))
CARE=[('care','Wash it by hand','in cool water.'),('wring','Press the water out.','Don’t wring it.'),('flat','Dry it flat,','in the shade.'),('hang','Fold it away.','Hanging stretches it.')]
CARE_MR=[('care','थंड पाण्यात','हाताने धुवा.'),('wring','पिळू नका,','दाबून पाणी काढा.'),('flat','सावलीत, सपाट','ठेवून वाळवा.'),('hang','घडी घालून ठेवा,','टांगू नका.')]
def post_care(en=False):
    o=T(90,88,900,'Make it last',138,VIOLET,lh=1,head=True) if en else at(92,72,fit(marathi_word('प्रेमाने जपा')[0],820,label='प्रेमाने जपा')[0])          # Marathi headings hang on the hook
    for i,(ic,a,b) in enumerate(CARE if en else CARE_MR): y=292+i*192 if en else 340+i*200; o+=at(90,y,icon(ic,140,w=11))+T(286,y-(1 if en else 5),760,f'{a}<br>{b}',56 if en else 58,VIOLET,500,1.26 if en else 1.29)
    return page_(W,H,LILAC,art(W,H,defs()+patch(W,H,90,1250 if en else 1290,False,3))+o)
def post_frame(photo=''):
    """photo frame: the window in the middle is empty (transparent in the PNG)"""
    x0,y0,x1,y1,r=66,66,1014,1086,24; nx=20; ny=round((y1-y0)/((x1-x0)/nx)); lace=''; hole=''
    sx,sy=(x1-x0)/nx,(y1-y0)/ny; q=sx/2
    dots=[(x0+(i+.5)*sx,y) for i in range(nx) for y in(y0,y1)]+[(x,y0+(j+.5)*sy) for j in range(ny) for x in(x0,x1)]
    win=f'M{x0} {y0}H{x1}V{y1}H{x0}Z'; ring=f'<path d="M-9 -9H{W+9}V{H+9}H-9Z{win}" fill="{LILAC}" fill-rule="evenodd"/>'
    lace=''.join(f'<circle cx="{n1(x)}" cy="{n1(y)}" r="{n1(q*1.03)}" fill="{WHITE}"/>' for x,y in dots)
    hole=''.join(f'<circle cx="{n1(x)}" cy="{n1(y)}" r="{n1(q*.34)}" fill="{PINK}"/>' for x,y in dots)
    lw=470; k=ratio('viinkar-logo')*lw
    return page_(W,H,'transparent',photo+art(W,H,ring+lace+hole)+at(W/2-lw/2,1127,logo('viinkar-logo',lw)))
def story():
    w,h=1080,1920; k=ratio('viinkar-logo')*880
    return page_(w,h,LILAC,art(w,h,defs()+patch(w,h,108,376,True,6)+patch(w,h,108,1544,False,6,shift=1))+at(100,960-k/2-3,logo('viinkar-logo',880)))
def post_word(i,reel=False):
    """announcement: a Marathi word on the hook, its yarn writes the English one. reel=True: as tall as a reel or a story. There Instagram lays its own
    words and buttons over the lowest part, and the profile grid shows only 240 to 1680, so the word keeps to the middle and the squares are the ground below it"""
    t,e,_,bg,ink,pk,g=WORDS[i]; pic,H_=fit(lockup(i),880,ink,pk,label=f'{t}, {e}'); h,y,row=(1920,850,1536) if reel else (H,490,1082)
    return page_(W,h,bg,art(W,h,defs(g)+patch(W,h,108,row,False,5,shift=i,night=g))+at(100,y-H_/2,pic))
COVERS_MR=['नवीन','दुकान','ऑर्डर','प्रेम','निगा','विणकाम']          # the names to type under the covers in Instagram
COVERS=[('new','New',LILAC,VIOLET,PINK),('shop','Shop',PINK,WHITE,WHITE),('order','Orders',VIOLET,WHITE,BUTTER),('love','Love',BUTTER,PINK,PINK),('care','Care',LILAC,VIOLET,PINK),('make','Making',VIOLET,LILAC,PINK)]
def cover(i):
    ic,_,bg,c,c2=COVERS[i]; return page_(1080,1920,bg,icon_at(ic,480,540,960,c,c2,11))
def profile(): return page_(1080,1080,LILAC,at(0,0,re.sub(r'<title>.*?</title>|<rect[^>]*/>','',open(os.path.join(ROOT,'final','viinkar-profile-picture.svg')).read())))
POSTS_=[('post-1-logo',post_logo),('post-2-meaning',post_meaning),('post-3-look-closer',post_look),('post-4-care',post_care)]
INSTAGRAM=dict([('profile-picture',profile),*POSTS_,*[('in-english/'+n,functools.partial(f,True)) for n,f in POSTS_],('photo-frame',post_frame),('story',story)]+[(d+w[1].replace(' ','-'),functools.partial(post_word,i,reel)) for d,reel in(('announcements/',False),('reel-size/',True)) for i,w in enumerate(WORDS)]+[(f'highlights/{COVERS[i][1].lower()}',functools.partial(cover,i)) for i in range(6)])

# ================= Print, 10 px = 1 mm. b(w,h) = a drawing that also covers the 3 mm around the piece
def full(w,h,body): return f'<div style="position:absolute;left:-30px;top:-30px;width:{w+60}px;height:{h+60}px;overflow:hidden">{picture(w+60,h+60,f"""<g transform="translate(30 30)">{body}</g>""")}</div>'
def edge(w,h,d,y0,rows,shift=0,night=False): return defs(night)+f'<g transform="translate(-120 0)">{patch(w+240,h,d,y0,False,rows,shift,x0=w/2+120,night=night)}</g>'
def rule(x,y,w,c=VIOLET,o=.45): return f'<div style="position:absolute;left:{n1(x)}px;top:{n1(y)}px;width:{n1(w)}px;height:3px;border-radius:2px;background:{c};opacity:{o}"></div>'
def eyelet(x,y,hole=WHITE,c=PINK): return f'<circle cx="{x}" cy="{y}" r="33" fill="none" stroke="{c}" stroke-width="11"/><circle cx="{x}" cy="{y}" r="27.500" fill="{hole}"/>'

def tag_front(hole=WHITE):
    w,h=500,900; k=ratio('viinkar-logo')*414
    return page_(w,h,LILAC,full(w,h,edge(w,h,50,826,4)+eyelet(250,72,hole))+at(43,372-k/2+18,logo('viinkar-logo',414)))
def tag_back(hole=WHITE):
    w,h=500,900; o=''
    for i,t in enumerate(('Made by','Size','Price ₹')): y=232+i*80; o+=T(50,y,170,t,32,VIOLET,600,1)+rule(196,y+34,254)
    for i,(ic,a,b_) in enumerate((('care','Hand wash,','cool water'),('wring','Don’t','wring'),('flat','Dry flat,','in shade'))): x=41+i*142; o+=at(x+29,510,icon(ic,76,w=13))+T(x,602,134,f'{a}<br>{b_}',25,VIOLET,500,1.16,'center',extra='white-space:nowrap;')
    lw=250
    return page_(w,h,WHITE,full(w,h,f'<rect x="-30" y="708" width="560" height="222" fill="{LILAC}"/>'+eyelet(250,72,hole))+T(50,146,400,'Handmade, just for you',36,VIOLET,lh=1.2,head=True,align='center')+o+at(125,728,logo('viinkar-logo',lw))+T(0,838,500,'@'+CONTACT['insta'],22,VIOLET,600,1.2,'center'))
def card_front():
    w,h=890,510; k=ratio('viinkar-logo')*600
    return page_(w,h,LILAC,full(w,h,edge(w,h,44.5,482,3))+at(145,205-k/2,logo('viinkar-logo',600)))
def card_back():
    w,h=890,510; rows=''.join(at(354,172+i*62,icon(ic,40,ROSE,ROSE,14))+T(410,166+i*62,440,CONTACT[k],33,WHITE,500,'52px') for i,(ic,k) in enumerate((('wa','phone'),('insta','insta'),('mail','mail'))))
    return page_(w,h,VIOLET,full(w,h,edge(w,h,44.5,482,3,2,True))+at(56,96,logo('viinkar-vi',254,WHITE,ROSE))+T(352,88,500,'Handmade crochet',52,WHITE,lh=1.1,head=True)+rows)
def thanks_front():
    w,h=1480,1050; pic,H=fit(thanks(),1240,label='धन्यवाद, thank you')
    return page_(w,h,LILAC,full(w,h,edge(w,h,74,1002,4))+at(120,462-H/2,pic))
def thanks_back():
    w,h=1480,1050; o=''.join(rule(110,y,1260,VIOLET,.3) for y in(420,520,620)); lw=400
    return page_(w,h,WHITE,T(110,104,1260,'Made for you by hand,<br>one stitch at a time.',84,VIOLET,lh=1.12,head=True)+o+T(110,706,300,'With love,',46,VIOLET,600,1)+rule(318,752,420)
        +''.join(at(110+i*92,850,icon(ic,66,w=13)) for i,ic in enumerate(('care','wring','flat')))
        +T(400,842,460,'Wash by hand in cool water.<br>Don’t wring. Dry flat in the shade.',31,VIOLET,500,1.28)+at(1370-lw,790,logo('viinkar-logo',lw))+T(850,664,520,'Photo काढा, tag करा',32,VIOLET,500,1.3,'right')+T(800,707,570,'@'+CONTACT['insta'],36,PINK,600,1.3,'right'))
def sticker():
    """50 mm round: handmade with love over the top, tradition in every thread along the bottom"""
    c=250; top,_=around('handmade with love',194,24,5.2); low,_=around('tradition in every thread',222,24,5.2,low=True)
    words=''.join(f'<path d="{svg(g,1,c,c)}" fill="{WHITE}"/>' for g in(top,low))
    beads=lambda R,n,r,f:''.join(f'<circle cx="{n1(c+R*math.cos(2*math.pi*i/n))}" cy="{n1(c+R*math.sin(2*math.pi*i/n))}" r="{r}" fill="{f}"/>' for i in range(n))
    hearts=''.join(icon('love',34,BUTTER,BUTTER,24,at=(c+s*211-17,c-17)) for s in(-1,1))
    body=f'<rect x="-30" y="-30" width="560" height="560" fill="{VIOLET}"/>{words}{hearts}'+beads(159,36,14.3,WHITE)+f'<circle cx="{c}" cy="{c}" r="159" fill="{WHITE}"/>'+beads(158,36,4.4,PINK)+f'<circle cx="{c}" cy="{c}" r="140" fill="{LILAC}"/>'
    lw=206; k=ratio('viinkar-vi')*lw
    return page_(500,500,VIOLET,full(500,500,body)+at(c-lw/2,c-k/2+3,logo('viinkar-vi',lw)))
def label_long():
    """60 x 25 mm, sewn flat"""
    k=ratio('viinkar-logo')*490; return page_(600,250,LILAC,at(55,125-k/2,logo('viinkar-logo',490)))
def label_fold():
    """60 x 30 mm, folded down the middle like a book and sewn into a side seam: front at the right, back at the left, both the right way up"""
    k=ratio('viinkar-vi')*215; g,wd=yarn_word('handmade',26,5,3.6); g2,w2=yarn_word('with love',26,5,3.6)
    txt=f'<path d="{svg(g,1,150-wd/2,146)}" fill="{WHITE}"/><path d="{svg(g2,1,150-w2/2,196)}" fill="{WHITE}"/>'
    return page_(600,300,VIOLET,full(600,300,f'<rect x="300" y="-30" width="330" height="360" fill="{LILAC}"/>{txt}')+at(450-215/2,158-k/2,logo('viinkar-vi',215)))
def wrap(w=2100,h=2970,d=150): return page_(w,h,LILAC,full(w,h,defs()+f'<g transform="translate(-300 -300)">{patch(w+600,h+600,d,x0=w/2+300)}</g>'))
def tile(): return page_(1080,1080,LILAC,art(1080,1080,defs()+patch(1080,1080,135)))
# name: (pages, width mm, height mm)
PRINT={'hang-tag':([tag_front,tag_back],50,90),'business-card':([card_front,card_back],89,51),'thank-you-card':([thanks_front,thanks_back],148,105),
       'round-sticker':([sticker],50,50),'sew-on-label':([label_long],60,25),'folded-label':([label_fold],60,30),'wrapping-paper-a4':([wrap],210,297)}

# ================= A4 pages to print at home on sticker paper: 10 px = 1 mm, white margins that every printer can keep
def yarn_text(s,xh,w,cx,y,c,track=.16): g,wd=yarn_word(s,xh,w,xh*track); return f'<path d="{svg(g,1,cx-wd/2,y)}" fill="{c}"/>'
def lace(x0,y0,x1,y1,step=95,c=LILAC,dot=PINK):
    """a panel with a crocheted scalloped edge and a small hole in every scallop"""
    nx,ny=round((x1-x0)/step),round((y1-y0)/step); sx,sy=(x1-x0)/nx,(y1-y0)/ny
    p=[(x0+(i+.5)*sx,y) for i in range(nx) for y in(y0,y1)]+[(x,y0+(j+.5)*sy) for j in range(ny) for x in(x0,x1)]
    spot=lambda r,f:''.join(f'<circle cx="{n1(x)}" cy="{n1(y)}" r="{n1(r)}" fill="{f}"/>' for x,y in p)
    return spot(step*.515,c)+f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" fill="{c}"/>'+spot(step*.17,dot)
A4W,A4H,PX0,PY0,PX1,PY1=2100,2970,100,105,2000,2865
def panel(rows_top,rows_low,d=95):
    """lilac sheet with a lace edge and granny squares above and below"""
    c=f'<clipPath id="in"><rect x="{PX0+48}" y="{PY0+48}" width="{PX1-PX0-96}" height="{PY1-PY0-96}"/></clipPath>'; body=defs()+c+lace(PX0,PY0,PX1,PY1)
    return body+'<g clip-path="url(#in)">'+f'<g transform="translate(0 {PY0+48})">'+patch(A4W,A4H,d,(rows_top-1)*d,True,rows_top,x0=A4W/2)+'</g>'+patch(A4W,A4H,d,PY1-48-(rows_low-1)*d,False,rows_low,1,x0=A4W/2)+'</g>'
def parcel():
    """one big sticker"""
    lw=1580; k=ratio('viinkar-logo')*lw; y=1318
    return page_(A4W,A4H,WHITE,art(A4W,A4H,panel(6,6)+yarn_text('tradition in every thread',74,14,A4W/2,y+k/2+222,VIOLET))+at((A4W-lw)/2,y-k/2,logo('viinkar-logo',lw))+T(0,y+k/2+318,A4W,'@'+CONTACT['insta'],92,PINK,600,1.2,'center'))
def parcel_address():
    """the same with room to write the address"""
    lw=980; k=ratio('viinkar-logo')*lw; x,w,y=250,1600,1060; o=f'<rect x="{x}" y="{y}" width="{w}" height="1230" rx="56" fill="{WHITE}"/>'
    lines=lambda y0,n:''.join(f'<rect x="{x+90}" y="{y0+i*122}" width="{w-180}" height="5" rx="2" fill="{VIOLET}" opacity=".32"/>' for i in range(n))
    o+=lines(y+262,4)+lines(y+908,3)+f'<rect x="{x}" y="{y+704}" width="{w}" height="8" fill="{LILAC}"/>'
    head=lambda y0,a,b:T(x+90,y0,1200,f'{a} <span style="font-family:\'Baloo 2\';font-weight:500;font-size:52px">{b}</span>',84,VIOLET,lh=1.2,head=True)
    return page_(A4W,A4H,WHITE,art(A4W,A4H,panel(3,3)+o+yarn_text('tradition in every thread',50,9.500,A4W/2,2440,VIOLET))+at((A4W-lw)/2,565,logo('viinkar-logo',lw))+head(y+58,'To','प्रति')+T(x+90,y+262+3*122-64,300,'Phone',46,VIOLET,500,1.2)+head(y+748,'From','प्रेषक')+T(x+690,y+776,w-780,'विinkar, '+CONTACT['phone'],54,VIOLET,600,1.3,'right'))
def small(i):
    """92 x 64 mm"""
    w,h=920,640; ground,ink,pk,sq=((LILAC,VIOLET,PINK,False),(VIOLET,WHITE,ROSE,True),(BUTTER,VIOLET,PINK,False),(PINK,WHITE,BUTTER,'pink'))[i]; base=defs(sq)+patch(w,h,57.500,h-62,False,3,i,x0=w/2,night=sq)
    if i<2: lw=700; k=ratio('viinkar-logo')*lw; top=at((w-lw)/2,250-k/2,logo('viinkar-logo',lw,ink,pk))
    elif i==2: pic,k=fit(thanks(),720,ink,pk,label='धन्यवाद, thank you'); top=at((w-720)/2,250-k/2,pic)
    else:
        lw=318; k=ratio('viinkar-vi')*lw; top=at(62,246-k/2,logo('viinkar-vi',lw,ink,pk)); rows=[]
        for j,s in enumerate(('tradition','in every','thread')): g,_=yarn_word(s,50,9.4,8); rows.append(f'<path d="{svg(g,1,436,170+j*108)}" fill="{WHITE}"/>')
        base+=''.join(rows)
    return page_(w,h,ground,art(w,h,base)+top)
def piece_(p,k=1,radius='0'): return f'<div style="position:relative;width:{n1(p["w"]*k)}px;height:{n1(p["h"]*k)}px;overflow:hidden;border-radius:{radius};background:{p["bg"]}"><div style="position:absolute;left:0;top:0;width:{p["w"]}px;height:{p["h"]}px;transform:scale({k:.5f});transform-origin:0 0">{p["html"]}</div></div>'
def sheet_small():
    """eight stickers of 92 x 64 mm"""
    return page_(A4W,A4H,WHITE,''.join(at(105+(n%2)*970,130+(n//2)*690,piece_(small(i),1,'44px')) for n,i in enumerate((0,1,2,3,1,0,3,2))))
def sheet_round():
    """twelve round stickers of 60 mm"""
    return page_(A4W,A4H,WHITE,''.join(at(95+(n%3)*655,180+(n//3)*670,piece_(sticker(),1.2,'50%')) for n in range(12)))
HOME={'1-big-package-sticker':parcel,'2-package-sticker-with-address':parcel_address,'3-round-stickers':sheet_round,'4-small-stickers':sheet_small}
