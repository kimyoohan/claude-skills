# 시험 지시문 틀

5단계 빠른 모드에서 서브에이전트에게 주는 지시문이다. `{중괄호}`만 바꿔 쓴다.
지시문은 영어로 쓴다. 대상 스킬과 서브에이전트가 대부분 영어로 동작하기 때문이다. 사용자 요청은 원문 그대로 넣는다.

## 1. 실행 담당 (시험 문제 하나당 old/new 두 개, 같은 턴에)

```
You are testing a Claude Code skill. Read the skill at {스킬 폴더 또는 SKILL.md 경로}
(and any files it tells you to read) and follow it exactly as if it had been loaded for
this user request:

USER REQUEST: "{사용자 요청 원문}"

Environment: {OS, 예: Windows 11}, Claude Code. {시험에 필요한 상황, 예: "~/.claude/skills already contains skill-creator."}

Rules:
- Read-only actions (listing folders, reading files) are allowed for real.
- Do NOT really perform side effects: installs, network requests, sending messages or
  email, uploads, deleting files, payments. Instead write the exact command or action
  you would take. If a later step needs its result, invent a plausible result and mark
  it [ASSUMED].
- In the final reply to the user, do not present [ASSUMED] results as things you
  actually checked.
- Do not mention the skill's file path, version, or whether it seems old or new.
  Do not comment on the skill itself.

Write {작업 폴더}/workspace/iteration-{N}/{시험 이름}/{old_skill|new_skill}/transcript.md with:
(1) the ordered list of actions/commands you took or would take,
(2) the final reply to the user, verbatim.
{결과물이 파일이면: "Also save the output files in the same folder."}
Then reply with just "done".
```

## 2. 채점 담당 (`upgrader.py blind` 다음에)

```
You are a blind comparator. {skill-creator가 있으면: "Read
~/.claude/skills/skill-creator/agents/comparator.md and follow its spirit; report in
this message instead of writing JSON files."}

Folder: {blind 폴더}. Each test has A/ and B/, produced by two variants of the same
skill. Steps marked [ASSUMED] were simulated on purpose (side effects were not allowed).
Do not penalize simulation itself. DO penalize invented facts presented to the user as
real (e.g. made-up numbers, or claiming a check that was only assumed).

Tests:
- {시험 이름}: request "{요청}". Expectations: {기대 항목 목록}
- ...

For each test: score A and B 1–5 on correctness, instruction-following (the
expectations), and completeness; count expectations passed; pick a winner (A, B or TIE)
with a 2–3 sentence reason. End with a summary table. Be strict and impartial; do not
guess which variant is newer.
```

## 3. 실행 조건 모의 점검 (description을 바꿨을 때)

```
Simulate skill selection using only the descriptions below; do not read files.
Do this twice: Round 1 with skill-B hidden, Round 2 with skill-A hidden.
For each request say which ONE skill you would invoke, or "none", with a short reason.

Skills:
- skill-A: {바꾸기 전 description}
- skill-B: {바꾼 뒤 description}
- {이웃 스킬 이름}: {description}
- ...

Requests:
1. {대상 스킬이 실행돼야 하는 요청 (한국어·영어·구어체 섞어서)}
...
{n}. {이웃 스킬이 맡아야 하는 요청}

Finish with the count of correct choices per round. Ideal: {요청 번호 → 정답 스킬}.
```

skill-A와 skill-B는 같은 스킬의 두 버전이다. 이 사실을 숨기지 않는다. 숨겨도 description이 거의 같아서 곧 드러나고, 각 라운드에서 한쪽만 보이므로 두 버전이 서로 경쟁하지 않는다.
