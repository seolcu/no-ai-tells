# no-ai-tells 평가 하네스

`skills/no-ai-tells/SKILL.md`가 실제로 AI 패턴을 줄이는지 검증하기 위한 블라인드 A/B 평가 도구입니다.

## 구성

- `cases/manifest.json`: 평가 케이스 목록 (수정 모드 4건, 무지시 작성 모드 2건)
- `scripts/gen_specs.py`: 케이스별 Baseline(스킬 미적용) / Treatment(스킬 적용) 워커 지시서 생성
- `scripts/prepare_review.py`: `check.py` 검사, 글자 수와 숫자 보존 집계, A/B 무작위 셔플, 브라우저용 `review.html` 생성
- `scripts/unblind.py`: 사람의 블라인드 판정(`judgments.json`)과 자동 검사 결과를 합쳐 요약 출력
- `results/`: 완료된 평가 실행 요약 기록
- `runs/`: 개별 실행 산출물 (`.gitignore` 대상)

## 실행 순서

1. 워커 지시서 생성:

```bash
python3 evals/scripts/gen_specs.py my-run
# 특정 케이스만 돌릴 때:
python3 evals/scripts/gen_specs.py my-run --cases 05-ko-proposal-write,06-ko-slides-write
```

2. Orca 오케스트레이션으로 `evals/runs/my-run/specs/*.md`를 독립 워커로 실행 (`--agent antigravity --model gemini-4-neon --effort medium` 등). Baseline 워커는 `skills/`를 읽지 않도록 지시서에 격리 조건이 포함됨.

3. 블라인드 리뷰 HTML 생성:

```bash
python3 evals/scripts/prepare_review.py evals/runs/my-run
```

4. 브라우저에서 `evals/runs/my-run/review.html`을 열어 A/B 판정 후 `judgments.json`을 `evals/runs/my-run/judgments.json`에 저장.

5. 블라인드 해제 및 집계:

```bash
python3 evals/scripts/unblind.py evals/runs/my-run
```
