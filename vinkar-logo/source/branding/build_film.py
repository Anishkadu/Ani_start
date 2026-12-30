"""The films in vinkar-logo/branding/video:  python3 build_film.py [reel] [outro] [cover]     (needs ffmpeg, and node with playwright)"""
import json, shutil, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from film_parts import *
BRAND=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); VIDEO=os.path.join(BRAND,'branding','video'); HERE_=os.path.dirname(os.path.abspath(__file__)); FPS=30
FAST=dict(reel=[(0,1.2),(3.0,4.5),(6.75,8.3),(9.45,9.8)],outro=[(0,1.35),(2.4,2.75)]); BLUR=8          # seconds in which things move fast: there each picture is eight pictures laid over each other, like a camera sees it
TIMES=dict(pink=3.0,end=6.9); LENGTH=dict(reel=11.4,outro=4.6)
def page(tmp):
    soon=word_parts('लवकरच','coming soon',150,262,gap=44); dadar=word_parts('दादर','to dadar',170,236,edge=-900); dadar['hookline']=MH
    data=dict(handle=text_part('@'+CONTACT['insta']),logo=logo_parts(),soon=soon,dadar=dadar,ball=ball_d(),defs=defs(False)+defs(True)+defs('pink'),times=TIMES,pin=dict(x=344,up=10,k=.92),colours=dict(LILAC=LILAC,VIOLET=VIOLET,PINK=PINK,BUTTER=BUTTER,WHITE=WHITE,ROSE=ROSE))
    f=os.path.join(tmp,'film.html'); js=open(os.path.join(HERE_,'film.js')).read()
    open(f,'w').write(f'<!doctype html><meta charset="utf-8"><style>html,body{{margin:0;background:#fff}}</style><body><script>window.DATA={json.dumps(data,ensure_ascii=False)}</script><script>{js}</script></body>'); return f
def shots(html,film,times,folder,scale=1):
    os.makedirs(folder,exist_ok=True); j=os.path.join(folder,'shots.json'); json.dump(dict(html=html,film=film,times=times,folder=folder,scale=scale),open(j,'w')); subprocess.run(['node',os.path.join(HERE_,'shoot_film.js'),j],check=True)
def blend(job):
    from PIL import Image
    src,dst=job
    if len(src)==1: shutil.move(src[0],dst); return
    Image.fromarray(np.round(np.mean([np.asarray(Image.open(f).convert('RGB'),np.float32) for f in src],axis=0)).astype(np.uint8)).save(dst,compress_level=1)
def main(want=('reel','outro')):
    tmp=tempfile.mkdtemp(); html=page(tmp); os.makedirs(VIDEO,exist_ok=True)
    for film in want:
        d=os.path.join(tmp,film); n=round(LENGTH[film]*FPS); part=[[i/FPS+j/BLUR/FPS/2 for j in range(BLUR)] if i and any(a<=i/FPS<b for a,b in FAST[film]) else [i/FPS] for i in range(n)]
        raw=d+'-raw'; shots(html,film,[round(t,5) for p in part for t in p],raw); os.makedirs(d,exist_ok=True); k=0; todo=[]
        for i,p in enumerate(part): todo.append(([f'{raw}/{k+j:05d}.png' for j in range(len(p))],f'{d}/{i:05d}.png')); k+=len(p)
        with ProcessPoolExecutor(4) as pool: list(pool.map(blend,todo,chunksize=4))
        name=dict(reel='coming-soon-dadar-reel',outro='viinkar-outro')[film]
        subprocess.run(['ffmpeg','-y','-loglevel','error','-framerate',str(FPS),'-i',d+'/%05d.png','-f','lavfi','-i','anullsrc=channel_layout=stereo:sample_rate=48000','-shortest','-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p','-c:v','libx264','-preset','slow','-crf','14','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','128k','-movflags','+faststart',f'{VIDEO}/{name}.mp4'],check=True)
        print(film,n,'pictures')
def stills():
    """the cover of the reel and the same picture as a post: the reel at 6.4 seconds"""
    from PIL import Image
    tmp=tempfile.mkdtemp(); shots(page(tmp),'reel',[6.4],tmp); i=Image.open(tmp+'/00000.png').convert('RGB'); os.makedirs(VIDEO,exist_ok=True)
    i.save(VIDEO+'/coming-soon-dadar-cover.png',optimize=True); i.crop((0,240,1080,1590)).save(os.path.join(BRAND,'branding','instagram','announcements','coming-soon-dadar.png'),optimize=True); print('cover and post')
if __name__=='__main__':
    want=sys.argv[1:] or ['reel','outro','cover']; films=[w for w in want if w!='cover']
    if films: main(films)
    if 'cover' in want: stills()
