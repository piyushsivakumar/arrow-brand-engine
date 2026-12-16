import sys, soundfile as sf
from kokoro_onnx import Kokoro
k=Kokoro('/home/user/engine/models/kokoro.onnx','/home/user/engine/models/voices.bin')
def say(text,out,voice='af_heart',speed=1.08):
    s,sr=k.create(text,voice=voice,speed=speed,lang='en-us'); sf.write(out,s,sr); return len(s)/sr
if __name__=='__main__':
    print(say(sys.argv[1],sys.argv[2],*(sys.argv[3:4] or [])))
