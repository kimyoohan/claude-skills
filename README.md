# claude-skills

Claude Code에서 쓰는 개인 스킬 모음입니다. 한국어로 요청해도 잘 동작하도록 다듬었습니다.
스킬은 카테고리별 폴더로 정리합니다.

*A collection of Claude Code skills, tuned to work well with Korean requests. Skills are grouped by category.*

## 카테고리

### 스킬 관리 (`skills/skill-management/`)

스킬을 찾고, 설치하고, 고치고, 기록하는 스킬입니다.

| 스킬 | 하는 일 | 이렇게 말하면 실행 |
|---|---|---|
| [skill-upgrader](skills/skill-management/skill-upgrader) | 이미 쓰는 스킬을 실제 실패 사례로 진단하고 고칩니다. 개선 전후를 블라인드 시험으로 비교해 이긴 경우에만 채택하고, 모든 버전을 백업해 언제든 되돌릴 수 있습니다. 한국어 요청·말투 점검을 포함합니다. | "○○ 스킬 업그레이드해줘", "방금 스킬 이상했어 기록해줘", "○○ 스킬 지난 버전으로 돌려줘" |
| [find-skills](skills/skill-management/find-skills) | skills.sh 생태계에서 필요한 스킬을 찾아 추천하고, 승인을 받은 뒤 설치합니다. Vercel 원본을 skill-upgrader로 개선한 버전입니다. | "이런 거 해주는 스킬 있어?", "○○ 스킬 찾아줘" |

## 설치

스킬 폴더를 `~/.claude/skills/` 아래에 복사하면 됩니다. 다음 Claude Code 세션부터 인식됩니다.

**Windows (PowerShell)**
```powershell
git clone https://github.com/kimyoohan/claude-skills.git
Copy-Item -Recurse claude-skills\skills\skill-management\skill-upgrader "$HOME\.claude\skills\"
Copy-Item -Recurse claude-skills\skills\skill-management\find-skills "$HOME\.claude\skills\"
```

**macOS / Linux**
```bash
git clone https://github.com/kimyoohan/claude-skills.git
cp -r claude-skills/skills/skill-management/{skill-upgrader,find-skills} ~/.claude/skills/
```

**Skills CLI (`npx skills`)**
```bash
npx skills add kimyoohan/claude-skills --skill skill-upgrader -g -a claude-code
```

## 각 스킬에 필요한 것

- **skill-upgrader:** Python 3 (표준 라이브러리만 사용). [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator)가 설치돼 있으면 정밀 시험과 결과 화면을 함께 씁니다. 없으면 간단한 비교 시험으로 진행합니다.
  - 백업·실패 기록은 스킬 폴더 밖 `~/.claude/skill-upgrader-data/`에 저장됩니다.
- **find-skills:** Node.js (`npx`)와 인터넷 연결이 필요합니다.

## 원 저작물과 라이선스

- `find-skills`는 [vercel-labs/skills](https://github.com/vercel-labs/skills)의 find-skills를 고친 버전입니다 (MIT, Copyright (c) 2026 Vercel, Inc.). 원본 라이선스는 해당 폴더의 `LICENSE`에 있고, 무엇을 왜 바꿨는지는 `CHANGELOG.md`에 있습니다.
- 그 밖의 모든 내용은 [MIT 라이선스](LICENSE)입니다.

## 스킬 추가 규칙

1. 알맞은 카테고리 폴더에 넣습니다. 맞는 카테고리가 없으면 새로 만들고 이 README의 카테고리 목록에 추가합니다.
2. 고칠 때는 skill-upgrader로 진행해 `CHANGELOG.md`를 남깁니다.
3. 다른 사람의 스킬을 고쳐 올릴 때는 원본 라이선스 파일과 출처를 함께 둡니다.
