"""The sound of the films: music and effects for the reel, effects alone for the outro.  python3 build_sound.py [folder with the films]
puts it into the finished films, the pictures stay as they are; build_film.py does the same at the end. The effects, the drums, the strings and the room are worked out here. Sanai and harmonium come from
FluidR3 (MIT licence): apt install fluidsynth fluid-soundfont-gm. Every moment is taken from film.js, so a change there may need one here."""
import math, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np
SR=48000; FONT='/usr/share/sounds/sf2/FluidR3_GM.sf2'; TAU=2*math.pi; LENGTH=dict(reel=11.4,outro=4.6); NAMES=dict(reel='coming-soon-dadar-reel',outro='viinkar-outro')
START,BEAT=.085,.44125                  # the ball lands on the first beat, and in the last scene exactly 16 beats later
PINK,END=3.0,6.9; LAST=END+.16          # TIMES of build_film.py; the ending starts a little after END
db=lambda x:10**(x/20)
hz=lambda n:440*2**((n-69)/12)
# ---- tools
class Bus:
    def __init__(s,sec): s.a=np.zeros((round(sec*SR),2))
    def add(s,t,x,gain=0.,pan=0.):
        """x at t seconds; pan -1 left ... 1 right"""
        if x.ndim==1: a=(pan+1)*math.pi/4; x=np.stack([x*math.cos(a),x*math.sin(a)],1)*math.sqrt(2)
        i=round(t*SR); j=max(0,-i); x=x[j:max(j,len(s.a)-i)]; s.a[i+j:i+j+len(x)]+=x*db(gain); return s
def secs(d): return np.arange(round(d*SR))/SR
def tone(f,d,parts,attack=.0015):
    """a struck thing: parts = (times the pitch, loudness, seconds until it has faded to a third)"""
    t=secs(d); return sum(a*np.sin(TAU*f*r*t+i)*np.exp(-t/q) for i,(r,a,q) in enumerate(parts) if f*r<SR*.45)*np.minimum(1,t/attack)*fade(len(t))
def fade(n,k=400): e=np.ones(n); k=min(k,n); e[-k:]=np.linspace(1,0,k); return e
def bend(f,env): return np.sin(TAU*np.cumsum(f)/SR)*env
def shaped(x,gain): return np.fft.irfft(np.fft.rfft(x,axis=0)*(gain(np.fft.rfftfreq(len(x),1/SR))[:,None] if x.ndim>1 else gain(np.fft.rfftfreq(len(x),1/SR))),len(x),axis=0)
def noise(d,lo,hi,rng):
    x=shaped(rng.standard_normal(round(d*SR)),lambda f:1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4)); return x/np.abs(x).max()
def air(d,centre,wide,loud,rng,side=None):
    """moving air: noise whose height (Hz), width (octaves), loudness 0..1 and side follow curves over 0..1"""
    N,H=1024,256; n=round(d*SR); w=np.sqrt(np.hanning(N+1)[:-1]); lf=np.log2(np.maximum(np.fft.rfftfreq(N,1/SR),20)); out=np.zeros((n+2*N,2)); both=rng.standard_normal(n+2*N)
    for c in(0,1):
        x=.75*both+.66*rng.standard_normal(n+2*N)
        for k in range(0,n+N,H):
            u=min(1,max(0,(k-N/2)/n)); g=np.exp(-.5*((lf-math.log2(centre(u)))/wide(u))**2); g/=math.sqrt((g*g).sum()/len(g))+1e-9
            s=side(u) if side else 0; out[k:k+N,c]+=np.fft.irfft(np.fft.rfft(x[k:k+N]*w)*g,N)*w*loud(u)*(math.cos((s+1)*math.pi/4) if c==0 else math.sin((s+1)*math.pi/4))
    return out[N//2:N//2+n]*.18
def room(rt=1.05,seed=7):
    """a warm room: the high tones die away sooner"""
    n=round(1.7*SR); t=np.arange(n)/SR; rng=np.random.default_rng(seed); x=rng.standard_normal((n,2)); o=np.zeros((n,2)); e=[0,250,1000,3500,8000,24001]
    for lo,hi,q in zip(e,e[1:],(1.0,1.05,.95,.6,.32)): o+=shaped(x,lambda f:((f>=lo)&(f<hi))*1.)*(10**(-3*t/(rt*q)))[:,None]
    o*=np.minimum(1,t/.012)[:,None]
    for i,(ms,a) in enumerate(((7,.9),(11,.8),(17,.7),(24,.6),(33,.5),(41,.4))): o[round(ms*SR/1000),i%2]+=a*9
    o=np.concatenate([np.zeros((round(.012*SR),2)),o]); return o/np.sqrt((o**2).sum(0))
ROOM=None
def wet(x,gain):
    global ROOM
    if ROOM is None: ROOM=room()
    m=1<<(len(x)+len(ROOM)).bit_length(); r=np.fft.irfft(np.fft.rfft(x,m,axis=0)*np.fft.rfft(ROOM,m,axis=0),m,axis=0)[:len(x)]
    return x+shaped(r,lambda f:1/(1+(180/np.maximum(f,1))**4))*db(gain)
def loudness(x):
    """LUFS (ITU-R BS.1770)"""
    f=np.fft.rfftfreq(len(x),1/SR); z=np.exp(-1j*TAU*f/SR); h=lambda b,a:np.abs((b[0]+b[1]*z+b[2]*z*z)/(1+a[0]*z+a[1]*z*z))
    k=h((1.53512485958697,-2.69169618940638,1.19839281085285),(-1.69065929318241,.73248077421585))*h((1,-2,1),(-1.99004745483398,.99007225036621))
    p=np.fft.irfft(np.fft.rfft(x,axis=0)*k[:,None],len(x),axis=0)**2; c=np.concatenate([[0],np.cumsum(p.sum(1))]); w,s=round(.4*SR),round(.1*SR); i=np.arange(0,max(1,len(x)-w+1),s); e=(c[np.minimum(i+w,len(x))]-c[i])/w
    L=lambda e:-.691+10*np.log10(np.maximum(e,1e-12)); e=e[L(e)>-70]
    return -70. if not len(e) else float(L(e[L(e)>L(e.mean())-10].mean()))
def limit(x,top=db(-1.6),B=16,k=14):
    """nothing gets louder than top: the volume steps back a moment before a peak"""
    n=len(x)//B*B; p=np.abs(x[:n]).max(1).reshape(-1,B).max(1); q=np.pad(p,k,mode='edge'); m=np.lib.stride_tricks.sliding_window_view(q,2*k+1).max(1); g=np.minimum(1,top/np.maximum(m,1e-9)); r=1-math.exp(-B/SR/.09)
    for i in range(1,len(g)): g[i]=min(g[i],g[i-1]+(1-g[i-1])*r)
    w=np.hanning(2*k+3)[1:-1]; g=np.convolve(np.pad(g,k,mode='edge'),w/w.sum(),'valid'); y=x.copy(); y[:n]*=np.interp(np.arange(n),np.arange(len(g))*B+B/2,g)[:,None]; y[n:]*=g[-1]; return y
# ---- the curves of film.js
hit=lambda f:1/(4*f)                    # a spring reaches its place for the first time after this long
def pen_time(y): return (y/4)**(1/3) if y<.5 else 1-(2*(1-y))**(1/3)/2     # when the pen has written the share y
def pops(d=108,rows=5,W=1080):
    """(moment, side) of every granny square that pops up"""
    return sorted((((abs(x-W/2)/W*1.1+(rows-1-r)*.16)*.55),(x-W/2)/W*1.3) for r in range(rows) for i in range(-6,7) for x in[W/2+(d if r%2 else 0)+2*d*i] if -d<=x<=W+d)
SOON=(1245.4,[282.0,384.5,577.0,122.4,365.4,672.3,329.8,384.5,384.5,365.4]); DADAR=(1609.6,[338.3,435.8,678.6,574.6,678.6,574.6,263.5]); LOGO=(1772.1,[256.7,281.6,203.0,335.3,320.4,281.6,335.3,248.2,290.0,68.0,168.1,256.7,121.7,213.6,150.3,248.2])     # length of the thread and of every written letter
# ---- the effects
def tok(n,v=1.): return v*tone(hz(n),.5,((1,1,.13),(3.93,.30,.035),(9.4,.09,.012)))+v*.10*np.pad(noise(.006,1500,9000,np.random.default_rng(n))*np.exp(-secs(.006)/.0015),(0,round(.494*SR)))
def bubble(f,v=1.,d=.075): t=secs(d); return v*bend(f*(1+1.15*np.minimum(1,t/.05)**1.5),np.minimum(1,t/.002)*np.exp(-t/.021))*fade(len(t),200)
def bell(n,v=1.,d=2.2): return v*(tone(hz(n),d,((1,1,.62),(2.0,.32,.40),(2.76,.22,.20),(5.40,.10,.07)))+.5*tone(hz(n)*1.0022,d,((1,1,.55),(2.0,.25,.35))))
def tap(v=1.): return v*(tone(2150,.4,((1,1,.055),(1.62,.7,.040),(2.43,.45,.026),(3.44,.25,.015)))+.6*tone(870,.4,((1,1,.018),(2.7,.4,.008))))        # the hook, metal on wood
def ghungroo(d,v,rng,rate=70):
    """a string of little bells"""
    b=Bus(d+.35)
    for t in np.sort(rng.uniform(0,d,round(rate*d))): f=rng.uniform(3300,7200); b.add(t,tone(f,.22,((1,1,.045),(1.51,.6,.03),(1.93,.35,.02))),20*math.log10(v*rng.uniform(.25,1)*(math.sin(math.pi*min(1,t/d*.95+.05))+.1)),rng.uniform(-.5,.5))
    return b.a
def ge(f=92,up=1.42,v=1.,d=.6): t=secs(d); q=f*(1+(up-1)*(1-np.exp(-t/.055))*np.exp(-t/.6)); e=np.minimum(1,t/.003)*np.exp(-t/.17); p=TAU*np.cumsum(q)/SR; return v*(np.sin(p)+.45*np.sin(2*p)*np.exp(-t/.12)+.22*np.sin(3*p)*np.exp(-t/.07))*e*fade(len(t))+v*.28*np.pad(noise(.02,150,900,np.random.default_rng(3))*np.exp(-secs(.02)/.006),(0,round((d-.02)*SR)))      # the deep side of the drum, the palm slides up
def ball(b,t,up=0):
    """the ball falls in, lands and swings on its thread"""
    b.add(t+.075,ge(118,1.55,.95),-3); b.add(t+.08,np.pad(noise(.05,180,1300,np.random.default_rng(8))*np.exp(-secs(.05)/.012),(0,200)),-9); u=secs(.34); b.add(t+.12,bend(300+190*np.sin(math.pi*u/.34),np.sin(math.pi*u/.34)**2),-25+up)
def zoom(b,t,rng):
    """the thread is pulled up, the camera goes back, the hook slides in from the left and stops"""
    b.add(t+.38,air(.72,lambda u:2100*(.30**u),lambda u:.75,lambda u:math.sin(math.pi*u**.75)**2,rng),-7)
    u=secs(.27); b.add(t+.45,bend(480*(3.5**(u/.27)),np.sin(math.pi*np.minimum(1,u/.27)**1.4)**1.5),-27,-.2)
    b.add(t+.52,air(.42,lambda u:1500+4300*math.sin(math.pi*u**.6),lambda u:.55,lambda u:math.sin(math.pi*u**.55)**2,rng,lambda u:-.8+1.5*u),-6); b.add(t+.862,tap(),-13,.35)
def write(b,t0,t1,line,rng,up=0):
    """the yarn writes: a soft rustle as fast as the pen, and a small stitch at every letter"""
    speed=lambda u:12*u*u if u<.5 else 12*(1-u)**2
    b.add(t0,air(t1-t0,lambda u:2600+900*math.sin(u*31),lambda u:.6,lambda u:(speed(u)/3)**.7*(.62+.38*math.sin(TAU*(t1-t0)*u*8.5)),rng,lambda u:-.35+.8*u),-16+up)
    total=line[0]+sum(line[1]); n=line[0]
    for i,l in enumerate(line[1]): b.add(t0+(t1-t0)*pen_time(n/total),np.pad(noise(.012,1800,6500,rng)*np.exp(-secs(.012)/.003),(0,99)),-21+up,-.1+.6*i/len(line[1])); n+=l
def squares(b,t,rng,both=False):
    """every granny square pops up with its own little sound"""
    notes=(74,76,78,81,83,86,88,90)
    for s,side in pops():
        for k in range(1+both): b.add(t+s+.055+rng.uniform(-.008,.008)+k*.013,bubble(hz(notes[rng.integers(len(notes))])*.8,1),-21+rng.uniform(-4,2),max(-.9,min(.9,side)))
def strip(b,t,rng):
    """the crocheted strip runs up the screen: rising air, and a stitch for every row that passes"""
    b.add(t-.16,air(.98,lambda u:260*(13**min(1,u*1.05)),lambda u:.95-.35*u,lambda u:(math.sin(math.pi*u**1.5)**1.6),rng),0)
    for i in range(17):
        y=(i+.5)/17; lo,hi=0,1
        for _ in range(30): m=(lo+hi)/2; lo,hi=(m,hi) if m*m*(3-2*m)<y else (lo,m)
        b.add(t+.62*lo,tone(1150*1.045**i,.06,((1,1,.012),(2.4,.5,.006))),-19+i*.22,(-.45,.45)[i%2])
def town(b,rng):
    """दादर: hook, letters, the pin is drawn, the ball drops into it, the pin lands"""
    t=PINK; b.add(t+.34,air(.42,lambda u:1500+4300*math.sin(math.pi*u**.6),lambda u:.55,lambda u:math.sin(math.pi*u**.55)**2,rng,lambda u:-.8+1.5*u),-7); b.add(t+.68,tap(),-14,.35)
    for i,n in enumerate((81,83,85,86)): b.add(t+.55+i*.10+hit(1.5),tok(n),-6,-.4+.27*i)
    u=secs(.62); b.add(t+.80,bend(560*(2.1**(u/.62)),np.sin(math.pi*u/.62)**1.3),-29,-.15)
    b.add(t+1.12+hit(1.6),bubble(330,1,.16),-5,-.2); b.add(t+1.12+hit(1.6),tok(81),-9,-.2)
    land=t+1.42+hit(1.6); b.add(land,ge(84,1.5,1.1,.8),1); b.add(land,na(293.66),-3,-.12); b.add(land,np.pad(noise(.06,120,900,rng)*np.exp(-secs(.06)/.014),(0,99)),-7); b.add(land+.02,ghungroo(.32,.5,rng),-10); b.add(land+.004,bell(86,.8,1.6),-15,.1)
    b.add(t+3.0,ghungroo(.36,.55,rng,60),-9); write(b,t+1.55,t+2.65,DADAR,rng)
def ending(b,t,rng,up=0,notes=(69,71,74,76,78,81,83)):
    ball(b,t,up*.6); zoom(b,t,rng)
    for i,n in enumerate(notes[:2]): b.add(t+.70+i*.10+hit(1.5),tok(n),-6,-.55+.12*i)
    for i,n in enumerate(notes[2:]): b.add(t+.86+(i+2)*.075+hit(1.6),tok(n),-6.5,-.2+.18*i)
    write(b,t+1.05,t+2.45,LOGO,rng,up); squares(b,t+1.25,rng,True)
    p=t+2.42+hit(1.5)-.05; b.add(p-.02,bubble(420,1,.13),-7); b.add(p,bell(81),-13,-.12); b.add(p+.11,bell(86),-11,.12); b.add(p+.11,bell(93,.5),-17,.3)
    for s in np.sort(rng.uniform(.18,.95,13)): b.add(p+s,tone(hz(rng.choice((98,100,102,105,107,110))),.7,((1,1,.17),(2.01,.3,.08))),-30+rng.uniform(-4,2)-6*s,rng.uniform(-.8,.8))
def effects(film):
    rng=np.random.default_rng(11); b=Bus(LENGTH[film])
    if film=='outro': ending(b,0,rng,8); return b.a                                          # no music around it, so the quiet sounds may be louder
    ball(b,0); zoom(b,0,rng)
    for i,n in enumerate((74,76,78,79,81)): b.add(.70+i*.085+hit(1.5),tok(n),-6,-.5+.25*i)
    write(b,1.10,2.35,SOON,rng); squares(b,1.15,rng); strip(b,PINK,rng); town(b,rng); strip(b,END-.12,rng); ending(b,LAST,rng,notes=(74,76,78,79,81,83,84)); return b.a
# ---- the music: a tune of our own in the way of a Marathi lavani, in D: sanai and harmonium, tuntuna, dholki, dhol, tasha, manjira and ghungroo
# a round has 8 matras, two to a beat; the scenes begin on the first matra of a round (0, 16, 32) and the name of the shop comes at 43
at=lambda k:START+k*BEAT/2
TUNE=[(0,81,1,'up'),(1,81,.5),(1.5,83,.5),(2,84,1,'up'),(3,83,.5),(3.5,81,.5),(4,79,.5),(4.5,81,.5),(5,78,1,'up'),(6,76,.5),(6.5,77,.5),(7,76,.5),(7.5,74,.5),
      (8,74,1,'turn'),(9,78,.5),(9.5,79,.5),(10,81,1,'up'),(11,81,.5),(11.5,79,.5),(12,78,.5),(12.5,79,.5),(13,81,.5),(13.5,83,.5),(14,84,.5),(14.5,83,.5),(15,81,.33),(15.33,83,.33),(15.66,85,.34),
      (16,86,1.5),(17.5,84,.5),(18,83,.5),(18.5,84,.5),(19,81,.8,'up'),(22,78,.5),(22.5,79,.5),(23,81,.5),(23.5,83,.5),
      (24,84,1,'slow'),(25,83,.5),(25.5,84,.5),(26,83,.5),(26.5,81,.5),(27,79,1,'up'),(28,78,.5),(28.5,79,.5),(29,81,.5),(29.5,79,.5),(30,77,.5),(30.5,76,.5),(31,74,.25),(31.25,78,.25),(31.5,81,.25),(31.75,85,.25),
      (32,86,1.5,'slow'),(33.5,84,.5),(34,83,.5),(34.5,84,.5),(35,81,1,'turn'),(36,79,.5),(36.5,81,.5),(37,78,.9,'up'),(38,78,.5),(38.5,79,.5),(39,81,.9),(40,79,.5),(40.5,81,.5),(41,83,.9),(42,81,.5),(42.5,85,.5),(43,86,6.5,'turn')]     # (matra, note, length, how it begins). All seven notes with both ga and both ni, as lavanis have them: with only five it sounds Chinese
SCALE=[74+12*o+n for o in(-2,-1,0,1) for n in(0,2,4,5,7,9,10)]; above=lambda p:min(q for q in SCALE if q>p); below=lambda p:max(q for q in SCALE if q<p)
def midi(events,sec):
    """events = (seconds, bytes) -> what the instruments of the soundfont make of them"""
    vlq=lambda n:bytes([*[(n>>s&127)|128 for s in(21,14,7) if n>>s],n&127]); d=b'\0\xff\x51\x03'+(500000).to_bytes(3,'big'); k=0
    for t,e in sorted(events,key=lambda e:e[0]): n=max(k,round(t*2000)); d+=vlq(n-k)+e; k=n
    d+=vlq(4000)+b'\xff\x2f\0'
    with tempfile.TemporaryDirectory() as q:
        open(q+'/a.mid','wb').write(b'MThd\0\0\0\x06\0\0\0\x01\x03\xe8MTrk'+len(d).to_bytes(4,'big')+d)
        subprocess.run(['fluidsynth','-q','-ni','-R','0','-C','0','-g','0.7','-r',str(SR),'-O','float','-T','raw','-F',q+'/a.raw',FONT,q+'/a.mid'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); x=np.fromfile(q+'/a.raw',np.float32).reshape(-1,2).astype(float)
    return Bus(sec).add(0,x).a
def sanai(tune,sec,seed,off=0.,late=0.):
    """one player, one breath: every note slides in from the one before, long notes begin to tremble. Two voices take turns, so that each can slide on its own"""
    rng=np.random.default_rng(seed); e=[]; last=None
    for c in(0,1): e+=[(0,bytes([0xC0|c,111])),(0,bytes([0xB0|c,101,0])),(0,bytes([0xB0|c,100,0])),(0,bytes([0xB0|c,6,12]))]
    for i,(k,p,n,*how) in enumerate(tune):
        c=i%2; how=how[0] if how else ''; t0=at(k)+late+rng.uniform(-.005,.007); d=n*BEAT/2; joined=last and abs(last[1]-k)<.01; N=round(d*1000)+60; x=np.zeros(N+100); x[:100]=last[0]-p if joined else below(p)-p; u=above(p)-p; l=below(p)-p
        if how=='up': x[100:155]=u
        if how=='turn' and n<2: x[100:150]=u; x[215:275]=u; x[275:330]=l*.6
        if how=='turn' and n>2: x[100:170]=0; x[170:230]=u; x[230:300]=0; x[300:360]=l
        w=np.hanning({'slow':150}.get(how,52)+2)[1:-1]; x=np.convolve(np.pad(x,len(w),mode='edge'),w/w.sum(),'same')[len(w):-len(w)][100:]; t=np.arange(N)/1000
        if d>.38: x=x+np.clip((t-.24)/.3,0,1)*.30*np.sin(TAU*(5.5*t+.25*np.sin(TAU*.7*t)))
        x=x+off+.04*np.sin(TAU*1.3*t+rng.uniform(0,6)); e+=[(t0+j/1000,bytes([0xE0|c,b&127,b>>7])) for j in range(0,N,5) for b in[int(np.clip(8192+x[j]/12*8192,0,16383))]]
        breath=np.interp(t/d,(0,.12,.45,1),(98,116,122,104) if d>.38 else (112,118,116,108)); e+=[(t0+j/1000,bytes([0xB0|c,11,round(breath[j])])) for j in range(0,N,20)]
        e+=[(t0+.001,bytes([0x90|c,p,int(np.clip((108 if k%2==0 else 96)+rng.integers(-5,6),1,127))])),(t0+d+(.012 if n<2 else 0),bytes([0x80|c,p,0]))]; last=(p,k+n)
    return midi(e,sec)
def keys(program,notes,sec,seed=5):
    rng=np.random.default_rng(seed); e=[(0,bytes([0xC0,program]))]
    for k,p,n,v in notes: t=max(.01,at(k)+rng.uniform(-.006,.008)); e+=[(t,bytes([0x90,p,v])),(t+n*BEAT/2,bytes([0x80,p,0]))]
    return midi(e,sec)
# the drums. Dholki: the high side is tuned to D, on the deep side the palm slides
def na(f=293.66,v=1.): return v*(tone(f,.6,((1,.30,.20),(2,1,.17),(3,.75,.12),(4,.35,.07),(5,.2,.05)))*.62+.30*np.pad(noise(.008,1500,8000,np.random.default_rng(1))*np.exp(-secs(.008)/.002),(0,round(.592*SR))))
def tin(f=293.66,v=1.): return v*tone(f,.8,((1,1,.30),(2,.5,.15),(3,.22,.08),(4,.1,.04)))*.8
def ti(v=1.): return v*(np.pad(noise(.03,700,4200,np.random.default_rng(2))*np.exp(-secs(.03)/.007),(0,round(.07*SR)))*.55+tone(620,.1,((1,.4,.018),(2.1,.2,.010))))
def dhol(v=1.): t=secs(1.); return ge(66,1.25,v,1.)+v*.5*np.pad(noise(.05,90,1100,np.random.default_rng(6))*np.exp(-secs(.05)/.010),(0,round(.95*SR)))
def tasha(v,rng): return v*(np.pad(noise(.05,900,7000,rng)*np.exp(-secs(.05)/.013),(0,round(.05*SR)))*.8+tone(rng.uniform(505,520),.1,((1,.5,.020),(1.59,.4,.016),(2.14,.3,.012),(2.92,.2,.008))))
def manjira(v=1.,long=1): d=1.6 if long else .16; return v*(tone(2349,d,((1,1,.42 if long else .03),(1.0065,.8,.36 if long else .03),(2.72,.45,.20 if long else .02),(2.735,.35,.17 if long else .02),(5.1,.2,.08 if long else .01)))*.5+.3*np.pad(noise(.008,3000,12000,np.random.default_rng(9))*np.exp(-secs(.008)/.002),(0,round((d-.008)*SR))))
def zanj(v,rng):
    """big cymbals, struck together"""
    t=secs(1.9); f=np.exp(rng.uniform(math.log(900),math.log(10500),70)); return v*sum(rng.uniform(.3,1)*np.sin(TAU*a*t+rng.uniform(0,6))*np.exp(-t/(.62*(1800/a)**.45)) for a in f)/14*np.minimum(1,t/.004)*fade(len(t))
def tuntuna(v,rng,f=293.66):
    """one steel string over a skin: it is pulled hard, so the tone starts too high and falls into place"""
    t=secs(.42); ph=TAU*np.cumsum(f*(1+.045*np.exp(-t/.022)))/SR; x=sum(math.sin(math.pi*i*.13)/i**.55*np.sin(ph*i*math.sqrt(1+.00025*i*i))*np.exp(-t/(.17/(1+.10*i))) for i in range(1,24)); x=shaped(x,lambda q:.35+np.exp(-.5*(np.log2(np.maximum(q,1)/1150)/.75)**2)); return v*x/np.abs(x).max()*np.minimum(1,t/.0008)*fade(len(t))
GAT={'dha':lambda b,t,v:(b.add(t,ge(84,1.72,v,.7),-2,-.15),b.add(t,na(v=v),-5,.18)),'ge':lambda b,t,v:b.add(t,ge(92,1.6,v,.45),-4,-.15),'na':lambda b,t,v:b.add(t,na(v=v),-4.5,.18),'ti':lambda b,t,v:b.add(t,ti(v),-6,.2),'dhin':lambda b,t,v:(b.add(t,ge(80,1.85,v,.7),-2.5,-.15),b.add(t,tin(v=v),-6,.18))}
THEKA=((0,'dha',1),(2,'ti',.5),(3,'na',.9),(5,'ti',.45),(6,'dhin',.95),(7,'na',.6),(8,'na',.85),(10,'ti',.5),(11,'na',.9),(12,'ge',.55),(13,'ge',.7),(14,'dhin',1),(15,'na',.65))        # 3+3+2, twice in a round
def dholki(sec):
    b=Bus(sec); rng=np.random.default_rng(21); hit_=lambda k,n,v:GAT[n](b,at(k)+rng.uniform(-.004,.004),v*rng.uniform(.93,1.05))
    for start,until in((0,16),(8,13),(16,6),(24,13),(32,12)):
        for i,n,v in THEKA:
            if i<until: hit_(start+i/2,n,v)
    for start in(14.5,31): 
        for i,(n,v) in enumerate((('ti',.6),('na',.65),('ti',.65),('na',.8),('ti',.7),('na',.95))[:round((math.ceil(start/8)*8-start)*4)]): hit_(start+i*.25,n,v)
    hit_(19,'dha',1)
    for i,(n,v) in enumerate((('ti',.5),('ti',.55),('na',.7),('ti',.55),('na',.75),('ge',.7),('na',.85),('dhin',.95))): hit_(22+i*.25,n,v)
    for k in(38,40,42): hit_(k,'na',.85); hit_(k+.5,'ti',.75); hit_(k+1,'dha',1.1)                        # tihai: the same three times, and the last stroke is the end
    return b.a
def others(sec):
    """dhol, tasha, manjira, big cymbals, ghungroo and tuntuna, each on its own"""
    o={n:Bus(sec) for n in('dhol','tasha','manjira','zanj','ghungroo','tuntuna')}; rng=np.random.default_rng(31); add=lambda n,k,x,g=0,pan=0:o[n].add(at(k)+rng.uniform(-.003,.004),x,g,pan); rest=lambda k:19<k<22 or k>=43
    for k,v in((0,1),(8,.8),(16,1.1),(24,.85),(32,1.1),(35,.7),(36,.85),(39,.9),(41,1),(43,1.3)): add('dhol',k,dhol(v))
    for a,z in((14,16),(30,32),(42,43)):
        n=round((z-a)*4)
        for i in range(n): add('tasha',a+(z-a)*i/n,tasha(.25+.75*(i/n)**1.4,rng),0,.25)
    for k in range(43):
        if not rest(k) and not(k>38 and k%2==0): add('manjira',k,manjira(1 if k%4==0 else .5 if k%2==0 else .32,k%4==0 or k>38),0,-.4)
    add('manjira',43,manjira(1.2),0,-.4)
    for k,v in((0,.8),(16,1),(32,1),(43,1.2)): add('zanj',k,zanj(v,rng))
    for k in range(43):
        if not rest(k+.5): o['ghungroo'].add(at(k+.5 if k<38 else k)-.01,ghungroo(.08,.9 if k%2 else .6,rng,95),0,.45)
    for k in range(43):
        if rest(k): continue
        add('tuntuna',k,tuntuna(1 if k%2==0 else .75,rng),0,-.25)
        if k%2: add('tuntuna',k+.5,tuntuna(.6,rng),0,-.25)
    add('tuntuna',43,tuntuna(1,rng),0,-.25); return {n:x.a for n,x in o.items()}
def music(sec=LENGTH['reel'],lead='peti'):
    """lead: peti (harmonium) or sanai"""
    low=[(k,p-12,n*.94,100 if k%2==0 else 86) for k,p,n,*_ in TUNE]; low+=[(k-.17,above(p)-12,.16,76) for k,p,n,*h in TUNE if h and h[0]=='up' and k]; low+=[(k+q,p+z-12,.13,80) for k,p,n,*h in TUNE if h and h[0]=='turn' and n<2 for q,z in((.42,0),(.56,above(p)-p))]
    high=[(k,p+12,n,round(v*.8)) for k,p,n,v in low]; drone=[(a,p,b-a,64) for a,b in((0,19.7),(22,49.5)) for p in(50,57,62)]
    jobs=dict(low=lambda:keys(20,low,sec),high=lambda:keys(20,high,sec),drone=lambda:keys(20,drone,sec),dholki=lambda:dholki(sec),others=lambda:others(sec))
    if lead=='sanai': jobs.update(sanai=lambda:sanai(TUNE,sec,3))
    with ThreadPoolExecutor(4) as pool: raw=dict(zip(jobs,pool.map(lambda j:j(),jobs.values())))
    raw.update(raw.pop('others')); mix=np.zeros((round(sec*SR),2)); space=mix.copy(); global STEMS; STEMS={}
    LEVEL=dict(sanai=(0,.06,-2),low=(0,-.12,-5),high=(-4.5,.12,-5),drone=(-13,0,-6),dholki=(1.5,None,-6),dhol=(-6,None,-8),tasha=(-13,None,-4),manjira=(-12,None,0),zanj=(-14,None,-2),ghungroo=(-13,None,-2),tuntuna=(-7.5,None,-4)); back=-6 if lead=='sanai' else 0     # loudness, side, share of the room
    for k,x in raw.items():
        g,side,far=LEVEL[k]; g+=back if k in('low','high') else 0; assert np.abs(x).max()>1e-4,k+' is silent'
        if k=='sanai': x=shaped(x,lambda f:1/(1+(330/np.maximum(f,1))**4)/np.sqrt(1+(f/6500)**4))
        elif k in('low','high','drone'): x=shaped(x,lambda f:1/(1+(120/np.maximum(f,1))**4)/np.sqrt(1+(f/7000)**2))
        if k=='dholki': x=np.tanh(x/np.abs(x).max()*1.8)                                                        # a little rougher, so that the deep strokes are heard on a phone too
        x=x*db(-20+g-loudness(x))
        if side is not None: a=(side+1)*math.pi/4; m=x.mean(1); x=.3*x+.7*np.stack([m*math.cos(a),m*math.sin(a)],1)*math.sqrt(2)
        STEMS[k]=x; mix+=x; space+=x*db(far)
    return mix+wet(space,-9)-space
def sound(film,to,parts=False,lead='peti'):
    fx=wet(effects(film),-10); n=len(fx); t=np.arange(n)/SR; x=fx*db((-19.5 if film=='reel' else -16)-loudness(fx))
    if film=='reel':
        m=music(lead=lead); m*=db(-17.5-loudness(m)); dip=np.ones(n)                                                       # the music makes room while a strip runs up
        for a,b in((PINK-.02,PINK+.60),(END-.16,END+.24)): dip*=1-.32*np.exp(-((t-(a+b)/2)/((b-a)*.55))**4)
        if parts: write_wav(to[:-4]+'-music.wav',m); write_wav(to[:-4]+'-effects.wav',x)
        x=x+m*dip[:,None]
    x=shaped(x,lambda f:1/(1+(32/np.maximum(f,1))**4)); x*=np.minimum(1,t/.003)[:,None]; tail=.75 if film=='reel' else .6; x*=(np.clip((n/SR-t)/tail,0,1)**1.5)[:,None]
    aim=-14. if film=='reel' else -15.
    for _ in range(4): x=limit(x*db(aim-loudness(x)))
    write_wav(to,x); return x
def write_wav(to,x):
    import wave
    w=wave.open(to,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); r=np.random.default_rng(1); w.writeframes(np.clip(np.round(x*32767+r.uniform(-.5,.5,x.shape)+r.uniform(-.5,.5,x.shape)),-32768,32767).astype('<i2').tobytes()); w.close()
def main(folder,want=tuple(NAMES)):
    for film in want:
        name=NAMES[film]
        with tempfile.TemporaryDirectory() as q:
            f=os.path.join(folder,name+'.mp4'); x=sound(film,q+'/s.wav'); subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-i',q+'/s.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',q+'/n.mp4'],check=True); subprocess.run(['cp',q+'/n.mp4',f],check=True); print(name,round(loudness(x),1),'LUFS')
if __name__=='__main__': main(sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','branding','video'))
