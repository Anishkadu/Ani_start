"""Builds everything in vinkar-logo/branding.   python3 build_branding.py [parts of file names]
Needs: pip install numpy shapely fonttools uharfbuzz pypdf pillow, and node with playwright"""
import glob, json, shutil, subprocess, tempfile
import boards, guide
from render import *
OUT_=os.environ.get('OUT') or os.path.join(ROOT,'branding'); MM=72/25.4
LOGOS='logo','logo-no-tagline','marathi','marathi-no-tagline','vi','monogram'
assert not os.environ.get('CONTACT') or os.environ.get('OUT'),'this project is public: a phone number does not go into it (see build_mine.py)'
def join(parts,out,title,bleed=0):
    """single pages -> one PDF. With bleed, the cutting line is stored where printers look for it (trim box)"""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import RectangleObject
    os.makedirs(os.path.dirname(out),exist_ok=True); o=PdfWriter()
    for q,w,h in parts:
        r=PdfReader(q); assert len(r.pages)==1,(q,len(r.pages)); g=r.pages[0]; b=bleed*MM; y=float(g.mediabox.top)-(h+2*bleed)*MM          # measured from the top: the browser rounds the page height up
        g.mediabox=g.cropbox=g.bleedbox=RectangleObject([0,y,(w+2*bleed)*MM,y+(h+2*bleed)*MM]); g.trimbox=g.artbox=RectangleObject([b,y+b,b+w*MM,y+b+h*MM]); o.add_page(g)
    o.add_metadata({'/Title':title}); o.compress_identical_objects(); o.write(out)
def shoot(jobs,tmp):
    if jobs: f=os.path.join(tmp,'jobs.json'); json.dump(jobs,open(f,'w')); subprocess.run(['node',os.path.join(ROOT,'source','branding','shoot.js'),f],check=True)
def see_through(svg_,w,h,m=20): return page_(round(w+2*m),round(h+2*m),'transparent',at(m,m,svg_))
def main(*want):
    hit=lambda path:not want or any(w in path for w in want)
    tmp=tempfile.mkdtemp(); jobs=[]; pdfs={}; dash=lambda t:t.lower().replace('’','').replace(' ','-')
    def add(doc,w,h,**o): f=os.path.join(tmp,f'{len(jobs)}.html'); open(f,'w').write(doc); jobs.append(dict(html=f,w=round(w),h=round(h),**o))
    def picture_(path,make,scale=1):
        """path in branding/, and a function that draws the piece (only called when it is wanted)"""
        if hit(path): p=make(); add(html(p),p['w'],p['h'],png=f'{OUT_}/{path}',scale=scale)
    if hit('logos/'):                                     # the finished logos, so that the folder is complete by itself
        read=lambda n:open(f'{ROOT}/final/{n}.svg').read(); os.makedirs(f'{OUT_}/logos/svg',exist_ok=True)
        def sheet(s,bg='transparent'): return page_(*map(int,re.search(r'width="(\d+)" height="(\d+)"',s).groups()),bg,s.replace('<svg ','<svg style="display:block" ',1))
        for n in LOGOS:
            for g,bg,_ in ON: picture_(f'logos/viinkar-{n}-{g}.png',lambda:sheet(read(f'on-colour/viinkar-{n}-{g}'),bg),2)          # with the colour behind it: the ones to use first
            for (v,_),g in zip(CLEAR,('on-lilac','on-violet','black-on-white','on-pink')):       # without: the round ones keep the free space around them, because some apps cut every picture into a circle
                picture_(f'logos/no-background/viinkar-{n}{v}.png',lambda:sheet(re.sub('<rect[^>]*/>','',read(f'on-colour/viinkar-{n}-{g}')) if n in('vi','monogram') else read(f'viinkar-{n}{v}')),2)
                shutil.copy(f'{ROOT}/final/viinkar-{n}{v}.svg',f'{OUT_}/logos/svg')
    for n,f in INSTAGRAM.items(): picture_(f'instagram/{n}.png',f)
    def word_(i,bg,ink,pk):
        if bg: s,h=fit(lockup(i),1400,ink,pk); return page_(1800,1200,bg,at(200,600-h/2,s))
        s,h=fit(lockup(i),1600,ink,pk); return see_through(s,1600,h)
    def icon_(ic,bg,ink,pk): m=540 if bg else 380; return page_(2*m,2*m,bg or 'transparent',icon_at(ic,640,m,m,ink,pk))
    for d,bg,ink,pk in(('',LILAC,VIOLET,PINK),('violet/',VIOLET,WHITE,ROSE),('no-background/',None,VIOLET,PINK),('no-background/for-dark/',None,WHITE,ROSE)):
        for i,w in enumerate(WORDS): picture_(f'words/{d}{dash(w[1])}.png',lambda:word_(i,bg,ink,pk))
        for ic,name in guide.SMALL: picture_(f'icons/{d}{dash(name)}.png',lambda:icon_(ic,bg,ink,pk))
    for n,bg,ground in(('granny-pattern',LILAC,False),('granny-pattern-violet',VIOLET,True),('granny-pattern-pink',PINK,'pink')):
        if not hit(f'pattern/{n}.png'): continue
        b=defs(ground)+patch(1080,1080,135,night=ground); picture_(f'pattern/{n}.png',lambda:page_(1080,1080,bg,art(1080,1080,b)),2); os.makedirs(OUT_+'/pattern',exist_ok=True)
        open(f'{OUT_}/pattern/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080"><rect width="1080" height="1080" fill="{bg}"/>{b}</svg>')
    for n,(fs,w,h) in PRINT.items():                     # one PDF page per side: finished size + 3 mm on every side; and a picture of it
        for i,f in enumerate(fs):
            if hit(f'print/{n}.pdf'): p=f(); q=f'{tmp}/{n}-{i}.pdf'; pdfs.setdefault(n,[]).append((q,w,h)); add(html(p,shift=30,w=p['w']+60,h=p['h']+60),p['w']+60,p['h']+60,pdf=q,mm=[w+6,h+6])
            picture_(f'print/pictures/{n}{("-front","-back")[i] if len(fs)>1 else ""}.png',f,1 if w>200 else 2)
    for n,f in HOME.items():                                 # A4 pages for the printer at home: no colour past the edge, nothing to cut off
        if hit(f'print-at-home/{n}.pdf'): p=f(); q=f'{tmp}/home-{n}.pdf'; pdfs.setdefault('home/'+n,[]).append((q,210,297)); add(html(p),p['w'],p['h'],pdf=q,mm=[210,297],pages='1')
        picture_(f'print-at-home/pictures/{n}.png',f,.6)
    picture_('viinkar-brand-overview.png',boards.board,2)
    if hit('viinkar-brand-guide.pdf'):
        from PIL import Image
        pics=dict(flat=(boards.flatlay(page=True),2),phone=(page_(420,860,'transparent',boards.phone()),4)); g=lambda n:os.path.join(tmp,n)
        for n,(f,_) in pics.items(): open(g(n+'.html'),'w').write(html(f))
        shoot([dict(html=g(n+'.html'),png=g(n+'.png'),w=f['w'],h=f['h'],scale=s) for n,(f,s) in pics.items()],tmp)
        Image.open(g('flat.png')).convert('RGB').save(g('flat.jpg'),quality=90,subsampling=0); guide.FLAT,guide.PHONE='file://'+g('flat.jpg'),'file://'+g('phone.png')
        for i,f in enumerate(guide.PAGES): p=f(); q=f'{tmp}/guide-{i}.pdf'; pdfs.setdefault('guide',[]).append((q,210,297)); add(html(p),p['w'],p['h'],pdf=q,mm=[210,297])
    if hit('viinkar-texts.txt'):                          # written so that every Windows computer shows the Marathi and the emoji
        both=lambda t,file='':t['mr'] if t['mr']==t['en'] else f"{t['mr']}\n\nIn English{file and ': '+file}\n\n{t['en']}"
        post=lambda i,t:f'{i}. {t["name"].upper()}\n'+'\n'.join(filter(None,(t['when'],'File: '+t['file'],t.get('cover') and 'Cover: '+t['cover'])))+'\n\n'+both(t,t.get('en_file',''))
        open(OUT_+'/viinkar-texts.txt','w',encoding='utf-8-sig',newline='\r\n').write('\n\n\n'.join([t['name'].upper()+'\n\n'+both(t) for t in guide.TEXTS]+['YOUR FIRST SIX POSTS, IN THIS ORDER']+[post(i,t) for i,t in enumerate(guide.POSTS,1)])+'\n')
    shoot(jobs,tmp)
    for n,parts in pdfs.items():
        if n=='guide': join(parts,f'{OUT_}/viinkar-brand-guide.pdf','विinkar brand guide')
        elif n[:5]=='home/': join(parts,f'{OUT_}/print-at-home/{n[5:]}.pdf','विinkar '+n[7:].replace('-',' ')+', A4')
        else: join(parts,f'{OUT_}/print/{n}.pdf','विinkar '+n.replace('-',' '),3)
    print(len(jobs),'files')
if __name__=='__main__': main(*sys.argv[1:])
