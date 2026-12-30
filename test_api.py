import unittest,random,json
from fastapi.testclient import TestClient
from api import app,number,decode
from pathlib import Path
c=TestClient(app)
def post(path,**v):
 r=c.post('/'+path,json=v);assert r.status_code==200,r.text;return r.json()
class Tests(unittest.TestCase):
 def test_fixtures(self):
  for raw,expected in [('±0.3%p','플러스마이너스 영 점 삼 퍼센트포인트'),('3.05%','삼 점 영오 퍼센트'),('5bp','오 비피'),('-1.25%','마이너스 일 점 이오 퍼센트'),('72,500원','칠만이천오백 원'),('1,350.20원','천삼백오십 점 이영 원'),('6월 10일','유월 십일'),('오전 9시 05분','오전 아홉 시 오 분'),('2.1~2.4%','이 점 일에서 이 점 사 퍼센트'),('3조 2,400억원','삼조 이천사백억 원')]:
   self.assertEqual(post('normalize',text=raw)['normalized'],expected)
 def test_reject(self):
  for t in ['2027-06-10','2027년 2월 29일','005930','12,45원','1.2.3%','A123','1USD','13시','3 %p','± 1','-3~','5%px','₩200','10:30','5/10','1,000,00원']:
   self.assertEqual(post('normalize',text=t)['status'],'review',t)
 def test_integrity(self):
  for text,change in [('금리 5bp 상승','금리 오 비피 하락'),('1.20원','일 점 이 원'),('±0.3%p','영 점 삼 퍼센트포인트'),('0.25%p','영 점 이오 퍼센트'),('1~2%','이에서 일 퍼센트'),('3.5원','삼 점 오 달러')]:
   self.assertFalse(post('verify',text=text,candidate=change)['valid'])
 def test_roundtrip(self):
  r=random.Random(355)
  for n in [*range(10001),10**16-1,*[r.randrange(10**16) for _ in range(10000)]]:self.assertEqual(n,decode(number(n)))
 def test_inputs(self):
  for t in ('','  ','1'*1501):self.assertEqual(c.post('/normalize',json=dict(text=t)).status_code,422)
 def test_cases(self):
  records={}
  for l in Path('cases.tsv').read_text().splitlines():
   i,g,t,k=l.split('\t');r=post('normalize',text=t)
   self.assertEqual(r['status'],'ok',i)
   for field in r['fields']:self.assertEqual(field['raw'],t[field['start']:field['end']])
   self.assertTrue(post('verify',text=t,candidate=r['normalized'])['valid'])
   self.assertFalse(post('verify',text=t,candidate=r['normalized']+' 영')['valid'])
   records[i]=r
  self.assertEqual(len(records),36)
  if Path('freeze.json').exists():self.assertEqual(records,json.loads(Path('freeze.json').read_text()))
  else:Path('pending.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
if __name__=='__main__':unittest.main()
