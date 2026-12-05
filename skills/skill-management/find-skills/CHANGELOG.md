# CHANGELOG — find-skills

## v2 — 2026-12-06 — 한국어 실행 조건, 설치 안전성, Windows 대응
- 백업: 이 변경 직전 상태(vercel-labs 원본)는 v1에 보관
- 계기: 사용자 요청 "find-skills 스킬 업그레이드해줘" (실패 기록 없음, 뼈대 점검 33/44)
- 바꾼 것:
  - description: 한국어 요청 표현 추가, skill-creator/skill-upgrader와 경계 명시 — 영어만 있어 한국어 요청에서 누락 우려 (A2, A5, K1)
  - Step 0 추가: 이미 설치된 스킬 먼저 확인 — 중복 설치 시 두 스킬이 같은 요청을 두고 경쟁
  - 검색: 항상 검색어를 넣도록 함(검색어 없는 find는 대화형이라 멈춤), Node/npx 필요 조건과 실패 시 대안, 한국어 요청도 영어 키워드로 검색 (C5, D3)
  - 품질 확인: 설치 전 SKILL.md·scripts 읽고 위험 요소 알리기, 기준마다 이유 추가, 읽지 못했으면 그렇다고 말하기 (C2, D5)
  - 설치: `--skill <name> -g -a claude-code -y`, 사용자 동의 후에만, Windows·로컬 수정 시 `--copy` (D4, D5)
  - 업데이트 경고: `npx skills update`가 직접 고친 스킬을 덮어쓸 수 있으니 check/ls로 modified 확인 후 백업
  - 기준일 없는 설치 수(185K, 100K+) 삭제 — skills.sh에서 그때그때 확인 (E1)
  - 사용자 언어로 답하기, 한국어 예시("~습니다"체) (K2)
  - 맞는 스킬이 없으면 skill-creator 안내 추가, list/check/remove 명령 정리
  - CLI 옵션은 vercel-labs/skills README·docs/commands.md·docs/agents.md(2026-12-06 조회)와 대조
- 시험 결과: 빠른 모드, 시험 3개 블라인드 비교에서 새 버전 승 3 · 무 0 · 패 0 (기대 항목 충족 13/13 vs 원본 6/13). description 모의 점검은 8/8 동점(새 버전이 한국어 요청에서 더 확실)
- 시험 후 손본 것: 시험에서 새 버전이 시뮬레이션된 내용 점검을 실제 확인처럼 말한 점을 보고 Step 4에 "읽지 못했으면 그렇다고 말한다" 한 문장 추가 (재시험은 안 함)
- 남은 문제: Windows에서 심볼릭 링크가 실제로 실패하는지, update가 modified 스킬을 정말 덮어쓰는지는 실행해 보지 않음 (문서 기준 추정)
