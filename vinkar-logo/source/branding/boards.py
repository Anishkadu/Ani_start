"""Pictures that show the branding in use: laid out on a table, on a phone, and the one-page overview"""
from render import *
SHADOW='filter:drop-shadow(0 2px 3px rgba(40,12,110,.20)) drop-shadow(0 16px 22px rgba(40,12,110,.24));'
def mini(p,k,radius='0',extra=''):
    """a finished piece at another size"""
    return (f'<div style="position:relative;width:{n1(p["w"]*k)}px;height:{n1(p["h"]*k)}px;overflow:hidden;border-radius:{radius};background:{p["bg"]};{extra}">'
            f'<div style="position:absolute;left:0;top:0;width:{p["w"]}px;height:{p["h"]}px;transform:scale({k:.5f});transform-origin:0 0">{p["html"]}</div></div>')
def lay(p,cx,cy,k,rot=0,radius='0',shadow=SHADOW): return at(cx-p['w']*k/2,cy-p['h']*k/2,mini(p,k,radius),f'transform:rotate({rot}deg);{shadow}')
@functools.lru_cache(None)
def _ball(): d,l=yarnball(0,0,100); return svg(sub(d,l),1,0,0)
def ball(x,y,r,c=PINK,rot=0,back=None): return (f'<circle cx="{n1(x)}" cy="{n1(y)}" r="{r*.99:.1f}" fill="{back}"/>' if back else '')+f'<path d="{_ball()}" fill="{c}" transform="translate({n1(x)} {n1(y)}) rotate({rot}) scale({r/100:.4f})"/>'
def tool(x,y,length,rot,c=VIOLET):
    """a crochet hook; x,y = end of the handle"""
    return f'<path d="{hook_path()}" fill="{c}" transform="translate({n1(x)} {n1(y)}) rotate({rot}) scale({length/626:.4f})"/>'
def yarn(d,w=9,c=PINK): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>'
def layer(w,h,body,shadow=True): return f'<div style="position:absolute;left:0;top:0;{"filter:drop-shadow(0 3px 4px rgba(40,12,110,.25));" if shadow else ""}">{picture(w,h,body)}</div>'
def flatlay(w=1000,h=1250,bg=BUTTER,page=False):
    """everything printed, on a table; page=True: for the brand guide, with room for words below"""
    o=layer(w,h,tool(752,34,300,14,VIOLET))+lay(thanks_back(),655,322,.40,8)+lay(thanks_front(),392,284,.44,-6)
    o+=lay(card_back(),716,640,.45,-8)+lay(card_front(),742,752,.46,6)
    o+=lay(tag_back(bg),405,868,.56,13,'20px')+layer(w,h,yarn('M-20 590C70 560 150 580 196 662',8))+lay(tag_front(bg),232,886,.60,-8,'22px')+layer(w,h,yarn('M201 663C176 596 96 528 -20 520',8))
    o+=lay(sticker(),622,1076,.42,-10,'50%')+lay(label_long(),846,958,.44,-5)
    return page_(w,h,bg,o+layer(w,h,ball(922,1098,74,PINK,8)+yarn('M852 1122C826 1166 872 1190 1012 1184',8) if page else ball(908,1142,104,PINK,8)+yarn('M808 1172C772 1220 702 1246 622 1262',8)))

# ---------- drawings that stand in for product photos
def flower(x,y,r,petal,centre,line,n=8,rot=0):
    o=''
    for i in range(n):
        o+=(f'<g transform="rotate({rot+i*360/n:.1f}) translate({n1(r*.60)} 0)"><ellipse rx="{n1(r*.42)}" ry="{n1(r*.27)}" fill="{petal}"/>'
            +''.join(f'<path d="M{n1(-r*.22)} {n1(q*r*.05)}L{n1(r*.24)} {n1(q*r*.13)}" stroke="{line}" stroke-width="{n1(r*.028)}" stroke-linecap="round"/>' for q in(-1,0,1))+'</g>')
    return f'<g transform="translate({n1(x)} {n1(y)})">{o}<circle r="{n1(r*.27)}" fill="{centre}"/></g>'
def bag(x,y,s):
    """a shoulder bag of nine granny squares; x,y = middle of the bag"""
    b=1.5*s; m=s*.10; strap=lambda e,c,sw,z='':f'<path d="M{n1(x-b*.62)} {n1(y-b+e)}C{n1(x-b*.62)} {n1(y-b-s*1.75+e)} {n1(x+b*.62)} {n1(y-b-s*1.75+e)} {n1(x+b*.62)} {n1(y-b+e)}" fill="none" stroke="{c}" stroke-width="{n1(sw)}" stroke-linecap="round" {z}/>'
    o=strap(0,VIOLET,s*.19)+strap(0,LILAC,s*.035,f'stroke-dasharray="{n1(s*.10)} {n1(s*.12)}"')+f'<rect x="{n1(x-b-m)}" y="{n1(y-b-m)}" width="{n1(2*(b+m))}" height="{n1(2*(b+m))}" rx="{n1(s*.16)}" fill="{VIOLET}"/>'
    return o+defs(True)+''.join(one(i+j*2+(j%2),x+(i-1)*s,y+(j-1)*s,s*.475,0,True) for j in range(3) for i in range(3))
def photo_bag(bg=ROSE):
    return f'<div style="position:absolute;left:66px;top:66px;width:948px;height:1020px;background:{bg}"></div>'+layer(W,H,bag(540,660,196))
def photo_flowers(bg=VIOLET):
    stem=lambda d:f'<path d="{d}" fill="none" stroke="{LILAC}" stroke-width="20" stroke-linecap="round"/>'
    leaf=lambda x,y,a:f'<path d="M0 0C40 -50 130 -50 170 0C130 50 40 50 0 0Z" fill="{LILAC}" transform="translate({x} {y}) rotate({a})"/>'
    f=stem('M330 470C360 700 480 800 520 1000')+stem('M560 360C560 640 540 800 540 1000')+stem('M770 520C740 720 600 820 560 1000')+leaf(452,760,-146)+leaf(628,790,-32)
    f+=flower(330,440,190,WHITE,BUTTER,ROSE,8,10)+flower(770,500,190,BUTTER,PINK,WHITE,8,0)+flower(560,300,200,ROSE,WHITE,PINK,8,22)
    f+=f'<path d="M352 800L728 800L640 1110H440Z" fill="{PINK}"/><path d="M352 800L728 800L700 862H372Z" fill="{WHITE}"/>'
    return f'<div style="position:absolute;left:66px;top:66px;width:948px;height:1020px;background:{bg};overflow:hidden"></div>'+layer(W,H,f)

# ---------- phone
def circle_(p,d,crop=None):
    """a piece shown in a circle of diameter d, as Instagram does; crop = height of the middle part that is shown"""
    k=d/p['w']; return f'<div style="width:{d}px;height:{d}px;border-radius:50%;overflow:hidden;position:relative;flex:none"><div style="position:absolute;left:0;top:{n1((d-p["h"]*k)/2)}px">{mini(p,k)}</div></div>'
def pattern_post(): return page_(W,H,LILAC,art(W,H,defs()+patch(W,H,135,x0=540)))
def grid(tw,rows=3,gap=3):
    """posts as the profile grid shows them: the middle 3:4 part"""
    th=round(tw*4/3); ps=[post_logo(),post_frame(photo_bag()),post_meaning(),post_look(),post_frame(photo_flowers()),post_word(0),post_word(1),post_care(),post_word(5)][:3*rows]; o=''
    for i,p in enumerate(ps):
        k=th/p['h']; o+=f'<div style="position:absolute;left:{(i%3)*(tw+gap)}px;top:{(i//3)*(th+gap)}px;width:{tw}px;height:{th}px;overflow:hidden"><div style="position:absolute;left:{n1((tw-p["w"]*k)/2)}px;top:0">{mini(p,k)}</div></div>'
    return o
def phone(w=420,h=860,rows=3):
    tw=(w-20-6)//3; hl=[0,1,2,3,4]
    o=at(22,64,circle_(profile(),104))+T(146,74,240,'विinkar',30,NIGHT,700,1.2)+T(146,112,240,'handmade with love',20,NIGHT,500,1.3)
    o+=''.join(f'<div style="position:absolute;left:{x}px;top:192px;width:178px;height:38px;border-radius:11px;background:{c}"></div>' for x,c in((22,VIOLET),(208,'#E9E3F5')))
    o+=T(22,192,178,'Follow',19,WHITE,600,'38px','center')+T(208,192,178,'Message',19,NIGHT,600,'38px','center')
    for n,i in enumerate(hl): o+=at(20+n*76,254,circle_(cover(i),62))+T(12+n*76,320,78,COVERS[i][1],15,NIGHT,500,1.3,'center')
    o+=at(0,362,grid(tw,rows))
    return f'<div style="position:relative;width:{w-20}px;height:{h-20}px;border:10px solid {NIGHT};border-radius:56px;background:#fff;overflow:hidden">{o}<div style="position:absolute;left:50%;top:14px;width:104px;height:26px;margin-left:-52px;border-radius:14px;background:{NIGHT}"></div></div>'

# ---------- one-page overview
def board():
    w,h=1080,1350; g=14; m=26; bg='#F4EEFF'; c=(w-2*m-3*g)/4; X=lambda i:m+i*(c+g); o=''
    def tile_(x,y,wd,ht,color,inner=''): return f'<div style="position:absolute;left:{n1(x)}px;top:{n1(y)}px;width:{n1(wd)}px;height:{n1(ht)}px;border-radius:26px;overflow:hidden;background:{color}">{inner}</div>'
    mid=lambda name,wd,W_,H_,**k:at((W_-wd)/2,(H_-ratio(name)*wd)/2,logo(name,wd,**k))
    w3,w2=3*c+2*g,2*c+g; y=m; a=334
    o+=tile_(X(0),y,w3,a,LILAC,mid('viinkar-logo',600,w3,a))+tile_(X(3),y,c,a,VIOLET,mid('viinkar-vi',176,c,a,ink=WHITE,pink=ROSE)); y+=a+g; a=250
    o+=tile_(X(0),y,c,a,PINK,at(c/2-105,a/2-105,mini(sticker(),.42,'50%')))+tile_(X(1),y,w2,a,WHITE,mid('viinkar-marathi',404,w2,a))+tile_(X(3),y,c,a,LILAC,art(c,a,defs()+patch(c,a,41,x0=c/2))); y+=a+g; a=352
    f=lay(thanks_front(),326,150,.238,-4)+lay(tag_front(BUTTER),86,222,.29,8,'11px')+layer(w2,a,yarn('M100 112C98 66 66 22 14 -8',5))+layer(w2,a,ball(452,312,44,PINK,8,LILAC)+yarn('M411 327C366 356 316 306 214 362',5))
    o+=tile_(X(0),y,w2,a,BUTTER,f)
    o+=tile_(X(2),y,w2,a,WHITE,T(32,20,300,'Aa अ',112,VIOLET,lh=1.15,head=True)+T(34,150,420,'Rozha One, for headings',24,VIOLET,lh=1.2,head=True)
        +T(34,196,420,'Aa अ',58,PINK,700,1.2)+T(34,270,430,'Baloo 2, for everything else.<br>हाताने विणलेलं',24,VIOLET,500,1.35)); y+=a+g; a=150
    names=[('Lilac',LILAC,VIOLET),('Violet',VIOLET,WHITE),('Hot pink',PINK,WHITE),('Butter',BUTTER,VIOLET),('White',WHITE,VIOLET)]; s=(w-2*m-4*g)/5
    for i,(n,col,t) in enumerate(names): o+=tile_(m+i*(s+g),y,s,a,col,T(18,a-68,s,f'<b>{n}</b><br>{col}',19,t,500,1.28))
    y+=a+g; a=h-m-y; d=(w-2*m-5*g)/6
    for i in range(6): p=cover(i); o+=tile_(m+i*(d+g),y,d,a,p['bg'],at((d-92)/2,(a-92)/2,icon(COVERS[i][0],92,COVERS[i][3],COVERS[i][4],12)))
    return page_(w,h,bg,o)
def phone_test(): return page_(1500,1350,PINK,at(60,60,phone())+at(540,0,mini(post_frame(photo_bag()),.42)+'<br>'+mini(post_frame(photo_flowers()),.42)))
