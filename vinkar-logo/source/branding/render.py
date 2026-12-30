"""pieces -> HTML files for the browser; used by build_branding.py"""
import os
from pieces import *
FACES=''.join(f"@font-face{{font-family:'{n}';font-weight:{w};src:url(file://{FONTS}/{f}.ttf)}}" for n,w,f in(('Rozha One',400,'RozhaOne-Regular'),('Baloo 2',400,'Baloo2-Regular'),('Baloo 2',500,'Baloo2-Medium'),('Baloo 2',600,'Baloo2-SemiBold'),('Baloo 2',700,'Baloo2-Bold')))
def html(p,radius=0,shift=0,w=None,h=None):
    w,h=w or p['w'],h or p['h']
    return (f'<!doctype html><html lang="en"><meta charset="utf-8"><style>{FACES}html,body{{margin:0;background:transparent}}</style><body>'
        f'<div style="position:relative;width:{w}px;height:{h}px;overflow:hidden;border-radius:{radius};background:{p["bg"]}"><div style="position:absolute;left:{shift}px;top:{shift}px;width:{p["w"]}px;height:{p["h"]}px">{p["html"]}</div></div></body></html>')
