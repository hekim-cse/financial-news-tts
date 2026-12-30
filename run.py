from pathlib import Path
import torch,numpy as np,random,soundfile as sf,json,time,os,hashlib,shutil
from qwen_tts import Qwen3TTSModel
def seed(n):
 random.seed(n);np.random.seed(n);torch.manual_seed(n)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
for line in Path('inputs.sha256').read_text().splitlines():
 h,f=line.split();assert sha(Path(f))==h
path=next(Path(os.environ['HF_HOME']).glob('hub/*1.7B-Base/snapshots/fd4b254389122332181a7c3db7f27e918eec64e3'))
m=Qwen3TTSModel.from_pretrained(str(path),device_map='mps',dtype=torch.bfloat16,attn_implementation='eager')
seed(42)
prompt=m.create_voice_clone_prompt(ref_audio='reference.wav',ref_text='안녕하십니까. 오늘 금융 시장의 주요 소식을 전해 드립니다.',x_vector_only_mode=False)
cases=[s.split('\t') for s in Path('cases.tsv').read_text().splitlines()]
for mode in ('A','B'):
 if mode=='B':
  while not Path('freeze.json').exists():time.sleep(5)
  norm=json.loads(Path('freeze.json').read_text())
 for i,group,t,targets in cases:
  txt=t if mode=='A' else norm[i]['normalized']
  for n in [42,123,2026]:
   f=Path(f'wav/{i}_{n}_{mode}.wav')
   if f.exists():continue
   start=time.monotonic()
   if mode=='B' and txt==t:
    shutil.copyfile(Path(f'wav/{i}_{n}_A.wav'),f);src='unchanged'
   else:
    seed(n)
    w,s=m.generate_voice_clone(text=txt,language='Korean',voice_clone_prompt=prompt,non_streaming_mode=True,max_new_tokens=420,temperature=0.9,subtalker_temperature=0.9)
    sf.write('temp.wav',w[0],s,subtype='PCM_16');os.replace('temp.wav',f);src='generated'
   print(f.name,sf.info(f).duration,round(time.monotonic()-start,1),sha(f),src,flush=True)
