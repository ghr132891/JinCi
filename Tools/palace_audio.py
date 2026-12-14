"""Render five original water-palace cues. Python standard library, 48 kHz mono PCM."""
from array import array
from math import exp, sin, cos, pi, tanh, sqrt, log10
from pathlib import Path
from random import Random
import sys
import wave

RATE=48000
TAU=2*pi
OUT=Path(__file__).resolve().parents[1]/'Saved'/'PalaceAudio'


class Cue:
    def __init__(self, seconds, seed):
        self.audio=[0.] * round(seconds*RATE)
        self.rand=Random(seed)

    def voice(self, start, seconds, fn):
        first=round(start*RATE)
        count=round(seconds*RATE)
        for i in range(min(count,len(self.audio)-first)):
            self.audio[first+i] += fn(i/RATE)*min(1., (count-1-i)/280)

    def noise(self,start,seconds,low,high,envelope):
        # A band-limited stream, shaped independently per layer.
        a,b=(1-exp(-TAU*f/RATE) for f in (low,high))
        slow=fast=0.
        def sample(t):
            nonlocal slow,fast
            n=self.rand.uniform(-1,1)
            slow+=a*(n-slow)
            fast+=b*(n-fast)
            return (fast-slow)*envelope(t)
        self.voice(start,seconds,sample)

    def bronze(self, at, note, volume, length, gentle=False):
        # Split modes produce the slow beating of a struck bronze cavity.
        modes=[(1,1.,1.35),(1.008,.27,1.85),(2.003,.32,2.5),(3.14,.12,5),
               (4.03,.08,4.8),(5.29,.025,7)] if gentle else [
               (.501,.41,1.85),(1,.75,1.1),(1.006,.40,1.48),(1.54,.19,2.4),
               (2.032,.37,2.1),(2.041,.2,2.55),(2.768,.21,3.7),
               (3.846,.084,4.25),(4.77,.063,5.1),(6.073,.035,12)]
        for ratio,gain,decay in modes:
            omega=TAU*note*ratio
            phase=self.rand.random()*.32
            self.voice(at,length,lambda t:
                volume*gain*(1-exp(-t*(220 if gentle else 600)))*exp(-decay*t)*sin(omega*t+phase))
        self.noise(at,.09,500,4400,lambda t:volume*.45*(1-exp(-700*t))*exp(-70*t))

    def drops(self, start, count, span, amount):
        # Small collapsing air pockets with a rising resonance.
        for _ in range(count):
            at=start+self.rand.random()*span
            base=self.rand.uniform(395,2080)
            life=self.rand.uniform(.008,.037)
            gain=amount*self.rand.uniform(.1,1.)
            self.voice(at,life*4,lambda t:
                gain*(1-exp(-3100*t))*exp(-t/life)*sin(TAU*base*t*(1+.28*t/life)))

    def save(self,name,peak):
        # Short early reflections suggest a vaulted chamber, followed by
        # gentle saturation, DC blocking and a click-free release.
        buf=self.audio
        for delay,gain in ((.037,.19),(.059,-.123),(.087,.102),(.143,.088)):
            n=round(RATE*delay)
            for i in range(n,len(buf)):
                buf[i]+=gain*buf[i-n]
        norm=1/max(abs(x) for x in buf)
        y=x0=0.
        for i,x in enumerate(buf):
            y=.9977*y+x-x0
            x0=x
            fade=min(1,i/80,(len(buf)-i-1)/(RATE*.061))
            buf[i]=tanh(y*norm*1.15)*fade
        scale=32767*peak/max(abs(x) for x in buf)
        pcm=array('h',(round(v*scale) for v in buf))
        rms=sqrt(sum(x*x for x in pcm)/len(pcm))/32767
        assert pcm[0]==pcm[-1]==0 and max(abs(x) for x in pcm)<32000 and .014<rms<.4
        if sys.byteorder!='little': pcm.byteswap()
        OUT.mkdir(parents=True,exist_ok=True)
        with wave.open(str(OUT/('S_'+name+'.wav')),'wb') as f:
            f.setparams((1,2,RATE,len(pcm),'NONE','not compressed'))
            f.writeframes(pcm.tobytes())
        print(f'{name:8} {len(pcm)/RATE:.2f}s, peak {20*log10(peak):.1f} dBFS, RMS {20*log10(rms):.1f} dBFS')


def render():
    c=Cue(2,224)
    c.bronze(0,392,.66,2.)
    c.save('Chime',.66)

    c=Cue(.4,165)
    c.noise(0,.24,125,1420,lambda t:1.5*(1-exp(-320*t))*exp(-19*t))
    c.noise(.017,.25,1800,7200,lambda t:.38*(1-exp(-150*t))*exp(-14*t))
    c.voice(.008,.10,lambda t:.14*sin(TAU*(176-590*t)*t)*exp(-28*t))
    c.drops(.012,32,.19,.073)
    c.save('Splash',.51)

    c=Cue(1.4,650)
    for low,high,vol in ((60,570,1.6),(560,2530,.41),(1300,5800,.10)):
        c.noise(0,1.4,low,high,lambda t:vol*(.13+.87*sin(pi*(t/1.4)**1.6)**2)*
                (.85+.15*sin(TAU*(3+2*t)*t)))
    for hz,gain in ((73.42,.13),(110,.087),(147.63,.056),(222,.028)):
        c.voice(0,1.4,lambda t:gain*sin(TAU*hz*(t+.10*t*t))*
                (.7+.3*cos(TAU*(2+t)*t))*sin(pi*t/1.4)**.65)
    c.drops(.4,86,.9,.027)
    c.save('Surge',.78)

    c=Cue(3.,581)
    for low,high,gain in ((50,400,1.65),(400,1700,.67),(2200,5800,.17)):
        c.noise(0,3.,low,high,lambda t:gain*(1-exp(-4*t))*(.66+.24*sin(TAU*2.3*t))*
                min(1,(3.-t)*2))
    for at in (0.,.48,.88,1.24,1.59,1.92,2.24,2.55,2.84):
        for f,g in ((95,.4),(189,.22),(385,.12),(718,.084)):
            hz=f*c.rand.uniform(.93,1.05)
            c.voice(at,.27,lambda t:g*sin(TAU*(hz-40*t)*t)*exp(-19*t)*(1-exp(-850*t)))
        c.noise(at+.022,.26,80,1400,lambda t:1.5*(1-exp(-140*t))*exp(-16*t))
        c.drops(at+.03,18,.15,.049)
    c.save('Wheel',.74)

    c=Cue(2.,412)
    for at,hz,vol in ((0.,293.665,.48),(.134,329.628,.39),(.272,440.,.38),
                      (.405,493.883,.31),(.568,587.330,.34),(.783,783.991,.27)):
        c.bronze(at,hz,vol,2-at,True)
    c.drops(.36,22,.59,.014)
    c.save('Clear',.72)


if __name__=='__main__':
    render()
