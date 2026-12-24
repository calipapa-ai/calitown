# 쓰는 법: 빈 폴더에서 실행(fluidsynth, ffmpeg, numpy, musescore-general-soundfont 필요) -> out.mp3 를 winter-bgm.mp3 로 복사하고,
# 찍힌 loop 초를 index.html 의 loopEnd 에 넣고 ?v= 올리기
# 크리스마스 캐럴 메들리: 징글벨(J. Pierpont, 1857), Deck the Halls(웨일스 민요), We Wish You a Merry Christmas(영국 민요). 모두 저작권이 끝난 곡이고 편곡은 직접 했다.
import random,struct,re,subprocess
random.seed(54)
TPQ=480;SEC=2*TPQ  # 1초 = 960틱(BPM 120)
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def p(n):
    m=re.match(r'([A-G])([#b]?)(\d)',n);return 12*(int(m[3])+1)+N[m[1]]+{'#':1,'b':-1,'':0}[m[2]]
# 이름: (채널, 악기, 크기, 좌우, 울림)
INS=dict(cel=(0,8,104,72,70),harp=(1,46,92,40,66),flute=(2,73,92,56,62),clar=(3,71,84,72,58),strs=(4,48,88,52,66),slow=(5,49,74,76,72),
 pizz=(6,45,92,60,54),horn=(7,60,80,34,72),tpt=(8,56,66,84,70),drum=(9,0,56,64,56),glock=(10,9,60,84,76),cello=(11,42,98,90,54),bass=(12,43,108,96,46),bsn=(13,70,78,44,54),timp=(14,47,72,54,66),picc=(15,72,58,64,66))
ev=[]
def note(i,t,d,n,v):
    c=INS[i][0];n=p(n) if isinstance(n,str) else n
    v=max(12,min(118,int(v+random.gauss(0,4))));j=random.gauss(0,.005)
    a=max(0,int((t+j)*SEC));ev.append((a,1,bytes([0x90|c,n,v])));ev.append((max(a+20,int((t+j+d)*SEC)),0,bytes([0x80|c,n,0])))
def line(i,t,q,s,v,leg=.9,oct=0,beats=4):
    b=0
    for w in s.replace('|',' ').split():
        n,_,d=w.partition(':');d=float(d or 1)
        if n!='r':note(i,t+b*q,d*q*leg,p(n)+12*oct,v+(6 if b%beats<.01 else 0))
        b+=d
    return b
C={'G':('G2','G3 B3 D4'),'C':('C3','G3 C4 E4'),'D':('D3','F#3 A3 D4'),'D7':('D3','F#3 C4 D4'),'Am':('A2','A3 C4 E4'),'A7':('A2','G3 C#4 E4'),'Em':('E3','G3 B3 E4'),'B7':('B2','A3 B3 D#4'),
 'G7':('G2','G3 B3 F4'),'F':('F2','A3 C4 F4')}
def fifth(c): return p(C[c][0])+(-5 if p(C[c][0])>47 else 7)
def bells(t,q,n,v,trip=False):
    for k in range(n):
        note('drum',t+k*q,.2,83,v+(12 if k%(3 if trip else 2)==0 else 0));note('drum',t+(k+.5)*q,.2,83,v-16)
# 네 박자 반주. chords 는 반 마디마다 하나씩
def band4(t,q,chords,full):
    for h,c in enumerate(chords):
        a=t+h*2*q;ns=[p(x) for x in C[c][1].split()];b=p(C[c][0]) if h%2==0 or chords[h-1]!=c else fifth(c)
        note('bass',a,q*.7,max(28,b-12),78 if full else 64);note('cello',a,q*.7,b,74 if full else 60)
        for n in ns:note('pizz',a+q,q*.45,n,62)
        note('harp',a+q,q,ns[-1]+12,44)
        if full:
            note('bsn',a,q*.6,b,64)
            for n in ns:note('horn',a+q,q*.45,n,50)
            for n in ns:note('strs',a,q*1.95,n+12,50)
            if h%8==0:note('timp',a,1,b if b<50 else b-12,62)
        else:
            for n in ns[:2]:note('slow',a,q*2,n+12,38)
def band3(t,q,bars,full):
    for k,cs in enumerate(bars):
        for h,c in enumerate(cs.split()):
            a=t+k*3*q;ns=[p(x) for x in C[c][1].split()];b=p(C[c][0]);two=' ' in cs
            if h==0:note('bass',a,q*.8,max(28,b-12),76 if full else 64);note('cello',a,q*.8,b,72 if full else 60)
            for r in ([1] if two and h==0 else [2] if two else [1,2]):
                for n in ns:note('pizz',a+r*q,q*.4,n,62)
                if full:
                    for n in ns:note('horn',a+r*q,q*.4,n,46)
            for n in ns[:3]:note('strs' if full else 'slow',a+(2*q if h else 0),q*(1 if h else 2 if two else 3),n+12,46 if full else 38)
VERSE1='D4 B4 A4 G4 | D4:3 D4:.5 D4:.5 | D4 B4 A4 G4 | E4:4 | E4 C5 B4 A4 | F#4:4 | D5 D5 C5 A4 | B4:4 |'
VERSE2='D4 B4 A4 G4 | D4:4 | D4 B4 A4 G4 | E4:3 E4 | E4 C5 B4 A4 | D5 D5 D5 D5 | E5 D5 C5 A4 | G4:2 D5:2 |'
CHOR='B4 B4 B4:2 | B4 B4 B4:2 | B4 D5 G4:1.5 A4:.5 | B4:4 | C5 C5 C5:1.5 C5:.5 | C5 B4 B4 B4:.5 B4:.5 | B4 A4 A4 B4 | A4:2 D5:2 | B4 B4 B4:2 | B4 B4 B4:2 | B4 D5 G4:1.5 A4:.5 | B4:4 | C5 C5 C5:1.5 C5:.5 | C5 B4 B4 B4:.5 B4:.5 | D5 D5 C5 A4 | G4:4 |'
cV='G G G G G G C C Am Am D D D7 D7 G G G G G G G G C C Am Am D D D7 D7 G G'.split()
cH='G G G G G G G G C C G G A7 A7 D D7 G G G G G G G G C C G G D7 D7 G G'.split()
# 합창 가락 아래 화음(3도쯤 아래)
CHOR2='G4 G4 G4:2 | G4 G4 G4:2 | G4 B4 D4:1.5 F#4:.5 | G4:4 | E4 E4 E4:1.5 E4:.5 | E4 G4 G4 G4:.5 G4:.5 | G4 G4 G4 G4 | F#4:2 F#4:2 | G4 G4 G4:2 | G4 G4 G4:2 | G4 B4 D4:1.5 F#4:.5 | G4:4 | E4 E4 E4:1.5 E4:.5 | E4 G4 G4 G4:.5 G4:.5 | F#4 F#4 F#4 F#4 | D4:4 |'
DECKA='G5:1.5 F5:.5 E5 D5 | C5 D5 E5 C5 | D5:.5 E5:.5 F5:.5 D5:.5 E5:1.5 D5:.5 | C5 B4 C5:2 |'
DECKB='D5:1.5 E5:.5 F5 D5 | E5:1.5 F5:.5 G5 D5 | E5:.5 F#5:.5 G5 A5:.5 B5:.5 C6 | B5 A5 G5:2 | G5:1.5 F5:.5 E5 D5 | C5 D5 E5 C5 | A5:.5 A5:.5 A5:.5 A5:.5 G5:1.5 F5:.5 | E5 D5 C5:2 |'
cDA='C C C C G7 C G7 C'.split();cDB='G7 G7 C G C G G G C C C C F C G7 C'.split()
WISH='G5 G5:.5 A5:.5 G5:.5 F#5:.5 | E5 E5 E5 | A5 A5:.5 B5:.5 A5:.5 G5:.5 | F#5 D5 D5 | B5 B5:.5 C6:.5 B5:.5 A5:.5 | G5 E5 D5:.5 D5:.5 | E5 A5 F#5 | G5:2 D5 |'
GOOD='G5 G5 G5 | F#5:2 F#5 | G5 F#5 E5 | D5:2 A5 | B5 A5 G5 | D6 D5 D5:.5 D5:.5 | E5 A5 F#5 | G5:2 D5 |'
cW=['G','C','A7','D','B7','Em','Am D7','G'];cG=['G','D','A7','D','G','D','Am D7','G']
t=0
# 들어가기: 썰매 방울과 첼레스타
q=.31;bells(t,q,16,56)
for k,c in enumerate(['G','Em','C','D7']):
    ns=[p(x)+24 for x in C[c][1].split()]
    for j,x in enumerate([0,1,2,1,0,1,2,1]):note('cel',t+(k*4+j*.5)*q,q*1.2,ns[x],62)
    note('harp',t+k*4*q,q*4,p(C[c][0])+12,56)
    for n in ns:note('slow',t+k*4*q,q*4,n-12,34)
t+=16*q
# 징글벨
bells(t,q,128,58)
band4(t,q,cV[:16],False);line('cel',t,q,VERSE1,84,1.1,1);line('clar',t,q,VERSE1,70,.85)
band4(t+32*q,q,cV[16:],False);line('flute',t+32*q,q,VERSE2,84,.88,1);line('clar',t+32*q,q,VERSE2,62,.85);line('glock',t+32*q,q,VERSE2,40,1,1)
u=t+64*q;band4(u,q,cH,True);line('strs',u,q,CHOR,94,.86,1);line('flute',u,q,CHOR,78,.85,1);line('glock',u,q,CHOR,52,1,1);line('tpt',u,q,CHOR2,56,.8)
t+=128*q
# Deck the Halls
q=.35;bells(t,q,64,46)
band4(t,q,cDA+cDA+cDB,False);line('cel',t,q,DECKA,82,1.05);line('pizz',t,q,DECKA,70,.5)
line('flute',t+16*q,q,DECKA,86,.86);line('clar',t+16*q,q,DECKA,68,.85,-1);line('glock',t+16*q,q,DECKA,38,1)
line('strs',t+32*q,q,DECKB,90,.88);line('flute',t+32*q,q,DECKB,74,.86);line('cel',t+32*q,q,DECKB,62,1.05);line('horn',t+32*q,q,DECKB,52,.85,-1)
t+=64*q
# We Wish You a Merry Christmas
q=.36;bells(t,q,72,50,True)
note('flute',t-q,q*.8,'D5',74)
band3(t,q,cW,False);line('flute',t,q,WISH,86,.86,0,3);line('cel',t,q,WISH,66,1.05,0,3)
band3(t+24*q,q,cG,False);line('clar',t+24*q,q,GOOD,80,.92,0,3);line('slow',t+24*q,q,GOOD,60,1,0,3);line('glock',t+24*q,q,GOOD,36,1,0,3)
band3(t+48*q,q,cW,True);line('strs',t+48*q,q,WISH[:-9]+'G5:3 |',94,.88,0,3);line('picc',t+48*q,q,WISH[:-9]+'G5:3 |',62,.85,1,3);line('glock',t+48*q,q,WISH[:-9]+'G5:3 |',50,1,0,3);line('tpt',t+48*q,q,WISH[:-9]+'G5:3 |',58,.8,0,3)
t+=72*q
# 마지막 징글벨, 그리고 처음으로 돌아가는 두 마디
q=.31;bells(t,q,72,62);band4(t,q,cH,True)
line('strs',t,q,CHOR,96,.86,1);line('picc',t,q,CHOR,60,.85,1);line('cel',t,q,CHOR,70,1.1,1);line('glock',t,q,CHOR,54,1,1);line('tpt',t,q,CHOR,62,.8);line('horn',t,q,CHOR2,58,.85)
t+=64*q
for k,n in enumerate('D5 F#5 A5 C6 D6 F#6 A6 C7 D7 C7 A6 F#6 D6 C6 A5 F#5'.split()):note('cel',t+k*.5*q,q,n,60-k//3)
band4(t,q,['D7','D7','D7','D7'],False);t+=8*q
L=t;base=list(ev);n0=round(L*SEC);ev=[(a+r*n0,o,m) for r in range(3) for a,o,m in base]
head=[]
for c,pr,v,pan,rev in INS.values():head+=[(0,-3,bytes([0xC0|c,pr])),(0,-2,bytes([0xB0|c,7,v])),(0,-2,bytes([0xB0|c,10,pan])),(0,-2,bytes([0xB0|c,91,rev]))]
ev=sorted(head+ev,key=lambda e:(e[0],e[1]))
def vl(n):
    o=[n&127];n>>=7
    while n:o.insert(0,128|n&127);n>>=7
    return bytes(o)
tr=b'\0\xff\x51\x03'+struct.pack('>I',500000)[1:];last=0
for a,_,m in ev:tr+=vl(a-last)+m;last=a
tr+=vl(960)+b'\xff\x2f\0'
open('w.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,TPQ)+b'MTrk'+struct.pack('>I',len(tr))+tr)
sec=n0/SEC;print('loop',round(sec,4))
subprocess.run(['fluidsynth','-ni','-g','0.55','-r','44100','-R','1','-C','0','-o','synth.reverb.room-size=0.7','-o','synth.reverb.damp=0.3','-o','synth.reverb.width=0.9','-o','synth.reverb.level=0.6','-F','w.wav','/usr/share/sounds/sf3/default-GM.sf3','w.mid'],check=True,stdout=subprocess.DEVNULL)
subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f'{sec-.3}','-t',f'{sec+.6}','-i','w.wav','-af','highpass=f=35,equalizer=f=3200:t=q:w=1:g=-1.5,acompressor=threshold=-20dB:ratio=2:attack=30:release=300,volume=GAINdB'.replace('GAIN','9')+',alimiter=limit=.8:level=0','-ar','44100','-ac','2','-f','f32le','o.raw'],check=True)
# 끝부분을 첫부분과 똑같이 맞춰서(0.1초 섞기) 어디서 이어도 톡 소리가 안 나게 한다. 게임은 0.15초부터 loop 초만큼 돌린다.
import numpy as np
a=np.fromfile('o.raw',dtype=np.float32).reshape(-1,2).copy();n=round(sec*44100);f=4410;w=np.linspace(0,1,f)[:,None]
a[n:n+f]=a[n:n+f]*(1-w)+a[:f]*w;a[n+f:]=a[f:len(a)-n]
a.astype(np.float32).tofile('o.raw')
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','44100','-ac','2','-i','o.raw','-b:a','112k','out.mp3'],check=True)
