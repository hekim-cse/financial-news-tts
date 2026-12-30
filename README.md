# Financial News TTS

<h3 align="center">한국어 금융 뉴스의 숫자와 단위를 읽는 음성 합성 실험</h3>

<p align="center">
  <strong>±0.3%p</strong>를 <strong>플러스마이너스 영 점 삼 퍼센트포인트</strong>로 풀어 쓰면<br>
  청취자에게 부호와 단위가 정확히 전달될까요?
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11">
  <img src="https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/PyTorch-2.8-EE4C2C?style=flat-square&logo=pytorch&logoColor=white" alt="PyTorch 2.8">
  <img src="https://img.shields.io/badge/Qwen3--TTS-1.7B-615CED?style=flat-square" alt="Qwen3-TTS 1.7B">
</p>

<p align="center">
  <a href="docs/samples/16_123_A.wav"><strong>원문 듣기</strong></a>　|　
  <a href="docs/samples/16_123_B.wav"><strong>변환 후 듣기</strong></a>　|　
  <a href="docs/README.md">대표 사례 6쌍</a>
</p>

## 프로젝트 요약

주간 수익률 `-0.04%`에서 ‘마이너스’가 빠지면 손실이 수익으로 들릴 수 있습니다. 가상 금융 뉴스 대본을 그대로 합성해 보니 실제로 음수 부호가 빠지거나 `%p`가 ‘퍼센트포인트’로 읽히지 않는 경우가 있었습니다.

이 문제를 줄이기 위해 숫자와 부호, 단위를 한국어 발음으로 풀어 쓰고 변환문을 원문에서 생성한 표준 대본과 대조하는 API를 만들었습니다. 같은 음색과 시드로 원문과 변환문을 각각 합성한 뒤, 두 음성에서 금융정보가 어떻게 전달되는지 비교했습니다.

## 핵심 처리 구조

```mermaid
flowchart LR
    A[금융 뉴스 원문] --> B[금융 표현 추출]
    B --> C[한국어 발음 정규화]
    C --> D[원문 대조 및 변환문 확정]
    A --> E[원문 음성 합성]
    D --> F[변환문 음성 합성]
    E --> G[청취 비교]
    F --> G
```

## 주요 실험 결과

| 비교 기준 | 원문 | 변환 후 |
|---|---:|---:|
| 퍼센트포인트 단위가 들린 음성 | 0/15 | **15/15** |
| 지표와 수치, 부호, 단위, 방향이 모두 전달된 음성 | 77/108 | **101/108** |
| 세 시드에서 모두 통과한 문장 | 21/36 | **29/36** |

가상 문장 36개를 시드 3종으로 합성한 **AI 청취 평가**입니다. 원문에서 통과한 77건 중 2건은 변환 후 첫 자음이 불분명해 판정을 유보했습니다.

## 상세 문서

| 문서 | 내용 |
|---|---|
| [음성 비교](docs/README.md) | 금액과 부호가 달라진 사례, 첫 음절이 흐려지거나 반복된 사례 |
| [API 구현과 실행](docs/api/README.md) | 정규화 규칙, 원문 대조, 요청 예시와 테스트 |
| [실험과 재현](docs/evaluation/README.md) | 108쌍의 판정 기록, 회귀 분석, 모델 설정과 한계 |

## API 실행과 실험 재현

저장소 루트에서 Python 3.11로 실행합니다. **API 테스트와 저장된 결과 검산은 GPU 없이 가능**하며, 음성을 다시 합성할 때만 Apple MPS와 모델이 필요합니다.

<details>
<summary><strong>1. API 서버 실행과 테스트</strong></summary>

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python test_api.py -v
python check_results.py
python -m uvicorn api:app --host 127.0.0.1 --port 8063
```

[로컬 API 문서](http://127.0.0.1:8063/docs)를 열거나, 서버를 켜 둔 채 다른 터미널에서 두 요청을 실행하세요.

```bash
curl http://127.0.0.1:8063/normalize -H 'Content-Type: application/json' -d '{"text":"기준금리를 0.25%p 인하했습니다."}'
curl http://127.0.0.1:8063/verify -H 'Content-Type: application/json' -d '{"text":"기준금리를 0.25%p 인하했습니다.","candidate":"기준금리를 영 점 이오 퍼센트 인하했습니다."}'
```

첫 요청은 `0.25%p`를 ‘영 점 이오 퍼센트포인트’로 변환합니다. 두 번째 요청은 후보 대본에서 ‘포인트’가 빠져 `valid=false`를 반환합니다. [요청과 응답 상세 보기](docs/api/README.md)

</details>

<details>
<summary><strong>2. 저장된 108쌍의 평가 결과 검산</strong></summary>

```bash
python3 check_results.py
```

[검산 스크립트](check_results.py)는 체크섬과 대본, 시드별 청취 기록을 대조합니다. 저장된 판정 기준으로 원문 77건과 변환 후 101건이 통과하며, 개선 26건과 퇴행 2건이 집계됩니다. 음성을 다시 평가하는 절차는 포함하지 않습니다.

</details>

<details>
<summary><strong>3. 원문과 변환문 음성 216개 다시 합성하기</strong></summary>

Apple MPS를 지원하는 Mac에서 새 터미널을 열고 저장소 루트로 이동하세요. 실험에 사용한 [Qwen3-TTS 1.7B Base 모델](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base/tree/fd4b254389122332181a7c3db7f27e918eec64e3)을 내려받아 [기준 음성](reference.wav)과 함께 사용합니다.

```bash
python3.11 -m venv .venv-tts
source .venv-tts/bin/activate
python -m pip install -r requirements-tts.txt
export HF_HOME="${HF_HOME:-$HOME/.cache/huggingface}"
hf download Qwen/Qwen3-TTS-12Hz-1.7B-Base --revision fd4b254389122332181a7c3db7f27e918eec64e3
export HF_HUB_OFFLINE=1
mkdir -p wav
python run.py
```

[합성 스크립트](run.py)는 [원문](cases.tsv)과 [고정 변환문](freeze.json)을 시드 42, 123, 2026으로 합성합니다. `wav/16_123_A.wav`는 16번 문장의 시드 123 원문 음성이고, `wav/16_123_B.wav`는 같은 조건의 변환 음성입니다.

이미 있는 파일은 건너뜁니다. 전체를 새로 합성하려면 빈 `wav/` 폴더에서 시작하세요. 실행 환경에 따라 파형이 달라질 수 있습니다. [실험 조건과 판정 방법](docs/evaluation/README.md)

</details>
