# 금융 표현 정규화 API

[프로젝트 소개](../../README.md) / [대표 음성](../README.md) / [실험과 재현](../evaluation/README.md)

## 설계 기준

`0.5%p 오른 7.2%`에는 변동 폭과 최종 비율이 함께 나옵니다. `%`부터 일괄 치환하면 `%p`가 분리될 수 있어, 긴 단위를 먼저 읽고 부호와 소수부를 따로 보존합니다.

```mermaid
flowchart TD
    A[금융 뉴스 원문] --> B[원문 위치와 부호, 값, 단위 추출]
    B --> C[문맥에 따라 한국어 발음으로 변환]
    C --> D{표기 검사와 수치 역산 통과}
    D -->|예| E[표준 대본 반환]
    D -->|아니요| F[검수 사유 반환]
    E --> G[후보 대본과 전체 문자열 대조]
```

| 입력 | 변환 | 처리 기준 |
|---|---|---|
| `±0.3%p` | 플러스마이너스 영 점 삼 퍼센트포인트 | 부호와 단위를 각각 보존 |
| `1,350.20원` | 천삼백오십 점 이영 원 | 소수부의 마지막 0까지 읽기 |
| `2.1~2.4%` | 이 점 일에서 이 점 사 퍼센트 | 범위 양 끝을 원문 순서로 연결 |
| `오전 9시 05분` | 오전 아홉 시 오 분 | 시와 분에 서로 다른 수사 사용 |
| `6월 10일` | 유월 십일 | 6월과 10월의 관용 발음 처리 |

## 로컬 실행

저장소 루트에서 Python 3.11로 실행합니다. API와 테스트는 GPU나 음성 모델 없이 사용할 수 있습니다.

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python test_api.py -v
python -m uvicorn api:app --host 127.0.0.1 --port 8063
```

서버가 실행되면 [로컬 API 문서](http://127.0.0.1:8063/docs)에서 두 요청을 시험할 수 있습니다.

### POST /normalize

```bash
curl http://127.0.0.1:8063/normalize -H 'Content-Type: application/json' -d '{"text":"기준금리를 0.25%p 인하했습니다."}'
```

```json
{
  "normalized": "기준금리를 영 점 이오 퍼센트포인트 인하했습니다.",
  "fields": [
    {"start": 6, "end": 12, "raw": "0.25%p", "sign": "", "value": "0.25", "unit": "%p", "spoken": "영 점 이오 퍼센트포인트"}
  ],
  "issues": [],
  "status": "ok"
}
```

원문에서 `text[start:end]`를 꺼내면 `raw`와 같습니다. `005930`처럼 식별번호일 수 있는 숫자나 `2027년 2월 29일`처럼 유효하지 않은 날짜는 `status=review`와 사유를 반환하며 `normalized`는 `null`입니다.

### POST /verify

```bash
curl http://127.0.0.1:8063/verify -H 'Content-Type: application/json' -d '{"text":"기준금리를 0.25%p 인하했습니다.","candidate":"기준금리를 영 점 이오 퍼센트 인하했습니다."}'
```

후보 대본에서 ‘포인트’가 빠졌으므로 `valid=false`입니다. 원문이 검수 대상이거나 표준 대본과 공백 하나라도 다르면 통과하지 않습니다.

## 검증 범위

[테스트](../../test_api.py)는 기대 발음, 모호한 입력, 손상된 대본, 정수 변환과 역산, 요청 형식, [고정 대본](../../freeze.json)과의 일치를 검사합니다.

두 API는 [같은 정규화 함수](../../api.py)를 사용합니다. 규칙 자체가 잘못된 경우 두 결과가 같을 수 있고, 표준 대본과 의미가 같은 다른 표현도 거부합니다. 실제 합성음에서 수치가 전달됐는지는 [별도 청취 평가](../evaluation/README.md)로 확인했습니다.
