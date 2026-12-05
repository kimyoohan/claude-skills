# claude-skills

[한국어](README.md) | **English**

A personal collection of Claude Code skills, tuned to work well with Korean requests as well as English ones.
Skills are grouped into category folders.

## Categories

### Skill management (`skills/skill-management/`)

Skills for finding, installing, fixing and keeping a record of other skills.

| Skill | What it does | Example requests |
|---|---|---|
| [skill-upgrader](skills/skill-management/skill-upgrader) | Diagnoses and fixes a skill you already use, based on its real failures. Compares the old and new versions in a blind test and adopts the change only if the new one wins. Backs up every version so you can roll back at any time. Includes checks for Korean triggering and wording. | "Upgrade my ○○ skill", "That skill just misbehaved, log it", "Roll ○○ back to the previous version" |
| [find-skills](skills/skill-management/find-skills) | Finds and recommends skills from the skills.sh ecosystem, then installs one only after you approve. A version of Vercel's original, improved with skill-upgrader. | "Is there a skill for this?", "Find me a skill for ○○" |

Both skills also respond to Korean requests (e.g. "스킬 업그레이드해줘", "이런 거 해주는 스킬 있어?").

## Installation

Copy a skill folder into `~/.claude/skills/`. Claude Code picks it up from the next session.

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

## Requirements

- **skill-upgrader:** Python 3 (standard library only). If [skill-creator](https://github.com/anthropics/skills/tree/main/skills/skill-creator) is installed, skill-upgrader uses its full evaluation workflow and results viewer; otherwise it runs a lighter side-by-side test.
  - Backups and failure logs are stored outside the skill folder, in `~/.claude/skill-upgrader-data/`.
- **find-skills:** Node.js (for `npx`) and an internet connection.

## Attribution and license

- `find-skills` is a modified version of find-skills from [vercel-labs/skills](https://github.com/vercel-labs/skills) (MIT, Copyright (c) 2026 Vercel, Inc.). The original license is in that folder's `LICENSE`, and what changed and why is in its `CHANGELOG.md` (written in Korean).
- Everything else is under the [MIT License](LICENSE).

## Adding a skill

1. Put it in the matching category folder. If no category fits, create one and add it to the category list in both READMEs.
2. When changing a skill, go through skill-upgrader so the change is recorded in its `CHANGELOG.md`.
3. When publishing a modified version of someone else's skill, keep the original license file and credit the source.
