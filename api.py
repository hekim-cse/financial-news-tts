"""Korean financial speech, bounded vocabulary. Fail closed on unsupported notations."""
import re,datetime
from fastapi import FastAPI
from pydantic import BaseModel,Field
app=FastAPI(title="금융 뉴스 발음 변환 및 원문 대조",version="1.0")
D="영일이삼사오육칠팔구"
S={'':'','+':'플러스','-':'마이너스','±':'플러스마이너스','−':'마이너스'}
U={'%p':'퍼센트포인트','%P':'퍼센트포인트','%':'퍼센트','bp':'비피','BP':'비피','원':'원','달러':'달러','포인트':'포인트','년물':'년물','조원':'조 원','억원':'억 원','조':'조','만 주':'만 주','주':'주','엔':'엔','분기':'분기','년':'년','월':'월','일':'일','시':'시','분':'분','':''}
H=['영','한','두','세','네','다섯','여섯','일곱','여덟','아홉','열','열한','열두']
R=re.compile(r'(?P<sign>[±+−-]?)(?P<value>\d+(?:,\d+)*(?:\.\d+)?)(?P<unit>'+'|'.join(map(re.escape,U))+')')
class Input(BaseModel):
 text:str=Field(min_length=1,max_length=1500,pattern=r'\S')
class Check(Input):
 candidate:str=Field(max_length=6000)
def number(n):
 if n==0:return D[0]
 parts=[]
 for group in ('','만','억','조'):
  v=n%10000;n//=10000
  if v:
   digits=''
   for j in range(4):
    x=v%10;v//=10
    if x:digits=('' if x==1 and j else D[x])+['','십','백','천'][j]+digits
   parts.append(digits+group)
 return ''.join(reversed(parts))
def decode(s):
 total=small=digit=0
 for ch in s:
  if ch in D:digit=D.index(ch)
  elif ch in '십백천':small+=(digit or 1)*10**('십백천'.index(ch)+1);digit=0
  else:total+=(small+digit or 1)*10000**('만억조'.index(ch)+1);digit=small=0
 return total+small+digit
def render(m):
 sign,v,u=m.groups();a,_,b=v.replace(',','').partition('.')
 if len(a)>16 or len(b)>10 or not v.isascii():raise ValueError('지원 범위 밖 숫자')
 if ',' in v and not re.fullmatch(r'[1-9]\d{0,2}(,\d{3})+(\.\d+)?',v):raise ValueError('쉼표 위치')
 if len(a)>1 and a[0]=='0' and u not in ('월','일','시','분'):raise ValueError('식별번호 가능성')
 n=int(a)
 if u in ('월','일','시','분','분기','년','년물') and (b or sign):raise ValueError('기간 표기')
 bounds={'월':(1,12),'일':(1,31),'시':(1,12),'분':(0,59),'분기':(1,4)}
 if u in bounds and not bounds[u][0]<=n<=bounds[u][1]:raise ValueError('날짜 또는 시각 범위')
 special={'시':dict(enumerate(H)),'월':{6:'유',10:'시'}}.get(u,{})
 k=special.get(n,number(n))
 frac=''.join(D[int(x)] for x in b)
 back={v:k for k,v in special.items()}
 read=back[k] if k in back else decode(k)
 if read!=n or ''.join(str(D.index(x)) for x in frac)!=b:raise ValueError('수치 역변환 실패')
 spoken=' '.join(x for x in (S[sign],k+(' 점 '+frac if b else ''),U[u]) if x)
 if u in ['월','년','일','년물','분기','억원','조원','조','만 주','엔']:spoken=spoken.replace(k+' ',k,1) if not b else spoken
 return spoken
def normalize(text):
 fields=[];issues=[];out=[];end=0
 if re.search(r'\d\s*[-−/:+]\s*\d|[+±−-]\s+\d|\.\d+\.\d|(?<!\d)\.\d|\d,[,.]|[a-zA-Z]\d|\d\s+(?:%|bp)|\d\s*%[a-oq-zA-OQ-Z]|\d\s*%[pP][A-Za-z]',text):issues.append('모호한 기호 또는 식별자')
 for dt in re.finditer(r'(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일',text):
  try:datetime.date(*map(int,dt.groups()))
  except ValueError:issues.append('유효하지 않은 날짜')
 def plain(s):
  if re.search(r'[%±+−~$₩€]|(?<!\w)-',s.replace('~','')):issues.append('처리되지 않은 기호')
  return s.replace('달러/원','달러 원').replace('S&P','에스앤피').replace('GDP','지디피').replace('~','에서 ')
 for m in R.finditer(text):
  out.append(plain(text[end:m.start()]))
  try:
   if not m['unit'] and re.match(r'[A-Za-z]',text[m.end():]):raise ValueError('미지원 단위')
   spoken=render(m)
  except ValueError as e:issues.append(str(e));spoken=m[0]
  fields.append(dict(start=m.start(),end=m.end(),raw=m[0],sign=m['sign'],value=m['value'].replace(',',''),unit=m['unit'],spoken=spoken))
  out.append(spoken);end=m.end()
 out.append(plain(text[end:]))
 if '~' in text and text.count('~')!=len(re.findall(r'\d~[+-]?\d',text)):issues.append('범위 표기')
 return dict(normalized=None if issues else ''.join(out),fields=fields,issues=list(dict.fromkeys(issues)),status='review' if issues else 'ok')
@app.post('/normalize')
def transform(req:Input):return normalize(req.text)
@app.post('/verify')
def verify(req:Check):
 r=normalize(req.text)
 return dict(valid=r['status']=='ok' and req.candidate==r['normalized'],**r)
