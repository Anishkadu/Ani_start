"""The brand guide: A4 pages at 5 px = 1 mm"""
import json, re
from boards import *
GW,GH=1050,1485; M=80
title=lambda s,c=VIOLET,y=70,size=104,x=M,w=930: T(x-3,y,w,s,size,c,lh=1.02,head=True)
box_=lambda x,y,w,h,c,inner='',r=28: f'<div style="position:absolute;left:{n1(x)}px;top:{n1(y)}px;width:{n1(w)}px;height:{n1(h)}px;border-radius:{r}px;overflow:hidden;background:{c}">{inner}</div>'
def mid(name,wd,w,h,dy=0,**k): return at((w-wd)/2,(h-ratio(name)*wd)/2+dy,logo(name,wd,**k))
def point(d,x,y,c=VIOLET,w=4): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/><circle cx="{x}" cy="{y}" r="8" fill="{c}"/>'
def cap(x,y,w,name,use,c=VIOLET,c2=None,s=29): return T(x,y,w,f'<span style="font-weight:600;font-size:{s+4}px;color:{c}">{name}</span><br>{use}',s,c2 or c,500,1.27)
B6=lambda s:f'<b style="font-weight:600">{s}</b>'

def g_cover():
    b=defs()+patch(GW,GH,105,315,True,5,x0=GW/2)+patch(GW,GH,105,1170,False,5,shift=1,x0=GW/2); k=ratio('viinkar-logo')*790
    return page_(GW,GH,LILAC,art(GW,GH,b)+at(130,705-k/2,logo('viinkar-logo',790))+T(0,905,GW,'Brand guide',62,VIOLET,lh=1.1,head=True,align='center'))
def g_idea():
    lw=890; y=500
    o=title('What your<br>logo says')+at(M,y,logo('viinkar-logo',lw))
    o+=T(560,376,410,'<b style="font-weight:600">A crochet hook</b><br>is the top line of वि.',31,VIOLET,500,1.28)
    o+=T(M,972,400,'<b style="font-weight:600">A ball of yarn</b><br>is the round part of व.',31,VIOLET,500,1.28)
    o+=T(560,972,420,'<b style="font-weight:600">The yarn runs on</b><br>and turns into your tagline.',31,VIOLET,500,1.28)
    o+=art(GW,GH,point('M352 578C380 520 430 440 540 420',352,578)+point('M196 706C150 800 128 880 150 958',196,706)+point('M418 822C430 910 480 980 540 994',418,822))
    o+=T(M,1150,890,'विणकर is the Marathi word for weaver. The first sound is written in Marathi, the rest in English: वि&nbsp;+&nbsp;inkar. Say&nbsp;it “vin-kar”.',40,VIOLET,500,1.34)
    return page_(GW,GH,BUTTER,o)
def g_logos():
    o=title('Your logos',WHITE)
    o+=box_(M,214,890,340,LILAC,mid('viinkar-logo',640,890,340))+cap(M,568,890,'Main logo','Use this one first: parcels, tags, your website, a shop sign.',WHITE,LILAC)
    a=[('viinkar-marathi',WHITE,300,'Marathi logo','For Marathi posts and festivals.'),('viinkar-vi',BUTTER,172,'Short logo','Profile picture, sticker, label.'),
       ('viinkar-logo-no-tagline',LILAC,310,'Without the tagline','For small prints.'),('viinkar-monogram',WHITE,200,'वि in a ring','For a rubber stamp or a seal.')]
    for i,(n,c,wd,name,use) in enumerate(a):
        x=M+(i%2)*455; y=686+(i//2)*370; o+=box_(x,y,435,250,c,mid(n,wd,435,250))+cap(x,y+262,435,name,use,WHITE,LILAC,28)
    return page_(GW,GH,VIOLET,o)
def g_room():
    o=title('Give it room'); w,h=890,424; lw=520; lh=ratio('viinkar-logo')*lw; b=lw*444/3061; x0,y0=(w-lw)/2,(h-lh)/2; q=b/2
    d=f'<rect x="{n1(x0-b)}" y="{n1(y0-b)}" width="{n1(lw+2*b)}" height="{n1(lh+2*b)}" fill="none" stroke="{VIOLET}" stroke-width="3" stroke-dasharray="2 11" stroke-linecap="round"/>'
    d+=''.join(ball(x,y,q,'#C3A6FF') for x,y in((x0-q,h/2),(x0+lw+q,h/2),(w/2,y0-q),(w/2,y0+lh+q)))
    o+=box_(M,214,w,h,LILAC,art(w,h,d)+at(x0,y0,logo('viinkar-logo',lw)))+T(M,652,890,'Keep one ball of yarn free on every side.',32,VIOLET,500,1.3)
    o+=T(M,740,890,'Not smaller than this',52,VIOLET,lh=1.1,head=True)
    for x,n,wd,t in((M,'viinkar-logo',125,'25 mm<br>or 120 px wide'),(M+310,'viinkar-logo-no-tagline',75,'15 mm<br>or 70 px wide'),(M+620,'viinkar-vi',44,'8 mm<br>or 24 px wide')): k=ratio(n)*wd; o+=at(x,880-k,logo(n,wd))+T(x,894,280,t,28,VIOLET,500,1.25)
    o+=T(M,1010,890,'Backgrounds that work',52,VIOLET,lh=1.1,head=True); tw,th=283,150
    for i,(bg,ink,pk) in enumerate(((LILAC,VIOLET,PINK),(WHITE,VIOLET,PINK),(BUTTER,VIOLET,PINK),(VIOLET,WHITE,ROSE),(PINK,WHITE,WHITE),(WHITE,'#000','#000'))):
        x=M+(i%3)*(tw+20.5); y=1088+(i//3)*(th+18); o+=box_(x,y,tw,th,bg,mid('viinkar-logo-no-tagline',196,tw,th,ink=ink,pink=pk),22)+(f'<div style="position:absolute;left:{n1(x)}px;top:{y}px;width:{tw-6}px;height:{th-6}px;border:3px solid {LILAC};border-radius:22px"></div>' if bg==WHITE else '')
    return page_(GW,GH,WHITE,o)
MIX=[('Lilac',LILAC,'15 / 20 / 0 / 0','Backgrounds'),('Violet',VIOLET,'85 / 100 / 0 / 0','Letters and text'),('Hot pink',PINK,'0 / 90 / 20 / 0','Hook, yarn, big words'),('Butter',BUTTER,'0 / 15 / 75 / 0','A bright surprise'),('White',WHITE,'0 / 0 / 0 / 0','Lace and calm space'),('Rose',ROSE,'0 / 55 / 0 / 0','Yarn on violet')]
def g_colours():
    cx,cy,half=330,612,250; t=half/4.42; o=title('Your colours are<br>one granny square',size=98)
    ys=[cy-216+i*108 for i in range(5)]; ends=[(cx+half+34,ys[0]),(cx+t*3.92,ys[1]),(cx+t*2.93,cy),(cx+t*1.92,cy+t*.56),(cx+t*.62,cy+t*.62)]
    o+=art(GW,GH,f'<g transform="translate({cx} {cy}) scale({half/100})">{granny(*SETS[0])}</g>'+''.join(point(f'M{n1(x)} {n1(y)}C{n1(x+110)} {n1(y)} 600 {n1(z)} 676 {n1(z)}',n1(x),n1(y),NIGHT) for (x,y),z in zip(ends,ys)))
    for z,(n,w_) in zip(ys,(('Lilac','all around'),('White','fourth round'),('Violet','third round'),('Hot pink','second round'),('Butter','the middle'))): o+=T(698,z-34,300,f'<span style="font-weight:600;font-size:36px">{n}</span><br>{w_}',28,VIOLET,500,1.2)
    for x,h in((334,'Use it for'),(630,'On screens'),(784,'In print (C/M/Y/K)')): o+=T(x,918,300,h,25,VIOLET,600,1)
    for i,(n,c,mix,use) in enumerate(MIX):
        y=962+i*62; o+=box_(M,y,48,48,c,r=24)+(f'<div style="position:absolute;left:{M}px;top:{y}px;width:42px;height:42px;border:3px solid {VIOLET};border-radius:24px"></div>' if c==LILAC else '')
        o+=T(M+66,y+2,280,n,32,VIOLET,600,1.4)+T(334,y+4,320,use,28,VIOLET,500,1.4)+T(630,y+4,200,c,28,VIOLET,500,1.4)+T(784,y+4,240,mix,28,VIOLET,500,1.4)
    return page_(GW,GH,LILAC,o+T(M,1354,890,'Printed lilac, violet and pink look a little softer than on a phone. Ask for one test print first.',29,VIOLET,500,1.32))
def g_fonts():
    o=f'<div style="position:absolute;left:0;top:0;width:{GW}px;height:752px;background:{VIOLET}"></div>'+title('Your two fonts',WHITE)
    big=lambda y,c,h,s,w=700:T(M-14,y,960,'Aa&#8202;अ',s,c,w,1,head=h)
    o+=big(146,WHITE,True,416)+T(M,556,440,'Rozha One',58,ROSE,lh=1.1,head=True)+T(M,628,400,'Headings and names.<br>Big and short.',30,LILAC,500,1.3)
    o+=T(496,556,500,'Fresh off the hook<br>नवीन रंग आले!',53,WHITE,lh=1.24,head=True)
    o+=big(774,VIOLET,False,400)+T(M,1172,440,'Baloo 2',60,VIOLET,700,1.1)+T(M,1244,400,'Everything else: prices,<br>sizes, messages.',30,VIOLET,500,1.3)
    o+=T(496,1180,500,f'{B6("Wash by hand in cool water.")}<br>थंड पाण्यात हाताने धुवा.',34,VIOLET,500,1.4)
    return page_(GW,GH,BUTTER,o+T(M,1378,900,'Both write Marathi and English. Both are free, for business too.',30,VIOLET,600,1.3))
def g_pattern():
    b=defs(True)+patch(GW,GH,105,735,True,9,x0=GW/2,night=True)
    o=title('Granny squares',WHITE,912)
    o+=cap(M,1066,420,'As an edge','On tags, cards and posts. The&nbsp;points always face the empty side.',WHITE,LILAC,30)+cap(560,1066,420,'All over','On wrapping paper, parcel lining or fabric. The tile repeats without a&nbsp;seam.',WHITE,LILAC,30)
    return page_(GW,GH,VIOLET,art(GW,GH,b)+o+T(M,1300,890,'Keep the logo off the pattern. Give it plain colour to stand on.',30,WHITE,600,1.3))
SMALL=[('new','New'),('shop','Shop'),('order','Orders'),('love','Love'),('gift','Gift'),('make','Making'),('care','Hand wash'),('wring','Don’t wring'),('flat','Dry flat'),('hang','Don’t hang')]
def g_words():
    o=title('Words on the hook',size=100)+T(M,186,890,'For Marathi headings the crochet hook is the top line, every व is a ball of yarn, and the yarn writes the English word.',31,VIOLET,500,1.32)
    for i,(w,en,_,bg,ink,pk,g) in enumerate(WORDS):
        x=M+(i%2)*455; y=296+(i//2)*266; s,h=fit(lockup(i),340,ink,pk,label=f'{w}, {en}'); o+=box_(x,y,435,248,bg,at(47,124-h/2,s))
    o+=T(M,1120,890,'Small drawings, one thread each',50,VIOLET,lh=1.1,head=True)
    for i,(ic,n) in enumerate(SMALL): x=M+(i%5)*182; y=1194+(i//5)*138; o+=at(x+42,y,icon(ic,78,w=12))+T(x-10,y+84,182,n,25,VIOLET,500,1.2,'center')
    return page_(GW,GH,WHITE,o)
def g_insta():
    k=1.24; o=title('On Instagram',WHITE)
    o+=at(M,232,f'<img src="{PHONE}" width="{420*k:.0f}" height="{860*k:.0f}" style="display:block" alt="Your Instagram profile">')
    for i,(a,b) in enumerate((('Profile picture','Only वि. It stays clear at the size of a fingertip.'),('Photo frame','Lay it over a product photo: the middle is open.'),('Announcements','New, Coming soon, Offer, Thank you, New Year and Diwali are ready.'),('Good rhythm','Two photos of your work, then one colour&nbsp;post.'),('Reels','End every reel with the outro&nbsp;video.'))): o+=cap(650,240+i*218,340,a,b,WHITE,WHITE,30)
    return page_(GW,GH,PINK,o+T(M,1352,890,'The drawings of the bag and the flowers only hold the place. Your own photos go there.',29,WHITE,600,1.3))
SIZES=[('Hang tag','50 × 90 mm, 5 mm hole'),('Business card','89 × 51 mm'),('Thank-you card','148 × 105 mm (A6)'),('Sticker','50 mm, round'),('Sewn label','60 × 25 mm'),('Folded label','60 × 30 mm, folded in half')]
def g_print():
    o=at(0,0,f'<img src="{FLAT}" width="{GW}" height="{GW*1.25:.0f}" style="display:block" alt="">')+T(M-2,1254,890,'Tags, cards and labels',50,VIOLET,lh=1.1,head=True)
    for i,(a,b) in enumerate(SIZES): o+=T(M+(i%3)*306,1322+(i//3)*72,300,f'{B6(a)}<br>{b}',25,VIOLET,500,1.26)
    return page_(GW,GH,BUTTER,o)
def words_(f):
    """texts.json and posts.json: all texts to copy, here, in viinkar-texts.txt and on the brand page. {phone} and so on come from CONTACT"""
    s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),f)).read()
    for k,v in CONTACT.items(): s=s.replace('{'+k+'}',v)
    return json.loads(s)
TEXTS,POSTS=words_('texts.json'),words_('posts.json')
plain=lambda t: re.sub('[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F]','',t).replace(' \n','\n').strip()             # the fonts have no emoji
def g_say():
    o=title('Words to copy',WHITE)+T(M,186,890,'Write the way you talk to a friend: short and warm. Every text is there in English too, in the file viinkar-texts.',30,LILAC,500,1.32); y=296
    for t in TEXTS:
        if not t.get('guide',True): continue
        a=plain(t['mr']); n=a.count('\n')+1+(max(map(len,a.split('\n')))>46); h=36+n*42; o+=box_(M,y,890,h,NIGHT)+T(M+32,y+17,230,t['name'],30,ROSE,600,1.3)+T(M+272,y+17,606,a.replace('\n','<br>'),30,WHITE,500,'42px'); y+=h+16
    return page_(GW,GH,VIOLET,o)
def g_dont():
    o=title('Please don’t'); lw=300; k=ratio('viinkar-logo')*lw; w,h=435,268; c=lambda s:at((w-lw)/2,(h-k)/2,s); L_=logo('viinkar-logo',lw)
    shadow=at((w-lw)/2+9,(h-k)/2+10,logo('viinkar-logo',lw,'#8F7FB5','#8F7FB5'),'opacity:.75;')+c(L_)
    a=[('Stretch it',WHITE,f'<div style="position:absolute;left:{(w-lw)/2}px;top:{n1((h-k)/2)}px;transform:scale(1.28,.72)">{L_}</div>'),('Change its colours',WHITE,c(logo('viinkar-logo',lw,'#1F7A4D','#F28C1E'))),
       ('Put it on the pattern',LILAC,art(w,h,defs()+patch(w,h,54,x0=w/2))+c(L_)),('Hide it on a dark colour',VIOLET,c(logo('viinkar-logo',lw,NIGHT,PINK))),
       ('Type it in another font',WHITE,f'<div style="position:absolute;left:0;top:{h/2-52}px;width:{w}px;text-align:center;font:italic 700 84px/1.2 Georgia,\'DejaVu Serif\',serif;color:{VIOLET}">Vinkar</div>'),('Add a shadow',WHITE,shadow)]
    for i,(n,bg,s) in enumerate(a):
        x=M+(i%2)*455; y=222+(i//2)*392; o+=box_(x,y,w,h,bg,s)+at(x+4,y+h+18,picture(44,44,f'<path d="M8 8L36 36M36 8L8 36" stroke="{PINK}" stroke-width="8" stroke-linecap="round" fill="none"/>'))+T(x+60,y+h+16,380,n,33,VIOLET,600,1.4)
    return page_(GW,GH,LILAC,o)
FILES=[('logos',(('With the colour behind it','viinkar-logo-on-lilac.png, on-violet, on-pink …'),('In Marathi','viinkar-marathi-on-butter.png, on-lilac …'),('For a rubber stamp','viinkar-monogram-black-on-white.png'),('To lay over a photo','the no-background folder'),('The printer asks for “vector”','the svg folder'))),
       ('instagram',(('Profile picture, posts, frame, story, covers',''),('The posts in English','the in-english folder'),('New, Coming soon, Offer and more','the announcements folder, tall ones in reel-size'))),('video',(('Dadar reel, its cover, and the outro for every reel',''),)),
       ('print',(('PDFs for the printer, to send as they are',''),)),('print-at-home',(('A4 stickers for parcels, for your own printer',''),)),
       ('pattern',(('Wrapping paper and fabric','granny-pattern.png'),)),('words, icons',(('On lilac, on violet, or without a background',''),)),('fonts',(('To install, or to upload in your design app',''),)),('viinkar-texts',(('Bio, captions and messages to copy',''),))]
def g_files():
    o=title('Which file do I need?',size=84); y=206
    for n,(name,rows) in enumerate(FILES):
        if n: o+=f'<div style="position:absolute;left:{M}px;top:{y}px;width:890px;height:3px;border-radius:2px;background:{LILAC}"></div>'; y+=21
        o+=T(M,y-2,270,name,36,VIOLET,lh=1.1,head=True)
        for a,b in rows: o+=T(356,y,640,B6(a)+(f'<br>{b}' if b else ''),28,VIOLET,500,1.22); y+=34*(2 if b else 1)+10
        y+=10
    assert y<GH-30,y
    return page_(GW,GH,WHITE,o)
FLAT,PHONE='flat.jpg','phone.png'                     # pictures made by build_branding.py: in a PDF, scaled-down pieces would be cut at the page end
PAGES=[g_cover,g_idea,g_logos,g_room,g_colours,g_fonts,g_pattern,g_words,g_insta,g_print,g_say,g_dont,g_files]
