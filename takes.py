"""Record expressive takes: takes.py epNN.json takes/epNN 0 (and again with 1, in parallel: even and odd lines). Needs a python 3.11 venv with chatterbox-tts and faster-whisper, plus ref_*.wav from ref.py. Keeps the liveliest take whose words come out right."""
import sys,json,os,re,difflib,random
import numpy as np,torch,librosa,soundfile as sf
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
ep,out=sys.argv[1:3]; os.makedirs(out,exist_ok=True); torch.set_num_threads(2)
m=ChatterboxTTS.from_pretrained('cpu'); W=WhisperModel('base.en',device='cpu',compute_type='int8')
REF={'s':('ref_santa.wav',.85,.3),'x':(None,.75,.4),'p':('ref_phone.wav',.9,.3)}
n=lambda s:re.sub(r'[^a-z ]','',s.lower().replace('-',' ')).split()
sr=m.sr
for i,L in enumerate(json.load(open(ep))['lines']):
    if i%2!=int(sys.argv[3]) or os.path.exists(f'{out}/{i}.wav'): continue
    ref,ex,c=REF[L[0]]; txt=L[1].replace('#','freaking'); best=None
    for s in range(3):
        torch.manual_seed(100*i+s); w=m.generate(txt,audio_prompt_path=ref,exaggeration=ex,cfg_weight=c)[0].numpy()
        seg=list(W.transcribe(librosa.resample(w,orig_sr=sr,target_sr=16000),word_timestamps=True)[0])
        words=[x for g in seg for x in g.words]; ok=difflib.SequenceMatcher(None,n(txt),n(' '.join(x.word for x in words))).ratio()
        f=librosa.yin(w,fmin=60,fmax=500,sr=sr); r=librosa.feature.rms(y=w)[0]; k=min(len(f),len(r)); f=f[:k][r[:k]>.03]
        live=float(np.std(12*np.log2(f/np.median(f)))) if len(f)>5 else 0
        score=(ok>=.85)*10+ok*5+min(live,6)*.5
        if best is None or score>best[0]: best=(score,ok,live,w,words)
    _,ok,live,w,words=best
    if '#' in L[1]:   # swap the stand-in word for a silence the bleep will cover
        b=[x for x in words if 'freak' in x.word.lower() or 'frick' in x.word.lower()]
        if not b: print(i,'NO BLEEP WORD',[x.word for x in words]); 
        else: json.dump([b[0].start,b[0].end],open(f'{out}/{i}.json','w'))
    sf.write(f'{out}/{i}.wav',w,sr); print(i,L[0],f'words {ok:.2f} live {live:.1f} {len(w)/sr:.1f}s |',''.join(x.word for x in words),flush=True)
