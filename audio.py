import json,os,sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
M=sys.argv[1]; ep=sys.argv[2]; SR=24000
k=Kokoro(M+'/kokoro-v1.0.onnx',M+'/voices-v1.0.bin')
V={'n':('af_heart',1.12),'q':('af_heart',1.0),'e':('am_michael',1.02),'m':('am_onyx',0.95),'p':('bm_george',1.2),'x':('am_puck',1.1),'s':('am_santa',1.2)}
E=json.load(open(ep+'.json')); L=E['lines']; t=0.05; tl=[]; parts=[]
for n,(w,text,sc,gap,*fx) in enumerate(L):
    seg=[]; take=f'takes/{ep}/{n}'
    if os.path.exists(take+'.wav'):   # a recorded take replaces the built-in voice
        a,sr=sf.read(take+'.wav'); assert sr==SR
        if os.path.exists(take+'.json'):
            i,j=[int(s*SR) for s in json.load(open(take+'.json'))]; x=np.arange(j-i)/SR
            a[i:j]=np.sin(2*np.pi*1000*x)*np.minimum(1,np.minimum(x,x[::-1])*200)*.13
        on=np.where(abs(a)>0.012)[0]; seg=[a[max(0,on[0]-500):on[-1]+1500]]; text_parts=[]
    else: text_parts=text.split('#')
    for i,piece in enumerate(text_parts):   # '#' in a script line is a censor bleep
        if i: x=np.arange(int(.36*SR))/SR; seg.append(np.sin(2*np.pi*1000*x)*np.minimum(1,np.minimum(x,.36-x)*200)*.13)
        if not any(c.isalnum() for c in piece): continue
        b,_=k.create(piece.strip(),voice=V[w][0],speed=V[w][1],lang='en-gb' if V[w][0][0]=='b' else 'en-us')
        on=np.where(abs(b)>0.012)[0]; seg.append(b[max(0,on[0]-500):on[-1]+1500])
    a=np.concatenate(seg)
    a=a/np.sqrt((a**2).mean())*0.11
    if w=='e':   # soft echo so the email voice sounds distant
        b=np.zeros(len(a)+5000); b[:len(a)]+=a; b[2400:2400+len(a)]+=a*.22; b[4800:4800+len(a)]+=a*.09; mix=b
    else: mix=a
    parts.append((t,mix)); d=len(a)/SR; env=[float(np.sqrt((a[i:i+800]**2).mean())) for i in range(0,len(a),800)]; pk=max(env); env=[round(min(1,v/pk*1.15),2) for v in env]
    tl.append(dict(env=env,who=w,text=text,scene=sc,start=t,end=t+d,fx=fx)); t+=d+gap
T=t; N=int(T*SR); out=np.zeros(N+SR)
def put(s,x):
    i=int(s*SR); x=x[:len(out)-i]; out[i:i+len(x)]+=x
for s,x in parts: put(s,x)
tt=np.arange(N)/SR; rng=np.random.default_rng(4)
dr=sum(np.sin(2*np.pi*f*tt+p)*g for f,p,g in[(55,0,.5),(82.4,1,.3),(110.4,2,.22),(130.8,.5,.12)])
rise=.5+.5*tt/T; 
if E.get('mood')=='sad':   # slow mock-tragic piano, stops when the phone starts charging
    stop=next(l['start'] for l in tl if l['scene']=='alive')-.6
    for i,f in enumerate([220,262,330,262,175,220,262,220,196,247,294,247,165,208,247,208]*9):
        if i*.42>stop: break
        x=np.arange(int(1.5*SR))/SR; put(i*.42,(np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x))*np.exp(-x*2.6)*np.minimum(1,x*200)*.032)
elif E.get('mood')=='mad':   # bouncy cartoon chase, stops when the phone starts charging
    stop=next(l['start'] for l in tl if l['scene']=='alive')-.4
    for i in range(int(stop/.17)):
        f=[98,196,147,196,98,196,147,208][i%8]*(1 if i//16%2==0 else 1.122); x=np.arange(int(.16*SR))/SR
        put(i*.17,np.sign(np.sin(2*np.pi*f*x))*np.exp(-x*22)*.022+np.sin(2*np.pi*f*x)*np.exp(-x*14)*.05)
elif E.get('mood')=='xmas':   # Jingle Bells (public domain), stops for the stocking reveal
    stop=next(l['start'] for l in tl if l['scene']=='gift')-.2
    beat=.2; p=0
    tune=[(4,1),(4,1),(4,2),(4,1),(4,1),(4,2),(4,1),(7,1),(0,1.5),(2,.5),(4,4),(5,1),(5,1),(5,1.5),(5,.5),(5,1),(4,1),(4,1),(4,.5),(4,.5),(4,1),(2,1),(2,1),(4,1),(2,2),(7,2)]*6
    for n,b in tune:
        if p>stop: break
        f=523.25*2**(n/12); x=np.arange(int(.5*SR))/SR
        put(p,(np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*9))*np.exp(-x*7)*.03); p+=b*beat
    for i in range(int(stop/beat)):
        n=int(.05*SR); put(i*beat,rng.normal(size=n)*np.exp(-np.arange(n)/220)*(.016 if i%2 else .008))
        x=np.arange(int(.15*SR))/SR; put(i*beat,np.sin(2*np.pi*[130.8,196][i%2]*x)*np.exp(-x*16)*.04)
else: out[:N]+=dr*rise*.032*(.8+.2*np.sin(2*np.pi*.13*tt))*np.minimum(1,(T-tt)/.6)
def ding(f=880):
    x=np.arange(int(.6*SR))/SR; return (np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*1.5*x))*np.exp(-x*8)*.07
def boom():
    x=np.arange(int(1.4*SR))/SR; return np.sin(2*np.pi*(38*x+9*(1-np.exp(-x*9))))*np.exp(-x*3.2)*.26
for l in tl:
    s=l['start']
    for f in l['fx']:
        if f=='ding': put(max(0,s-.05),ding(1040 if l['who']=='m' else 740))
        if f=='boom': put(max(0,s-.03),boom())
        if f=='heart':
            for o in np.arange(0,l['end']-s,.82):
                for d2,g in((0,1),(.24,.6)): put(s+o+d2,boom()[:int(.3*SR)]*.75*g)
        if f=='steps':
            for o in(.1,.65,1.2,1.75):
                n=int(.09*SR); put(s+o,(rng.normal(size=n)*.05+np.sin(2*np.pi*85*np.arange(n)/SR)*.16)*np.exp(-np.arange(n)/380))
        if f=='door':
            n=int(.35*SR); put(l['end']-.35,(np.convolve(rng.normal(size=n),np.ones(24)/24,'same')*.7+np.sin(2*np.pi*60*np.arange(n)/SR)*.3)*np.exp(-np.arange(n)/1500))
        if f=='ring':
            for o in(0,.22,.44): put(s+o,ding(620)*.7)
        if f=='type':
            for x in np.arange(s+.3,l['end']-.1,.09):
                n=int(.02*SR); put(x+rng.uniform(-.02,.02),rng.normal(size=n)*np.exp(-np.arange(n)/90)*.035)
out=np.tanh(out[:N]*1.3)/1.3
sf.write('build/'+ep+'.wav',out,SR); json.dump({**E,'T':T,'lines':tl},open('build/'+ep+'.json','w'),indent=1); print(T)
for l in tl: print(round(l['start'],2),l['scene'],l['text'])
