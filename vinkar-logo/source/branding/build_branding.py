"""Builds everything in vinkar-logo/branding.   python3 build_branding.py [part of a file name]
Needs: pip install numpy shapely fonttools uharfbuzz pypdf, and node with playwright"""
import json, subprocess, tempfile
from render import *
OUT_=os.path.join(ROOT,'branding')
def join(pdfs):
    """front and back in one PDF, with the cutting line stored where printers look for it (trim box)"""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import RectangleObject
    os.makedirs(OUT_+'/print',exist_ok=True); mm=72/25.4
    for n in dict.fromkeys(p[0] for p in pdfs):
        w_=PdfWriter()
        for _,q,w,h in [p for p in pdfs if p[0]==n]:
            r=PdfReader(q); assert len(r.pages)==1,(n,len(r.pages)); g=r.pages[0]; full=RectangleObject([0,0,(w+6)*mm,(h+6)*mm])
            g.mediabox=g.cropbox=g.bleedbox=full; g.trimbox=g.artbox=RectangleObject([3*mm,3*mm,(w+3)*mm,(h+3)*mm]); w_.add_page(g)
        w_.add_metadata({'/Title':'विinkar '+n.replace('-',' ')}); w_.compress_identical_objects(); w_.write(f'{OUT_}/print/{n}.pdf')
def main(want=''):
    tmp=tempfile.mkdtemp(); jobs=[]
    def job(name,doc,w,h,**o):
        f=os.path.join(tmp,name.replace('/','_')+f'{len(jobs)}.html'); open(f,'w').write(doc); jobs.append(dict(html=f,w=round(w),h=round(h),**o))
    for n,f in INSTAGRAM.items():
        if want in 'instagram/'+n: p=f(); job(n,html(p),p['w'],p['h'],png=f'{OUT_}/instagram/{n}.png')
    pdfs=[]
    for n,(fs,w,h,rad) in PRINT.items():                     # one PDF page per side: finished size + 3 mm on every side
        if want not in 'print/'+n: continue
        for i,f in enumerate(fs): p=f(); q=f'{tmp}/{n}-{i}.pdf'; pdfs.append((n,q,w,h)); job(n,html(p,shift=30,w=p['w']+60,h=p['h']+60),p['w']+60,p['h']+60,pdf=q,mm=[w+6,h+6])
    if want in 'pattern/granny-pattern':
        p=tile(); job('tile',html(p),1080,1080,png=f'{OUT_}/pattern/granny-pattern.png',scale=2); os.makedirs(OUT_+'/pattern',exist_ok=True)
        open(OUT_+'/pattern/granny-pattern.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080"><rect width="1080" height="1080" fill="{LILAC}"/>{defs()}{patch(1080,1080,135)}</svg>')
    json.dump(jobs,open(tmp+'/jobs.json','w')); subprocess.run(['node',os.path.join(ROOT,'source','branding','shoot.js'),tmp+'/jobs.json'],check=True); join(pdfs); print(len(jobs),'files')
if __name__=='__main__': main(*sys.argv[1:2])
