# 에뮤 전쟁 릴스 음원: 자체 합성(외부 음원 없음). 코믹 군대 행진곡 + 효과음
import numpy as np, wave, json, sys
SR=48000
D=[4.5,5.5,5,5,6,5.5,4.5,5.5,5.5,5.5,5.5,5]
T0=np.concatenate([[0],np.cumsum(D)])[:-1]; TOTAL=float(sum(D))
n=int(SR*TOTAL); out=np.zeros(n); bgm=np.zeros(n)
rng=np.random.default_rng(3)
def mt(m): return 440*2**((m-69)/12)
def add(buf,at,sig,g=1.0):
    s=int(at*SR)
    if s>=n: return
    e=min(n,s+len(sig)); buf[s:e]+=g*sig[:e-s]
def env(L,a=0.005,r=0.1):
    t=np.arange(L)/SR; return np.minimum(1,t/a)*np.exp(-t/r)
def tone(f,dur,kind='saw',a=0.005,r=0.2,vib=0):
    L=int(dur*SR); t=np.arange(L)/SR; ph=2*np.pi*f*t+ (vib*np.sin(2*np.pi*5.5*t) if vib else 0)
    if kind=='sine': x=np.sin(ph)
    elif kind=='tuba': x=np.sin(ph)+0.5*np.sin(2*ph)+0.25*np.sin(3*ph)
    elif kind=='pic': x=np.sin(ph)+0.15*np.sin(2*ph)
    else: x=sum(np.sin(k*ph)/k for k in range(1,8))
    return x*env(L,a,r)
def noise(dur,lo=200,hi=8000):
    L=int(dur*SR); x=rng.standard_normal(L); X=np.fft.rfft(x); f=np.fft.rfftfreq(L,1/SR); X[(f<lo)|(f>hi)]=0; x=np.fft.irfft(X,L); return x/np.abs(x).max()
def snare(g=0.25): return g*noise(0.18,1500,9000)*env(int(0.18*SR),0.001,0.05)+g*0.6*np.pad(tone(190,0.12,'sine',0.001,0.04),(0,int(0.18*SR)-int(0.12*SR)))
def kick(g=0.5):
    L=int(0.25*SR); t=np.arange(L)/SR; return g*np.sin(2*np.pi*(50+90*np.exp(-t*35))*t)*np.exp(-t*14)
# ---------- BGM: F장조 행진곡 120BPM ----------
BPM=120; b=60/BPM
F,C,Bb=[53,60],[48,55],[46,53]
prog=[F,F,C,C,Bb,Bb,C,F]
mel=[77,77,79,81, 79,77,76,74, 72,74,76,77, 79,79,79,0, 81,81,82,84, 82,81,79,77, 76,77,79,76, 77,0,77,0]
def march(a,bz,vol=1.0,mel_on=True):
    t=a; i=0
    while t<bz-1e-6:
        bar=int(i//4); ch=prog[bar%8]; beat=i%4
        if beat in (0,2): add(bgm,t,tone(mt(ch[0 if beat==0 else 1]-12),0.4,'tuba',0.01,0.18),0.16*vol)
        else: add(bgm,t,tone(mt(ch[0]+12),0.18,'saw',0.005,0.06),0.035*vol); add(bgm,t,snare(),0.6*vol)
        if beat==0: add(bgm,t,kick(),0.7*vol)
        if mel_on:
            m=mel[i%len(mel)]
            if m: add(bgm,t,tone(mt(m),b*0.9,'pic',0.01,0.25,vib=0.3),0.07*vol)
        t+=b; i+=1
def drone(a,bz,f=mt(41),g=0.05):
    L=int((bz-a)*SR); t=np.arange(L)/SR; x=np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*f*1.5*t)
    e=np.minimum(1,t/0.5)*np.minimum(1,(L/SR-t)/0.3); add(bgm,a,g*x*e)
# 구간(v1.6): 1~5 행진 → 5장면 에뮤가 흩어지는 순간 뚝 끊김, 6 웅장한 긴장(점점 커짐) → 7장면 CLUNK에서 완전 정지(정적+귀뚜라미),
# 8 행진, 9 행진+팡파르, 10 슬픈 트롬본(잔잔), 11~12 행진
CUT5=T0[4]+3.0; CUT7=T0[6]+1.7
march(0.0,CUT5)
bgm[int(CUT5*SR):int(T0[5]*SR)]=0  # 뚝 끊기
def swell(a,bz,g=0.05):
    L=int((bz-a)*SR); t=np.arange(L)/SR; x=np.zeros(L)
    for m in (41,48,53,57,60): f=mt(m); x+=sum(np.sin(2*np.pi*k*f*t+0.3*np.sin(2*np.pi*5*t))/k for k in range(1,5))
    e=np.minimum(1,t/0.4)*(0.35+0.65*(t/(L/SR))**1.5)*np.minimum(1,(L/SR-t)/0.02); add(bgm,a,g*x*e/5)
swell(T0[5],CUT7,g=0.11)
for k in np.arange(T0[5]+0.5,CUT7,0.8): add(bgm,k,kick(0.35+0.25*(k-T0[5])/(CUT7-T0[5])))
for k in np.arange(T0[6]-0.4,CUT7-0.05,0.2): add(bgm,k,snare(0.18))
bgm[int(CUT7*SR):int(T0[7]*SR)]=0  # CLUNK에서 완전 정지
march(T0[7],T0[9],vol=0.9)
drone(T0[9],T0[10],f=mt(53),g=0.035); drone(T0[9],T0[10],f=mt(57),g=0.025)
march(T0[10],TOTAL-0.6,vol=0.9)
# ---------- 효과음 ----------
def rattat(at,dur,g=0.35):
    for k in np.arange(0,dur,0.075): add(out,at+k,noise(0.06,300,6000)*env(int(0.06*SR),0.001,0.02),g); add(out,at+k,kick(0.25))
def clunk(at): add(out,at,tone(110,0.35,'saw',0.001,0.08),0.4); add(out,at+0.05,tone(73,0.3,'saw',0.001,0.1),0.35); add(out,at,noise(0.12,200,2000)*env(int(.12*SR),0.001,0.03),0.4)
def crash(at):
    L=int(0.9*SR); add(out,at,noise(0.9,400,10000)*env(L,0.001,0.25),0.45); add(out,at,kick(0.8))
    for k in range(6): add(out,at+0.04*k+rng.random()*0.05,tone(300+rng.random()*900,0.12,'saw',0.001,0.03),0.12)
def boing(at,g=0.3):
    L=int(0.5*SR); t=np.arange(L)/SR; f=180+120*np.exp(-t*4)*np.sin(2*np.pi*12*t); add(out,at,g*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4))
def pop(at):
    L=int(0.09*SR); t=np.arange(L)/SR; add(out,at,0.3*np.sin(2*np.pi*(900-5000*t)*t)*np.exp(-t*50))
def whoosh(at,g=0.1): L=int(0.4*SR); add(out,at-0.2,g*noise(0.4,500,4000)*np.sin(np.pi*np.linspace(0,1,L))**2)
def patter(a,dur,rate=11,g=0.12):
    for k in np.arange(0,dur,1/rate): add(out,a+k+rng.random()*0.02,noise(0.05,80,900)*env(int(0.05*SR),0.002,0.015),g*(0.6+0.4*rng.random()))
def stamp(at): add(out,at,kick(0.7)); add(out,at,noise(0.1,800,5000)*env(int(.1*SR),0.001,0.03),0.2)
def sadtrombone(at):
    for i,(m,d) in enumerate([(58,0.45),(57,0.45),(56,0.45),(55,1.2)]):
        add(out,at+i*0.45,tone(mt(m-12),d,'saw',0.03,0.5 if i==3 else 0.3,vib=1.5 if i==3 else 0),0.11)
def fanfare(at):
    for i,(m,d) in enumerate([(65,0.15),(65,0.15),(65,0.15),(69,0.6),(72,1.0)]):
        add(out,at+[0,0.16,0.32,0.5,1.1][i],tone(mt(m),d,'saw',0.01,0.4),0.1); add(out,at+[0,0.16,0.32,0.5,1.1][i],tone(mt(m-12),d,'tuba',0.01,0.4),0.08)
def scratch(at,g=0.25):
    L=int(0.28*SR); t=np.arange(L)/SR; f=900*np.exp(-t*9)+120; add(out,at,g*np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.exp(-t*7)*0.6); add(out,at,noise(0.28,600,5000)*np.exp(-t*10),g*0.5)
def cricket(a,dur,g=0.05):
    for k in np.arange(0,dur,0.45):
        for j in range(3): add(out,a+k+j*0.05,tone(4300,0.035,'sine',0.002,0.01),g)
def bell(at,g=0.18):
    for m,gg in ((84,1),(91,0.5),(96,0.3)): add(out,at,tone(mt(m),1.2,'sine',0.002,0.5),g*gg)
def engine(a,dur):
    for k in np.arange(0,dur,0.09): add(out,a+k,tone(70,0.07,'saw',0.002,0.02),0.08)
# 장면별
for s in T0[1:]: whoosh(s,0.07)
patter(0.0,4.3); rattat(1.35,0.25,0.25); crash(1.6); boing(1.9,0.2); boing(T0[0]+2.8,0.18)
patter(T0[1]+1.6,3.6); crash(T0[1]+3.9)
pop(T0[2]+2.3); boing(T0[2]+2.9,0.22)
for k in (0.3,1.1,1.8): stamp(T0[3]+k)
fanfare(T0[3]+1.85)
rattat(T0[4]+2.6,0.4); scratch(CUT5); boing(T0[4]+3.4,0.2); whoosh(T0[4]+3.9,0.12); patter(T0[4]+3.0,2.8,rate=14); pop(T0[4]+4.4)
patter(T0[5],5.4,rate=6,g=0.06)
pop(T0[6]); rattat(T0[6]+0.6,1.0); clunk(CUT7); patter(T0[6],1.7,rate=6,g=0.06); cricket(CUT7+0.5,2.2)
engine(T0[7],5.5); boing(T0[7]+2.8); boing(T0[7]+4.0,0.25); patter(T0[7]+1.8,3.7,rate=12,g=0.08)
fanfare(T0[8]+3.6)
sadtrombone(T0[9]+0.4)
boing(T0[11]+0.75,0.15); stamp(T0[11]+0.9); bell(T0[11]+1.5)
for k in (3.6,3.75,3.9): pop(T0[10]+k)
# 믹스
mix=0.85*bgm+out
fade=np.ones(n); fl=int(0.8*SR); fade[-fl:]=np.linspace(1,0,fl); mix*=fade
mix=np.tanh(mix*1.6)/np.tanh(1.6); mix/=np.abs(mix).max()*1.08
st=np.stack([mix,mix],1)
w=wave.open('audio.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
print('ok',TOTAL)
