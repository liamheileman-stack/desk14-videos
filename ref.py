import soundfile as sf
from kokoro_onnx import Kokoro
import glob
m='model/'
k=Kokoro(glob.glob(m+'*.onnx')[0],glob.glob(m+'*.bin')[0])
T="What is going on in here?! I turn my back for one minute, and the whole kitchen is on fire! Who put the turkey in the dryer? Somebody start talking, right now!"
for n,v,s in[('santa','am_santa',1.1),('max','am_puck',1.1)]:
    a,sr=k.create(T,voice=v,speed=s,lang='en-us'); sf.write(f'ref_{n}.wav',a,sr); print(n,len(a)/sr)
