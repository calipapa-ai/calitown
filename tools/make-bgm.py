# 쓰는 법: 빈 폴더에서 실행(fluidsynth, ffmpeg, numpy, musescore-general-soundfont 필요) -> out.mp3 를 winter-bgm.mp3 로 복사하고 index.html 의 ?v= 올리기
# 원곡: 겨울 마을의 마법 왈츠 (직접 작곡). MIDI -> fluidsynth(MuseScore General, MIT) -> mp3
import random,struct,re,subprocess
random.seed(53)
BPM=112;TPQ=480;BARS=64
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def p(n):
    m=re.match(r'([A-G])([#b]?)(\d)',n);return 12*(int(m[3])+1)+N[m[1]]+{'#':1,'b':-1,'':0}[m[2]]
ch={}  # name:(channel,program,vol,pan,rev)
INS=dict(cel=(0,8,104,72,88),harp=(1,46,96,40,80),flute=(2,73,92,56,80),oboe=(3,68,80,70,75),strs=(4,48,88,52,85),slow=(5,49,84,76,90),
 pizz=(6,45,80,60,70),horn=(7,60,82,34,90),choir=(8,52,64,64,105),glock=(10,9,64,84,95),cello=(11,42,88,90,75),bass=(12,43,80,96,60),bsn=(13,70,74,44,70),timp=(14,47,72,54,85),trem=(15,44,56,60,90))
ev=[]
def note(i,t,d,n,v):
    c=INS[i][0];n=p(n) if isinstance(n,str) else n
    j=random.gauss(0,.011);v=max(12,min(118,int(v+random.gauss(0,4))))
    a=max(0,int((t+j)*TPQ));b=max(a+20,int((t+j+d)*TPQ));ev.append((a,1,bytes([0x90|c,n,v])));ev.append((b,0,bytes([0x80|c,n,0])))
def cc(i,t,k,v): ev.append((max(0,int(t*TPQ)),-1,bytes([0xB0|INS[i][0],k,int(v)])))
def swell(i,t,d,a,b,c):
    for k in range(13):
        u=k/12;v=a+(b-a)*min(1,u*2) if u<.5 else b+(c-b)*(u*2-1);cc(i,t+d*u,11,v)
def line(i,t,s,v,leg=.96,oct=0):
    for w in s.split():
        n,d=w.split(':');d=float(d)
        if n!='r':note(i,t,d*leg,p(n)+12*oct,v+(5 if (t%3)<.01 else 0))
        t+=d
    return t
# 화음: (베이스, 구성음)
C={'Am':('A2','A3 C4 E4'),'F':('F2','A3 C4 F4'),'Bo':('B2','B3 D4 F4'),'E7':('E2','G#3 D4 E4'),'Dm':('D3','A3 D4 F4'),'Bb':('Bb2','Bb3 D4 F4'),
 'C#o':('C#3','A3 C#4 G4'),'Fm':('F2','Ab3 C4 F4'),'C':('C3','G3 C4 E4'),'G7':('G2','G3 B3 F4'),'Ab':('Ab2','Ab3 C4 Eb4'),'Gm':('G2','G3 Bb3 D4'),'D7':('D3','F#3 C4 D4'),'A7':('A2','G3 C#4 E4'),'FM':('F2','A3 C4 E4'),'Ebm':('Eb3','Gb3 Bb3 Eb4')}
A='Am Am F F Bo E7 Am A7 Dm Dm Fm Am Bb Bb E7 E7'.split()
A2='Am Am F F Bo E7 Am A7 Dm Dm Fm Am Bb E7 Am G7'.split()
B='C C Ab Ab C G7 C C Fm Fm C A7 Dm Bb E7 E7'.split()
A3='Am Am F F Bo E7 Am A7 Dm Dm Fm Am Bb E7 Am E7'.split()
H=A+A2+B+A3
# 주제: 반음으로 맴돌다가 위로 뛰어오르는 여섯 마디 단위
T1='E5:1.5 F5:.5 E5:1 C5:2 A4:1 C5:1.5 D5:.5 C5:1 A4:3 D5:1 F5:1 G#5:1 B5:2 G#5:1 A5:3 r:1 G5:1 E5:1 F5:1.5 G5:.5 F5:1 D5:2 A4:1 Ab5:1.5 G5:.5 F5:1 E5:3 D5:1 F5:1 Bb5:1 '
E1='A5:2 F5:1 G#5:1 E5:1 D5:1 B4:3'
E2='G#5:1.5 F5:.5 D5:1 A4:3 r:1 B4:1 D5:1'
T2='E5:2 G5:1 C6:2 B5:1 Ab5:2 C6:1 Eb6:3 E5:1 G5:1 C6:1 D6:1.5 C6:.5 B5:1 C6:3 r:3 Ab5:2 F5:1 C6:1.5 Bb5:.5 Ab5:1 G5:2 E5:1 C#6:3 D6:1.5 C6:.5 A5:1 Bb5:2 F5:1 G#5:1 B5:1 D6:1 E6:3'
E3='G#5:1.5 F5:.5 D5:1 A5:3 r:3'
def harm(b0,seq,mode):
    for k,c in enumerate(seq):
        t=(b0+k)*3;bass,notes=C[c];ns=[p(x) for x in notes.split()]
        if mode=='celesta':
            note('harp',t,2.6,p(bass),50)
            for j,q in enumerate((1,1.5,2,2.5)): note('harp',t+q,1.2,ns[j%3]+(12 if j==3 else 0),38)
            if k>=4:note('pizz',t,.4,p(bass),50)
            if k>=8:
                for n in ns:note('trem',t,2.95,n+12,44)
        elif mode=='waltz':
            note('cello',t,.9,p(bass),66);note('bass',t,.7,max(28,p(bass)-12),62)
            for q in (1,2):
                for n in ns:note('pizz',t+q,.35,n,50)
            for j in range(6):note('harp',t+j*.5,1,([ns[0],ns[1],ns[2],ns[0]+12,ns[2],ns[1]][j]),36)
            for n in ns[:2]:note('slow',t,2.95,n,46)
        elif mode=='warm':
            note('cello',t,2.9,p(bass),70);note('bass',t,2.8,max(28,p(bass)-12),56)
            for n in ns:note('slow',t,3,n,58);note('choir',t,3,n+12,46)
            for j in range(6):note('harp',t+j*.5,1.2,([p(bass)+12,ns[0],ns[1],ns[2],ns[0]+12,ns[1]+12][j]),46)
        elif mode=='full':
            note('bass',t,.9,max(28,p(bass)-12),80);note('cello',t,.95,p(bass),82);note('bsn',t,.8,p(bass),62)
            for q in (1,2):
                for n in ns:note('pizz',t+q,.35,n,64);note('horn',t+q,.45,n,42)
            for n in ns:note('choir',t,3,n+12,58)
            for j in range(6):note('strs',t+j*.5,.45,([ns[0]+12,ns[1]+12,ns[2]+12,ns[1]+12,ns[2]+12,ns[1]+12][j]),46)
            if k%4==0:note('timp',t,1,'A2' if c in('Am','F','Dm') else 'E2',56)
# A 첼레스타 혼자
harm(0,H[0:16],'celesta');line('cel',0,T1+E1,78,1.3)
line('cel',12*3,'D6:1 F6:1 Bb6:1 A6:2 F6:1',42,1.2)
# A' 플루트 + 첼레스타 메아리
harm(16,H[16:32],'waltz');line('flute',48,T1+E2,80,.97);line('cel',48,T1+E2,44,1.2,1)
line('oboe',48+24,'A4:3 F4:3 Ab4:3 C5:3 Bb4:2 D5:1 B4:3 C5:3 B4:3',58)
# B 현과 호른
harm(32,H[32:48],'warm');line('strs',96,T2,84,1.0);line('horn',96,T2,58,1.0,-1);line('slow',96,T2,52,1.0,-1)
for b in range(32,48,4):
    for j in range(12):note('cel',b*3+9+j*.25,.6,[72,76,79,84,88,91,96,91,88,84,79,76][j] if b in(32,36) else [72,77,81,84,89,93,96,93,89,84,81,77][j] if b==40 else [71,74,76,80,83,86,88,92,95,98,100,104][j],34)
# A'' 전체
harm(48,H[48:64],'full');line('strs',144,T1+E3,92,.98);line('flute',144,T1+E3,76,.97,1);line('cel',144,T1+E3,74,1.2,1);line('glock',144,T1+E3,36,.9,1);line('horn',144+24,'D4:3 A4:3 Ab4:3 A4:3 Bb4:3 G#4:3 A4:6',66)
for i in ('strs','slow','choir','flute','trem','oboe','horn'):
    for b in range(0,64,4):swell(i,b*3,11.8,74,112,82)
swell('strs',186,5.8,96,70,20);swell('choir',186,5.8,96,70,20)
L=BARS*3;base=list(ev);ev=[]
for r in range(3):ev+=[(a+r*L*TPQ,o,m) for a,o,m in base]
head=[]
for c,pr,v,pan,rev in INS.values():head+=[(0,-3,bytes([0xC0|c,pr])),(0,-2,bytes([0xB0|c,7,v])),(0,-2,bytes([0xB0|c,10,pan])),(0,-2,bytes([0xB0|c,91,rev]))]
# 숨 쉬는 템포는 루프를 위해 마디 합이 같게 고정
ev=sorted(head+ev,key=lambda e:(e[0],e[1]))
def vl(n):
    o=[n&127];n>>=7
    while n:o.insert(0,128|n&127);n>>=7
    return bytes(o)
tr=b'\0\xff\x51\x03'+struct.pack('>I',60000000//BPM)[1:];last=0
for t,_,m in ev:tr+=vl(t-last)+m;last=t
tr+=vl(960)+b'\xff\x2f\0'
open('w.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,TPQ)+b'MTrk'+struct.pack('>I',len(tr))+tr)
sec=L*60/BPM;print('loop',sec)
subprocess.run(['fluidsynth','-ni','-g','0.55','-r','44100','-R','1','-C','0','-o','synth.reverb.room-size=0.82','-o','synth.reverb.damp=0.35','-o','synth.reverb.width=0.9','-o','synth.reverb.level=0.75','-F','w.wav','/usr/share/sounds/sf3/default-GM.sf3','w.mid'],check=True,stdout=subprocess.DEVNULL)
subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f'{sec-.3}','-t',f'{sec+.6}','-i','w.wav','-af','highpass=f=35,equalizer=f=3200:t=q:w=1:g=-1.5,equalizer=f=9000:t=h:w=4000:g=1.5,acompressor=threshold=-20dB:ratio=2:attack=30:release=300,volume=GAINdB'.replace('GAIN','12.5')+',alimiter=limit=.8:level=0','-ar','44100','-ac','2','-f','f32le','o.raw'],check=True)
# 끝부분을 첫부분과 똑같이 맞춰서(0.1초 섞기) 어디서 이어도 톡 소리가 안 나게 한다. 게임은 0.15초부터 정확히 64마디를 돌린다.
import numpy as np
a=np.fromfile('o.raw',dtype=np.float32).reshape(-1,2).copy();n=round(sec*44100);f=4410;w=np.linspace(0,1,f)[:,None]
a[n:n+f]=a[n:n+f]*(1-w)+a[:f]*w;a[n+f:]=a[f:len(a)-n]
a.astype(np.float32).tofile('o.raw')
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','o.raw','-b:a','128k','out.mp3'],check=True)
