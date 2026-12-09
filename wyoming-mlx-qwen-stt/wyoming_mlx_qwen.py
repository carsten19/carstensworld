"""Wyoming speech-to-text server: Qwen3-ASR via MLX on Apple Silicon.

Start: python wyoming_mlx_qwen.py --uri tcp://0.0.0.0:10300
Then add the "Wyoming Protocol" integration in Home Assistant (host = Mac IP, port 10300).
"""
import argparse,asyncio,io,logging,os,tempfile,time,wave,functools
from wyoming.asr import Transcribe,Transcript
from wyoming.audio import AudioChunk,AudioStart,AudioStop,AudioChunkConverter
from wyoming.event import Event
from wyoming.info import AsrModel,AsrProgram,Attribution,Describe,Info
from wyoming.server import AsyncEventHandler,AsyncServer
import numpy as np
from mlx_audio.stt import load
_LOG=logging.getLogger("wyomlx")
LANG={"de":"German","en":"English","fr":"French","es":"Spanish","it":"Italian","nl":"Dutch"}
class Handler(AsyncEventHandler):
    def __init__(s,info,model,lock,args,*a,**k):
        super().__init__(*a,**k); s.info,s.model,s.lock,s.args=info,model,lock,args
        s.conv=AudioChunkConverter(rate=16000,width=2,channels=1); s.buf=bytearray(); s.lang=args.language
    async def handle_event(s,ev:Event)->bool:
        if Describe.is_type(ev.type): await s.write_event(s.info.event()); return True
        if Transcribe.is_type(ev.type):
            t=Transcribe.from_event(ev); s.lang=(t.language or s.args.language).split("-")[0]; return True
        if AudioStart.is_type(ev.type): s.buf=bytearray(); return True
        if AudioChunk.is_type(ev.type): s.buf+=s.conv.convert(AudioChunk.from_event(ev)).audio; return True
        if AudioStop.is_type(ev.type):
            b=io.BytesIO(); w=wave.open(b,"wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(bytes(s.buf)); w.close()
            f=tempfile.NamedTemporaryFile(suffix=".wav",delete=False); f.write(b.getvalue()); f.close()
            async with s.lock:
                t0=time.time()
                kw={"language":LANG.get(s.lang,s.lang),"max_tokens":128}
                if s.args.hotwords: kw["hotwords"]=[w.strip() for w in s.args.hotwords.split(",") if w.strip()]
                try: r=await asyncio.to_thread(s.model.generate,f.name,**kw)
                finally: os.unlink(f.name)
            text=r.text.strip(); _LOG.info("%.2fs %s",time.time()-t0,text)
            await s.write_event(Transcript(text=text).event()); return False
        return True
async def main():
    p=argparse.ArgumentParser(); p.add_argument("--model",default="mlx-community/Qwen3-ASR-1.7B-8bit")
    p.add_argument("--uri",default="tcp://0.0.0.0:10300"); p.add_argument("--language",default="de")
    p.add_argument("--hotwords",default="",help="optional, comma-separated names to bias recognition, e.g. \"Esszimmer,Teelicht,Sofa-Steckdose\""); a=p.parse_args()
    logging.basicConfig(level=logging.INFO)
    model=load(a.model); model.generate  # laden
    info=Info(asr=[AsrProgram(name="mlx-qwen3-asr",description="Qwen3-ASR (MLX)",attribution=Attribution(name="Qwen / mlx-audio",url="https://github.com/Blaizzy/mlx-audio"),installed=True,version="0.1",
        models=[AsrModel(name=a.model,description=a.model,attribution=Attribution(name="Qwen",url="https://huggingface.co/Qwen"),installed=True,version=None,languages=list(LANG))])])
    lock=asyncio.Lock(); _LOG.info("ready on %s",a.uri)
    await AsyncServer.from_uri(a.uri).run(functools.partial(Handler,info,model,lock,a))
if __name__=="__main__": asyncio.run(main())
