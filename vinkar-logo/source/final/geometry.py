"""Small drawing kit: cubic curves, pen strokes with changing width, joins and cuts, and clean curve output.
Shapes are kept as very dense outlines while drawing and are refitted with a few smooth cubic curves at the end.
Everything is drawn with y pointing up; it is flipped only when written to SVG.
Needs: pip install numpy shapely fonttools"""
import math, numpy as np
from shapely import affinity
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen

# ---------- outlines
def _flatten(rec,step=1.6):
    out=[];cur=[]
    for o,a in rec:
        if o=='moveTo': cur=[a[0]]
        elif o=='lineTo':
            if math.dist(cur[-1],a[0])>1e-6: cur.append(a[0])
        elif o in('curveTo','qCurveTo'):
            q=[cur[-1],*a]
            if o=='qCurveTo' and len(q)>3:
                on=[q[0]]; off=q[1:-1]
                for i,c in enumerate(off): on+=[c,((c[0]+off[i+1][0])/2,(c[1]+off[i+1][1])/2) if i<len(off)-1 else q[-1]]
                q=on
            k=2 if o=='qCurveTo' else 3
            for i in range(0,len(q)-1,k):
                s=[np.array(z,float) for z in q[i:i+k+1]]; ln=sum(math.dist(x,y) for x,y in zip(s,s[1:])); n=max(6,int(ln/step))
                for j in range(1,n+1):
                    t=j/n;u=1-t; z=u*u*s[0]+2*u*t*s[1]+t*t*s[2] if k==2 else u**3*s[0]+3*u*u*t*s[1]+3*u*t*t*s[2]+t**3*s[3]
                    if math.dist(cur[-1],z)>1e-6: cur.append((float(z[0]),float(z[1])))
        else:
            if len(cur)>2: out.append(cur)
            cur=[]
    return out
def P(d):
    """SVG path data (y up) -> shape; contours inside others are holes"""
    r=RecordingPen(); parse_path(d,r); g=None
    for c in _flatten(r.value):
        p=Polygon(c).buffer(0); g=p if g is None else g.symmetric_difference(p)
    return g
def union(*ps): return unary_union([p for p in ps if p is not None])
def sub(a,*bs): return a.difference(unary_union(bs)) if bs else a
def meet(a,b): return a.intersection(b)
def move(p,x,y=0): return affinity.translate(p,x,y)
def aff(p,a=1,b=0,c=0,d=1,e=0,f=0): return affinity.affine_transform(p,[a,c,b,d,e,f])
def grow(p,r): return p.buffer(r,quad_segs=24)
def soften(p,out=5,inn=4):
    """round the outer corners by `out` and the inner corners by `inn`"""
    if inn: p=p.buffer(inn,quad_segs=16).buffer(-inn,quad_segs=16)
    if out: p=p.buffer(-out,quad_segs=16).buffer(out,quad_segs=16)
    return p
def circle(x,y,r): return Point(x,y).buffer(r,quad_segs=96)
def parts(p): return [p] if p.geom_type=='Polygon' else [g for g in getattr(p,'geoms',[]) if g.geom_type=='Polygon']

# ---------- pen strokes
def chain(ctrl,n=70):
    """points and unit tangents along a chain of cubics"""
    out=[]
    for i in range(0,len(ctrl)-1,3):
        a,b,c,d=(np.array(q,float) for q in ctrl[i:i+4])
        for j in range(n+1):
            if i and not j: continue
            t=j/n; u=1-t
            p=u**3*a+3*u*u*t*b+3*u*t*t*c+t**3*d; v=3*u*u*(b-a)+6*u*t*(c-b)+3*t*t*(d-c)
            if np.hypot(*v)<1e-6: v=(d-a) if j==0 else (d-b)
            out.append((p,v/np.hypot(*v)))
    return out
def through(pts,start=None,end=None):
    """smooth (curvature-continuous) spline through points -> cubic control points; start/end: tangent directions"""
    p=np.array(pts,float); n=len(p)-1
    d=np.maximum(np.hypot(*(p[1:]-p[:-1]).T),1e-6)**.6; h=d
    A=np.zeros((n+1,n+1)); B=np.zeros((n+1,2))
    for i in range(1,n):
        A[i,i-1]=h[i]; A[i,i]=2*(h[i-1]+h[i]); A[i,i+1]=h[i-1]
        B[i]=3*(h[i]*(p[i]-p[i-1])/h[i-1]+h[i-1]*(p[i+1]-p[i])/h[i])
    def unit(v,q): v=np.array(v,float); return v/np.hypot(*v)*math.dist(*q)
    if start is None: A[0,0]=2;A[0,1]=1;B[0]=3*(p[1]-p[0])/h[0]
    else: A[0,0]=1;B[0]=unit(start,(p[0],p[1]))/h[0]
    if end is None: A[n,n]=2;A[n,n-1]=1;B[n]=3*(p[n]-p[n-1])/h[n-1]
    else: A[n,n]=1;B[n]=unit(end,(p[n],p[n-1]))/h[n-1]
    m=np.linalg.solve(A,B); out=[tuple(p[0])]
    for i in range(n): out+=[tuple(p[i]+m[i]*h[i]/3),tuple(p[i+1]-m[i+1]*h[i]/3),tuple(p[i+1])]
    return out
def trace(f,t0,t1,n):
    """any smooth function t -> point as cubic control points"""
    out=[]; h=(t1-t0)/n; e=h*1e-3; g=lambda t:np.array(f(t),float); v=lambda t:(g(t+e)-g(t-e))/(2*e)
    for i in range(n+1):
        t=t0+i*h; p,d=g(t),v(t)*h/3; out+=([] if i==0 else [tuple(p-d)])+[tuple(p)]+([] if i==n else [tuple(p+d)])
    return out
def bridge(p0,d0,k0,p1,d1,k1,n=12):
    """connects two curves without any visible joint: same direction and same curvature at both ends. Of all such curves it
    takes the calmest one, whose bend changes the least on the way."""
    p0,p1=np.array(p0,float),np.array(p1,float); d0,d1=[np.array(d,float)/math.hypot(*d) for d in(d0,d1)]; N=lambda d:np.array([-d[1],d[0]]); D=math.dist(p0,p1)
    base=lambda t:(1-10*t**3+15*t**4-6*t**5,t-6*t**3+8*t**4-3*t**5,(t*t-3*t**3+3*t**4-t**5)/2,(t**3-2*t**4+t**5)/2,-4*t**3+7*t**4-3*t**5,10*t**3-15*t**4+6*t**5)
    q=lambda B,a,b:p0*B[0]+d0*a*B[1]+N(d0)*k0*a*a*B[2]+N(d1)*k1*b*b*B[3]+d1*b*B[4]+p1*B[5]
    B=base(np.linspace(0,1,161)[:,None])
    def rough(a,b):
        v=np.gradient(q(B,a,b),axis=0); s=np.hypot(*v.T); k=np.gradient(np.unwrap(np.arctan2(v[:,1],v[:,0])))/s; k,s=k[2:-2],s[2:-2]
        flip=np.sum(np.minimum(k*np.sign(k0+k1),0)**2*s)*D*4e3                       # never bend the other way
        return np.sum((np.gradient(k)/s)**2*s)*D**3+flip
    g=np.arange(.35,2.61,.15)*D; a,b=min(((x,y) for x in g for y in g),key=lambda z:rough(*z)); h=.075*D
    steps=0
    while h>.004*D:
        steps+=1
        if steps>400: raise ValueError('no room for this curve')
        z=min(((a+i*h,b+j*h) for i in(-1,0,1) for j in(-1,0,1) if min(a+i*h,b+j*h)>.2*D),key=lambda z:rough(*z)); h,a,b=(h/2,a,b) if z==(a,b) else (h,*z)
    return trace(lambda t:q(base(t),a,b),0,1,n)
def widths(knots):
    """monotone (no overshoot) curve through (t,width) knots"""
    x=np.array([k[0] for k in knots],float); y=np.array([k[1] for k in knots],float)
    h=np.diff(x); s=np.diff(y)/h; m=np.zeros(len(x)); m[0],m[-1]=s[0],s[-1]
    for i in range(1,len(x)-1):
        if s[i-1]*s[i]>0: w1,w2=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/s[i-1]+w2/s[i])
    def f(t):
        i=min(max(int(np.searchsorted(x,t)-1),0),len(h)-1); u=(min(max(t,x[0]),x[-1])-x[i])/h[i]
        return (1+2*u)*(1-u)**2*y[i]+u*(1-u)**2*h[i]*m[i]+u*u*(3-2*u)*y[i+1]+u*u*(u-1)*h[i]*m[i+1]
    return f
def pen(ctrl,w,cap=(1,1),n=70):
    """stroke along cubics; w = number or [(t,width),...]; cap: 1 round, 0 flat"""
    q=chain(ctrl,n); L=np.concatenate([[0],np.cumsum([math.dist(a[0],b[0]) for a,b in zip(q,q[1:])])]); L/=L[-1]
    f=widths(w) if isinstance(w,(list,tuple)) else (lambda t:w)
    H=[f(t)/2 for t in L]; N=[np.array([-v[1],v[0]]) for _,v in q]
    quads=[]
    for i in range(len(q)-1):
        a,b=q[i][0],q[i+1][0]; z=[a+N[i]*H[i],b+N[i+1]*H[i+1],b-N[i+1]*H[i+1],a-N[i]*H[i]]
        g=Polygon(z); quads.append(g if g.is_valid else g.convex_hull)
    for k,i in((0,0),(1,-1)):
        if cap[k]: quads.append(Point(*q[i][0]).buffer(H[i],quad_segs=32))
    return unary_union(quads).buffer(.02).buffer(-.02)

# ---------- clean output: refit every outline with as few cubic curves as possible
def _fit(p,t1,t2,err,out,depth=0):
    n=len(p)
    if n<=3 or depth>40:
        d=math.dist(p[0],p[-1])/3; out.append((p[0]+t1*d,p[-1]+t2*d,p[-1])); return
    u=np.concatenate([[0],np.cumsum(np.hypot(*(p[1:]-p[:-1]).T))]); u/=u[-1]
    for it in range(8):
        b0,b1,b2,b3=(1-u)**3,3*u*(1-u)**2,3*u*u*(1-u),u**3
        A1,A2=np.outer(b1,t1),np.outer(b2,t2); X=p-np.outer(b0+b1,p[0])-np.outer(b2+b3,p[-1])
        C=np.array([[np.sum(A1*A1),np.sum(A1*A2)],[np.sum(A1*A2),np.sum(A2*A2)]]); Y=np.array([np.sum(A1*X),np.sum(A2*X)])
        D=np.linalg.det(C); L=math.dist(p[0],p[-1])
        a=np.linalg.solve(C,Y) if abs(D)>1e-9 else np.array([L/3,L/3])
        if a[0]<L*1e-3 or a[1]<L*1e-3: a=np.array([L/3,L/3])
        c1,c2=p[0]+t1*a[0],p[-1]+t2*a[1]
        Q=np.outer(b0,p[0])+np.outer(b1,c1)+np.outer(b2,c2)+np.outer(b3,p[-1]); E=np.hypot(*(Q-p).T); k=int(E.argmax())
        if E[k]<err: out.append((c1,c2,p[-1])); return
        if E[k]>err*60: break
        d1=3*(np.outer((1-u)**2,c1-p[0])+np.outer(2*u*(1-u),c2-c1)+np.outer(u*u,p[-1]-c2)); d2=6*(np.outer(1-u,c2-2*c1+p[0])+np.outer(u,p[-1]-2*c2+c1))
        num=np.sum((Q-p)*d1,1); den=np.sum(d1*d1,1)+np.sum((Q-p)*d2,1); u=np.clip(u-np.where(np.abs(den)>1e-9,num/np.where(den==0,1,den),0),0,1); u=np.maximum.accumulate(u)
    k=min(max(k,1,int(n*.15)),n-2,int(n*.85)+1); m=min(2,k,n-1-k)                    # points are evenly spaced, so this short chord is the true tangent
    t=p[k-m]-p[k+m]; t=t/np.hypot(*t)
    _fit(p[:k+1],t1,t,err,out,depth+1); _fit(p[k:],-t,t2,err,out,depth+1)
def _even(s,step=.35):
    """the same line with evenly spaced points"""
    l=np.concatenate([[0],np.cumsum(np.hypot(*(s[1:]-s[:-1]).T))]); t=np.linspace(0,l[-1],max(9,int(l[-1]/step)+1))
    return np.c_[np.interp(t,l,s[:,0]),np.interp(t,l,s[:,1])]
def refit(p,err=.06,corner=24,straight=6):
    """list of contours: [start, segments] with segments ('L',p) or ('C',a,b,p)"""
    res=[]
    for g in parts(p):
        for ring in(g.exterior,*g.interiors):
            c=np.array(ring.coords)[:-1]
            if Polygon(c).area<4: continue                      # no dust
            keep=[0]                                            # drop doubled points
            for i in range(1,len(c)):
                if math.dist(c[i],c[keep[-1]])>.05: keep.append(i)
            if math.dist(c[keep[0]],c[keep[-1]])<.05: keep.pop()
            q=c[keep]
            while True:                                         # merge collinear runs so straight sides are one line
                d=np.roll(q,-1,0)-q; l=np.hypot(*d.T); e=np.roll(d,1,0); m=np.roll(l,1); cr=np.abs(e[:,0]*d[:,1]-e[:,1]*d[:,0])/(l*m); k=cr>2e-5
                if k.all() or k.sum()<3: break
                k2=k.copy(); idx=np.where(~k)[0]; k2[:]=True; k2[idx[::2]]=False; q=q[k2]
            n=len(q); d=np.roll(q,-1,0)-q; l=np.hypot(*d.T); a=np.arctan2(d[:,1],d[:,0])
            turn=np.abs((a-np.roll(a,1)+np.pi)%(2*np.pi)-np.pi)*180/np.pi
            cut={i for i in range(n) if turn[i]>corner}|{j%n for i in range(n) if l[i]>straight for j in(i,i+1)}
            if not cut: cut={int(q[:,0].argmin())}
            cut=sorted(cut); segs=[]; start=q[cut[0]]
            for i,j in zip(cut,cut[1:]+[cut[0]+n]):
                s=q[[k%n for k in range(i,j+1)]]
                if len(s)==2: segs.append(('L',s[1])); continue
                s=_even(s)
                def tan(z,line):
                    if line is not None: return line
                    m=max(1,min(3,len(z)//8)); v=z[m]-z[0]; w=z[2*m]-z[0]; v=2*v/np.hypot(*v)-w/np.hypot(*w); return v/np.hypot(*v)
                pi=(i-1)%n; ni=j%n
                t1=tan(s,d[pi]/l[pi] if l[pi]>straight and turn[i%n]<corner else None)
                t2=tan(s[::-1],-d[ni]/l[ni] if l[ni]>straight and turn[ni]<corner else None)
                if i%n==j%n: m=max(1,min(4,len(s)//12)); t1=s[m]-s[-1-m]; t1=t1/np.hypot(*t1); t2=-t1
                o=[]; _fit(s,t1,t2,err,o); segs+=[('C',*z) for z in o]
            res.append((start,segs))
    return res
def svg(p,k=1,x=0,y=0,nd=2):
    """SVG path data: scaled by k, flipped, with the origin at x,y"""
    N=lambda v:(f'{v:.{nd}f}'.rstrip('0').rstrip('.') or '0').replace('-0 ','0 ')
    F=lambda q:N(x+q[0]*k)+' '+N(y-q[1]*k)
    return ''.join('M'+F(s)+''.join(('L'+F(g[1])) if g[0]=='L' else 'C'+' '.join(F(z) for z in g[1:]) for g in gs)+'Z' for s,gs in refit(p))
def nodes(p): return sum(len(g) for _,g in refit(p))
