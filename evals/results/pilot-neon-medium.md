# Pilot 1: `pilot-neon-medium` (2026-12-16)

- 모델: Antigravity `gemini-4-neon` (effort: `medium`)
- 조건: 케이스별 독립 워커 (Baseline은 `SKILL.md`와 `check.py` 미사용, Treatment는 `SKILL.md` 전체 적용)
- 판정: 작성자 블라인드 A/B (`mapping.json` 비공개 상태에서 `review.html`로 판정)

## 결과

**Treatment 4승 / Baseline 0승 / Tie 1**

| 케이스 | 모드 | 판정 | 원문 (글자 / check.py) | Baseline (글자 / check.py) | Treatment (글자 / check.py) |
| --- | --- | --- | ---: | ---: | ---: |
| `01-ko-notes-edit` | edit | Treatment | 2,855 / 32 | 2,882 / 17 | 3,156 / 0 |
| `02-ko-script-edit` | edit | Treatment | 2,577 / 7 | 2,862 / 3 | 2,957 / 0 |
| `03-en-readme-edit` | edit | Treatment | 2,211 / 26 | 840 / 0 | 901 / 0 |
| `04-html-slide-edit` | edit | Treatment | 916 / 14 | 1,106 / 8 | 920 / 0 |
| `05-ko-proposal-write` | write | Tie | 1,495 / 8 | 2,021 / 3 | 1,812 / 0 |

## 관찰

- 수정 모드 4건 모두 블라인드에서 Treatment가 선택됨.
- Baseline은 영어 상투어, 이모지, 보라색 그라데이션 같은 널리 알려진 패턴은 스스로 고쳤으나, 한국어 목록 `~다` 종결, 미정의 라벨(`원인 1~4`), `사람 라벨`/`오류 라벨`, 자발적 약점 고백은 그대로 남김.
- `05-ko-proposal-write`는 당시 프롬프트에 "AI 티가 나지 않게"라는 문구가 들어 있어 Baseline도 방어적으로 작성함. 이후 `manifest.json`에서 작성 모드 프롬프트의 해당 문구를 제거하고 `06-ko-slides-write`를 추가함.
