"""Gathers the brand page in one folder: python3 build_page.py <folder> [folder with the branding]. Run build_branding.py first; for the page with your phone
number and email, build_mine.py, and give its folder here, with CONTACT=contact.json.
With --web it makes a website of its own, ready to upload to Cloudflare Pages: python3 build_page.py --web <folder> [folder with the branding]"""
import glob, re, shutil, subprocess, sys, tempfile, json
from concurrent.futures import ProcessPoolExecutor
import boards, guide
from render import *
from PIL import Image
MINE=os.path.dirname(os.path.abspath(__file__)); WEB='--web' in sys.argv; ARGS=[a for a in sys.argv[1:] if a!='--web']; OUT=os.path.abspath(ARGS[0]); B=os.path.abspath(ARGS[1]) if len(ARGS)>1 else os.path.join(ROOT,'branding'); PAGE=os.path.join(MINE,'page')
def small(job):
    """a light copy for the page"""
    src,dst,width,crop=job; i=Image.open(src); i=i.convert('RGBA' if i.mode in('RGBA','P') and i.convert('RGBA').getextrema()[3][0]<255 else 'RGB')
    if crop: i=i.crop(crop)
    if i.width>width: i=i.resize((width,round(i.height*width/i.width)),Image.LANCZOS)
    os.makedirs(os.path.dirname(dst),exist_ok=True); i.save(dst,**(dict(quality=88,method=6) if '/video/' in dst else dict(lossless=True,quality=70,method=4)))
def edge(name,night,d=50,rows=3):
    w,h=8*d,rows*d; body=defs(night)+patch(w,h,d,d,False,rows,x0=d,night=night)          # the points face up, the last row is cut through its middle
    open(os.path.join(OUT,name),'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>')
def part(name):
    """index.html and page.js hold both pages, the one in Claude and the website: a line with only the word claude, website or both says for whom the next lines are"""
    out,who=[],'both'
    for line in open(os.path.join(PAGE,name)):
        m=re.fullmatch(r'\s*(?:/\*|<!--) (both|claude|website) (?:\*/|-->)\s*',line)
        if m: who=m[1]
        elif who in('both','website' if WEB else 'claude'): out.append(line)
    open(os.path.join(OUT,name),'w').write(''.join(out))
def website(tmp):
    """what a website needs besides: a note that keeps it out of search engines, a page for wrong addresses, and an icon (the short logo, a little closer)"""
    open(os.path.join(OUT,'_headers'),'w').write('/*\n  X-Robots-Tag: noindex\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n')
    shutil.copy(os.path.join(PAGE,'404.html'),OUT)
    v=open(os.path.join(ROOT,'final/on-colour/viinkar-vi-on-lilac.svg')).read(); ground='<rect width="1080" height="1080"'; assert v.count(ground)==1
    v=v.replace('viewBox="0 0 1080 1080"','viewBox="90 81 900 900"'); open(os.path.join(OUT,'icon.svg'),'w').write(v.replace(ground,'<rect x="90" y="81" width="900" height="900" rx="210"'))
    q=os.path.join(tmp,'icon'); open(q+'.html','w').write(html(page_(180,180,LILAC,v.replace('width="1080" height="1080" role','width="180" height="180" role'))))
    return dict(html=q+'.html',png=os.path.join(OUT,'icon.png'),w=180,h=180)
def main():
    os.makedirs(OUT,exist_ok=True); tmp=tempfile.mkdtemp(); jobs=[]
    for f in('index.html','page.js'): part(f)
    shutil.copytree(B,os.path.join(OUT,'files'),dirs_exist_ok=True); names=sorted(os.path.relpath(os.path.join(a,f),B) for a,_,fs in os.walk(B) for f in fs)
    json.dump(names,open(os.path.join(OUT,'files.json'),'w'),indent=0); open(os.path.join(OUT,'texts.js'),'w').write(''.join(f'window.{n}={json.dumps(l,ensure_ascii=False)};\n' for n,l in(('TEXTS',guide.TEXTS),('POSTS',guide.POSTS))))
    for d,w in(('instagram/**',540),('print/pictures',700),('logos',1200)):
        for f in glob.glob(f'{B}/{d}/*.png',recursive=True):
            r=os.path.relpath(f,B)[:-4]
            if not re.search('wrapping|highlights|reel-size',r): jobs.append((f,f'{OUT}/t/{r}.webp',w,None))
    edge('edge.svg',False); edge('edge-violet.svg',True)
    for n,t in(('coming-soon-dadar-reel','2.6'),('viinkar-outro','4.4')): f=os.path.join(tmp,n+'.png'); subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',t,'-i',f'{B}/video/{n}.mp4','-frames:v','1',f],check=True); jobs.append((f,f'{OUT}/t/video/{n}.webp',720,None))
    jobs.append((B+'/video/coming-soon-dadar-cover.png',OUT+'/t/video/coming-soon-dadar-cover.webp',720,None))
    q=os.path.join(tmp,'phone'); open(q+'.html','w').write(html(page_(420,860,'transparent',boards.phone())))
    json.dump([dict(html=q+'.html',png=q+'.png',w=420,h=860,scale=2)]+([website(tmp)] if WEB else []),open(q+'.json','w')); subprocess.run(['node',os.path.join(MINE,'shoot.js'),q+'.json'],check=True); jobs.append((q+'.png',OUT+'/t/phone.webp',840,None))
    with ProcessPoolExecutor(4) as pool: list(pool.map(small,jobs))
    n=[os.path.join(a,f) for a,_,fs in os.walk(OUT) for f in fs]; print(len(n),'files',round(sum(map(os.path.getsize,n))/1e6,1),'MB')
if __name__=='__main__': main()
