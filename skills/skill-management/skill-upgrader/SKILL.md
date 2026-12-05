---
name: skill-upgrader
description: Diagnose and upgrade an existing Claude skill (any SKILL.md, any domain) - records the skill's real failures, fixes the skill from them, proves the fix by testing the old version against the new one, and keeps backups plus a CHANGELOG so any version can be restored. Also checks that the skill triggers and writes well in Korean. Use it whenever the user wants to improve, fix, tune, review, audit or roll back a skill, or says a skill just misbehaved, e.g. "스킬 업그레이드해줘", "스킬 업그래이드", "이 스킬 고쳐줘", "스킬 점검해줘", "방금 스킬 이상했어 기록해줘", "스킬 지난 버전으로 돌려줘", "이 스킬 더 좋게", even when the word upgrade is not used. Not for writing a brand-new skill from scratch, which is skill-creator's job.
---

# skill-upgrader

이미 쓰고 있는 스킬을 **실제 실패 사례로 고치고, 시험으로 개선을 증명하고, 바꾼 내용을 기록해서 언제든 되돌릴 수 있게** 하는 스킬이다.

기능은 세 가지다. 사용자의 말에서 어느 것인지 고르고, 애매하면 한 번 묻는다.

| 사용자의 말 | 기능 |
|---|---|
| "방금 ○○ 스킬 이상했어", "이거 기록해줘" | ① 실패 기록 |
| "○○ 스킬 업그레이드/고쳐/점검해줘" | ② 업그레이드 |
| "○○ 스킬 되돌려줘", "지난 버전으로" | ③ 되돌리기 |

## 공통: 대상 스킬 찾기와 보조 스크립트

1. 대상 스킬 폴더를 찾는다. 사용자가 이름만 말하면 아래 순서로 `<이름>/SKILL.md`를 찾는다.
   - 현재 프로젝트의 `.claude/skills/`
   - `~/.claude/skills/`
   - 그래도 없으면 `~/.claude/plugins/` 아래를 검색한다.
   여러 개면 사용자에게 고르게 하고, 하나도 없으면 찾은 스킬 목록을 보여 준다.
2. 모든 기록·백업은 이 스킬 폴더의 `scripts/upgrader.py`로 한다. 직접 파일을 복사하거나 JSON을 손으로 고치지 않는다. 스크립트가 버전 번호, 해시, 되돌리기 직전 자동 백업을 일관되게 처리하기 때문이다.
   ```bash
   python <이 스킬 폴더>/scripts/upgrader.py info --skill <대상 스킬 폴더>
   ```
   `python`이 없으면 `python3` 또는 `py`를 쓴다. `info`는 데이터 폴더 위치, 버전 수, 미해결 실패 수를 알려 준다.
3. `info` 결과의 `under_plugin_cache`가 true이면, 그 스킬은 플러그인 설치본이라 **플러그인이 업데이트되면 수정이 사라진다.** 고치기 전에 사용자에게 알리고, 원하면 `~/.claude/skills/<이름>/`으로 복사한 개인용 사본을 고치자고 제안한다.
4. 대상이 skill-upgrader 자신이고 `scripts/upgrader.py`를 고쳤다면, 고친 스크립트가 고장 났을 때 백업·복원도 같이 고장 난다. 그때는 4단계 백업본의 스크립트(`<데이터 폴더>/versions/vNNN_…/scripts/upgrader.py`)로 `restore`를 실행한다.

데이터는 스킬 밖 `~/.claude/skill-upgrader-data/<스킬 이름>/`에 쌓인다 (`versions/`, `failures.json`, `evals/`, `workspace/`). 스킬 폴더 안에는 `CHANGELOG.md`만 추가한다. 백업이 스킬 안에 쌓이면 스킬을 업로드·공유할 때 용량만 커지기 때문이다.

---

## ① 실패 기록

스킬이 기대와 다르게 동작한 순간을 증거로 남긴다. **이 단계에서는 스킬을 고치지 않는다.** 한 건만 보고 고치면 그 상황에만 맞춘 좁은 수정이 되어 다른 상황을 망가뜨리기 쉽다. 실패가 쌓이면 공통 원인이 보인다.

1. 대화에서 아래 항목을 뽑는다. 대화에 없는 것만 사용자에게 짧게 묻는다.
   - `summary`: 한 줄 요약
   - `request`: 사용자가 실제로 한 요청 (가능하면 원문 그대로)
   - `expected`: 기대했던 결과
   - `actual`: 스킬이 실제로 한 일. 실행되지 않은 경우 "스킬이 실행되지 않음"
   - `suspected_cause`: 짐작되는 원인. 모르면 비워 둔다.
2. 위 내용을 UTF-8 JSON 파일로 임시 폴더에 쓰고 등록한다.
   ```bash
   python <이 스킬 폴더>/scripts/upgrader.py failure-add --skill <대상> --from-json <임시 JSON 경로>
   ```
3. 기록된 내용을 두세 줄로 보여 준다. 미해결 실패가 2건 이상이면 업그레이드를 제안한다.

---

## ② 업그레이드

### 1단계: 자료 모으기
- 대상 스킬의 SKILL.md와 딸린 파일을 모두 읽는다. 스크립트는 사용법이 맞는지도 본다.
- `failure-list --open`으로 미해결 실패를 읽는다.
- `CHANGELOG.md`가 있으면 읽는다. 예전에 되돌린 변경을 다시 시도하지 않기 위해서다.
- 이 스킬로 무엇을 하는지, 무엇이 아쉬웠는지 대화에서 알 수 없으면 사용자에게 묻는다. 질문은 최대 2개로 한다.

### 2단계: 진단
- [reference/checklist.md](reference/checklist.md)로 뼈대를 점검한다.
- 한국어로 쓰이는 스킬이면 [reference/korean.md](reference/korean.md)도 적용한다.
- 진단 결과는 checklist.md 끝의 **진단 리포트 형식**으로 보여 준다. 실패 기록이 있으면 각 실패의 원인을 스킬의 어느 부분과 연결할 수 있는지 밝힌다. 실패가 원인과 연결되지 않으면 연결되지 않는다고 그대로 쓴다.

**분야 지식의 빈 곳**은 따로 표시한다.
- 빈 곳이란 스킬이 정확하려면 필요한데 들어 있지 않은 사실이다. 예: 최신 세율, 사내 규정, 특정 API 사양.
- 빈 곳을 짐작으로 채우지 않는다. 그럴듯한 틀린 지식은 빈 곳보다 해롭기 때문이다.
- 빈 곳마다 채우는 방법을 제안하고, 사용자가 고르게 한다.
  - (가) 사용자에게 질문
  - (나) 웹 조사: 출처와 기준일을 함께 기록
  - (다) 사용자가 준 자료를 `reference/` 파일로 정리
- 스킬에 **이미 적힌** 사실(명령어, 옵션, 경로, URL)을 공식 문서와 대조하는 일은 빈 곳 채우기가 아니라 진단이다. 공개 문서를 읽기만 하면 되므로 묻지 않고 바로 하고, 리포트에 출처와 조회일을 적는다. 틀린 명령은 실행 단계에서 그대로 실패하기 때문이다.

### 3단계: 개선안과 승인
- 바꿀 내용을 항목별로 보여 준다. 각 항목에는 근거를 붙인다.
  - 근거의 예: 점검 항목 번호, 실패 기록 번호, 사용자 요청
  - 핵심 문장은 바꾸기 전과 후를 나란히 보여 준다.
- 수정 범위는 **대상 스킬 폴더 안**으로 한정한다.
- 고치는 방향은 skill-creator SKILL.md의 "How to think about improvements" 원칙을 따른다(설치돼 있으면 그 절을 읽는다).
  - 특정 예시에만 맞추지 말고 일반화한다.
  - 대문자 MUST 대신 이유를 설명한다.
  - 쓸모없는 문장은 지운다.
- **사용자가 승인하기 전에는 파일을 고치지 않는다.** 일부만 승인하면 그 부분만 적용한다.

### 4단계: 백업 후 적용
```bash
python <이 스킬 폴더>/scripts/upgrader.py backup --skill <대상> --label pre-upgrade --note "<요지>"
```
백업이 성공한 뒤에만 파일을 고친다. 고친 다음에는 `diff --version <방금 백업 번호>`로 실제 변경을 확인한다. 승인한 범위 밖의 변경이 있으면 되돌려서 맞춘다.

### 5단계: 시험
개선 전후를 같은 시험 문제로 비교한다. "좋아졌을 것"이라는 짐작만으로는 업그레이드라고 할 수 없다.

**시험 문제 (3~5개)**
- 미해결 실패 기록마다 1개씩 만든다(최대 3개). 그 상황을 재현하는 요청이다.
- 평범한 대표 요청 1개
- 까다로운 경계 사례 1개
- `evals/evals.json`에 이전 시험이 있으면 같이 돌린다. 이전에 고친 문제가 다시 생기지 않았는지 보는 회귀 시험이다.
- 시험 문제는 데이터 폴더의 `evals/evals.json`에 skill-creator 형식으로 저장한다. 그래야 다음 업그레이드에서 다시 쓸 수 있다. 형식은 skill-creator의 `references/schemas.md`를 따른다.

**부작용이 있는 동작은 시험에서 실제로 하지 않는다.** 설치, 외부 전송(메일·메시지·업로드), 네트워크 요청, 파일 삭제, 결제 같은 동작이다. 서브에이전트는 사용자 권한으로 실행되므로, 시험이 실제 설치나 전송을 일으키면 되돌릴 수 없다. 대신 실행할 명령을 그대로 적게 하고, 다음 단계에 결과가 필요하면 그럴듯한 결과를 지어내되 `[가정]`으로 표시하게 한다. 읽기 전용 확인(폴더 목록, 파일 읽기)은 실제로 해도 된다.

서브에이전트에게 주는 지시문은 [reference/test-prompts.md](reference/test-prompts.md)의 틀을 쓴다. 시험 지시를 띄우기 전에 이 파일을 읽는다.

**빠른 모드 (기본)**
1. 시험 문제마다 서브에이전트 두 개를 **같은 턴에** 띄운다(실행 담당 틀).
   - 하나는 4단계 백업본 경로(`versions/vNNN_…`)를 스킬로 쓴다.
   - 다른 하나는 수정된 스킬 폴더를 쓴다.
   - 결과는 `workspace/iteration-<N>/<시험 이름>/old_skill/`과 `new_skill/`에 저장하게 한다.
2. 결과를 블라인드로 옮긴다.
   ```bash
   python <이 스킬 폴더>/scripts/upgrader.py blind --skill <대상> --iteration <N>
   ```
   - 결과를 `blind/<시험 이름>/A/`, `B/`로 무작위로 옮기고, 백업 경로·스킬 경로·`old_skill`/`new_skill`·`vNNN` 같은 흔적을 지운다.
   - 대응표는 `blind` 폴더 밖의 `blind_map.json`에 저장한다. 채점이 끝날 때까지 비교 담당에게 주지 않는다.
   - "확인할 줄"이 나오면 읽어 보고, "the old skill"처럼 버전이 드러나는 표현은 손으로 지운다. 실행 담당이 버전에 대한 감상을 적는 경우가 있어서 자동 치환만으로는 다 지워지지 않는다.
3. 비교 담당 서브에이전트를 하나 더 띄운다(채점 담당 틀). `blind/` 폴더만 알려 주고, 어느 쪽이 새 버전인지는 알려 주지 않는다.
   - skill-creator가 설치돼 있으면 그 폴더의 `agents/comparator.md` 지침대로 채점하게 한다.
   - 없으면 정확성·지시 준수·완성도를 각 5점으로 채점하게 한다.
   - 채점이 끝나면 `blind_map.json`으로 A/B를 old/new로 되돌려 승패를 센다.
4. description을 바꿨다면 실행 조건을 모의 점검한다(모의 점검 틀).
   - 서브에이전트에게 사용자 요청과 스킬 목록(이름과 description만)을 준다. 목록에는 바꾸기 전 버전, 후 버전, 비슷한 이웃 스킬을 넣는다.
   - 어떤 스킬을 쓰겠는지 고르게 한다.
   - 이 결과는 실제 실행을 그대로 재현한 것이 아니므로, 리포트에 **모의 점검**이라고 밝힌다.

**정밀 모드 (사용자가 원하거나 변경이 클 때)**
- skill-creator SKILL.md의 "Running and evaluating test cases" 절차를 그대로 따른다.
  - 기준선(baseline)은 `old_skill`, 즉 4단계 백업본 경로로 한다.
  - 작업 폴더는 데이터 폴더의 `workspace/`로 한다.
- 결과 화면(`eval-viewer/generate_review.py`)을 열어 사용자가 직접 보게 한다.
- description 자동 최적화(`run_loop.py`)는 터미널 `claude` 명령이 있을 때만 제안한다.

skill-creator가 없으면 빠른 모드만 가능하다. 사용자에게 그 사실과 설치 방법을 한 줄로 알린다. 설치 위치는 `~/.claude/skills/skill-creator/`이고, 원본은 GitHub `anthropics/skills` 저장소의 `skills/skill-creator`다.

### 6단계: 판정
**판정은 시험한 그대로의 스킬에 내린다.** 시험이 끝난 뒤 스킬 파일(SKILL.md, reference, scripts)을 한 글자라도 고치면, 그 버전은 시험을 거치지 않은 버전이 된다. 시험 결과를 보고 더 고치고 싶은 점이 생기면 둘 중 하나만 한다.
- 고친 뒤 5단계 시험을 다시 돌리고 그 결과로 판정한다. 영향받는 시험만 다시 돌려도 된다.
- 지금은 고치지 않고 CHANGELOG의 "남은 문제"에 다음 업그레이드 후보로 적는다.

CHANGELOG는 스킬 동작에 영향이 없으므로 이 규칙의 예외다.

- **채택:** 새 버전이 한 번 이상 이기고 한 번도 지지 않음 (실패 재현 문제에서는 반드시 이겨야 함)
  1. CHANGELOG를 쓴다. 버전 번호는 `versions` 목록의 마지막 번호 + 1이다.
  2. `backup --label upgraded`로 최종 상태를 남긴다. **이것이 마지막 파일 작업이다.** CHANGELOG까지 들어간 상태를 백업해야 그 버전으로 되돌렸을 때 기록도 함께 돌아온다. 백업 번호가 1에서 정한 번호와 다르면 CHANGELOG를 고치고 다시 백업한다.
  3. `info`의 `current_matches_latest`가 true인지 확인한다. false이면 백업 뒤에 무언가 바뀐 것이므로, `diff`로 찾아서 바로잡는다.
  4. 해결된 실패를 `failure-resolve --ids … --version <번호>`로 닫는다.
- **불채택:** 한 번이라도 짐
  1. `restore --version <4단계 백업 번호>`로 되돌린다. 스크립트가 새 버전도 자동 보관하므로 잃는 것은 없다.
  2. 진 이유를 분석하고 되돌림을 CHANGELOG에 기록한다.
  3. `backup --label rolled-back`으로 기록까지 들어간 상태를 남기고, `current_matches_latest`를 확인한다.
  4. 다른 방향을 제안한다.
- **멈추고 묻기:** 아래 경우에는 더 고치지 말고 사용자에게 설계 결정을 요청한다. 같은 방향으로 계속 고치면 스킬이 누더기가 되기 때문이다.
  - 같은 실패가 두 번의 업그레이드 뒤에도 남음
  - 고칠 때마다 다른 시험이 깨짐

CHANGELOG는 [reference/changelog-format.md](reference/changelog-format.md) 형식으로 대상 스킬 폴더의 `CHANGELOG.md` 맨 위에 쓴다.

### 7단계: 결과 보고
아래 내용만 짧게 보고한다.
- 바뀐 점
- 시험 결과 (승·무·패)
- 뼈대 점수 변화
- 남은 빈 곳
- 새 버전 번호

---

## ③ 되돌리기

1. `versions`로 목록을 보여 준다. 각 버전에서 무엇이 바뀌었는지는 CHANGELOG를 참고해 설명한다.
2. 사용자가 버전을 고르면 `diff --version <번호>`로 현재와의 차이를 요약해 보여 주고 확인을 받는다.
3. `restore --version <번호>`를 실행한다. 되돌리기 직전 상태는 스크립트가 자동으로 새 버전으로 보관한다.
4. CHANGELOG에 되돌림을 기록한다. 되돌린 버전의 CHANGELOG에는 그 뒤의 기록이 없으므로, 되돌리기 직전 버전의 CHANGELOG 내용을 이어 붙인 뒤 되돌림 항목을 맨 위에 추가한다.
5. `backup --label rolled-back`으로 마무리하고 `current_matches_latest`를 확인한다.

---

## skill-creator와의 관계

- 새 스킬을 처음부터 만드는 일, 그리고 정밀 시험과 결과 화면은 skill-creator의 몫이다. 이 스킬은 그 앞뒤를 맡는다.
  - 앞: 실패 수집과 진단
  - 뒤: 판정, 기록, 되돌리기
- 시험 방법을 직접 새로 만들지 말고, 설치돼 있으면 skill-creator의 절차와 채점 지침을 쓴다.
- 사용자가 "새 스킬 만들어줘"라고 하면 skill-creator를 쓰라고 안내한다.
