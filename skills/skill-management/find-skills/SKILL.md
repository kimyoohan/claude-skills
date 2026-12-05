---
name: find-skills
description: Helps users discover and install agent skills when they ask questions like "how do I do X", "find a skill for X", "is there a skill that can...", or express interest in extending capabilities. This skill should be used when the user is looking for functionality that might exist as an installable skill. Also use it for Korean requests such as "이런 거 해주는 스킬 있어?", "○○ 스킬 찾아줘", "○○ 스킬 설치해줘", "스킬 추천해줘". Not for writing a new skill from scratch (use skill-creator) or improving a skill that is already installed (use skill-upgrader).
---

# Find Skills

This skill helps you discover and install skills from the open agent skills ecosystem.

Flow: check what is already installed → search → verify quality and read the skill's contents → present options → install only after the user says yes.

## When to Use This Skill

Use this skill when the user:

- Asks "how do I do X" where X might be a common task with an existing skill
- Says "find a skill for X" or "is there a skill for X" (in Korean: "○○ 스킬 있어?", "○○ 스킬 찾아줘")
- Asks "can you do X" where X is a specialized capability
- Expresses interest in extending agent capabilities
- Wants to search for tools, templates, or workflows
- Mentions they wish they had help with a specific domain (design, testing, deployment, etc.)

Not for: building a brand-new skill (skill-creator) or fixing/tuning an installed one (skill-upgrader).

## What is the Skills CLI?

The Skills CLI (`npx skills`, from `vercel-labs/skills`) is the package manager for the open agent skills ecosystem. Skills are modular packages that extend agent capabilities with specialized knowledge, workflows, and tools.

**Requires** Node.js (for `npx`) and network access. If `npx` is missing, tell the user to install Node.js LTS, and meanwhile search on https://skills.sh/ instead.

**Key commands:**

- `npx skills find <query> [--owner <owner>]` - Search by keyword, optionally scoped to a GitHub owner
- `npx skills add <owner/repo> --skill <name>` - Install a skill (`-l`/`--list` shows a repo's skills without installing)
- `npx skills ls -g` - List globally installed skills and their status (tracked / modified / untracked / missing)
- `npx skills check` - Read-only check for available updates or local changes
- `npx skills update` - Update installed skills
- `npx skills remove -g <name>` - Uninstall a skill

**Browse skills at:** https://skills.sh/ (skill pages: `https://skills.sh/<owner>/<repo>/<skill>`)

## How to Help Users Find Skills

### Step 0: Check What Is Already Installed

Before searching, look at `~/.claude/skills/` and the project's `.claude/skills/` (or run `npx skills ls -g`). If a matching skill is already installed, tell the user and use it instead of installing a duplicate. Two skills for the same job compete for the same requests and make triggering unpredictable.

### Step 1: Understand What They Need

When a user asks for help with something, identify:

1. The domain (e.g., React, testing, design, deployment)
2. The specific task (e.g., writing tests, creating animations, reviewing PRs)
3. Whether this is a common enough task that a skill likely exists

### Step 2: Check the Leaderboard First

If you can read web pages, check the [skills.sh leaderboard](https://skills.sh/) to see whether a well-known skill already exists for the domain. The leaderboard ranks skills by total installs, surfacing the most popular and battle-tested options. Well-known publishers include `vercel-labs/agent-skills` (React, Next.js, web design) and `anthropics/skills` (frontend design, document processing). Install counts change constantly, so read current numbers from the site rather than quoting remembered ones. If you cannot reach the site, go straight to Step 3.

### Step 3: Search for Skills

Run the find command, **always with a query**:

```bash
npx skills find <query> [--owner <owner>]
```

Without a query the command opens an interactive picker that waits for keyboard input, which hangs in an agent shell.

For example:

- User asks "how do I make my React app faster?" → `npx skills find react performance`
- User asks "can you help me with PR reviews?" → `npx skills find pr review`
- User asks "I need to create a changelog" → `npx skills find changelog`

Search in English even when the user writes in Korean ("엑셀 정리" → `npx skills find excel`), since skill names and descriptions are almost all English.

If the command fails (no network, npm error), say so briefly and fall back to the skills.sh website or a web search for "<topic> agent skill SKILL.md".

### Step 4: Verify Quality Before Recommending

**Do not recommend a skill based solely on search results.** A skill's instructions and scripts run with the user's own permissions, so a careless or malicious skill can do real damage. Check:

1. **Install count** — Prefer skills with 1K+ installs; be cautious under 100. Many installs means many people have already hit the obvious problems.
2. **Source reputation** — Official sources (`vercel-labs`, `anthropics`, `microsoft`) are more trustworthy than unknown authors.
3. **GitHub stars** — Check the source repository. Treat a repo with <100 stars with skepticism.
4. **Contents** — Read the skill's SKILL.md and any `scripts/` on GitHub (or via its skills.sh page) before installing. Tell the user in one or two lines what it does and flag anything risky: deleting files, sending data to outside servers, asking for API keys or tokens, or running downloaded code. If you could not actually read the contents, say so plainly instead of implying a review happened.

### Step 5: Present Options to the User

Answer in the user's language. For each relevant skill, give:

1. The skill name and what it does
2. The install count and source (as currently shown on skills.sh)
3. Anything risky found in Step 4
4. The install command
5. A link to learn more at skills.sh

Example (Korean user):

```
React 성능 개선에 쓸 만한 스킬을 찾았습니다.

- react-best-practices (vercel-labs/agent-skills): Vercel 엔지니어링 팀의
  React·Next.js 성능 최적화 가이드입니다. 설치 수가 많은 공식 스킬이고,
  내용을 확인해 보니 파일 삭제나 외부 전송 같은 위험한 동작은 없습니다.
- 설치: npx skills add vercel-labs/agent-skills --skill react-best-practices -g -a claude-code -y
- 자세히: https://skills.sh/vercel-labs/agent-skills/react-best-practices

설치할까요?
```

### Step 6: Install Only After the User Agrees

Installing adds instructions that will run in every future session, so wait for a clear yes. Then run:

```bash
npx skills add <owner/repo> --skill <name> -g -a claude-code -y
```

- `-g` installs for the user (`~/.claude/skills/`) instead of the current project; drop it if the user wants the skill in this project only.
- `-a claude-code` limits the install to Claude Code. Without it, the CLI may install into every agent it detects on the machine.
- `-y` skips the CLI's own prompts. That is fine only because the user already approved in chat.
- On Windows, if the install fails while creating a symlink, or the user plans to edit the skill locally (for example with skill-upgrader), add `--copy` so the skill is a plain folder.

Afterwards, confirm the folder exists in `~/.claude/skills/<name>/`. If the new skill does not show up, tell the user to start a new session.

### Updating Installed Skills

`npx skills update` can overwrite skills the user has modified locally. Before updating, run `npx skills check` or `npx skills ls -g` and look for skills marked `modified`. For those, ask the user first and suggest backing them up with skill-upgrader.

## Common Skill Categories

When searching, consider these common categories:

| Category        | Example Queries                          |
| --------------- | ---------------------------------------- |
| Web Development | react, nextjs, typescript, css, tailwind |
| Testing         | testing, jest, playwright, e2e           |
| DevOps          | deploy, docker, kubernetes, ci-cd        |
| Documentation   | docs, readme, changelog, api-docs        |
| Code Quality    | review, lint, refactor, best-practices   |
| Design          | ui, ux, design-system, accessibility     |
| Productivity    | workflow, automation, git                |
| Documents       | pdf, docx, xlsx, pptx                    |

## Tips for Effective Searches

1. **Use specific keywords**: "react testing" is better than just "testing"
2. **Try alternative terms**: If "deploy" doesn't work, try "deployment" or "ci-cd"
3. **Check popular sources**: Many skills come from `vercel-labs/agent-skills`, `anthropics/skills`, or `ComposioHQ/awesome-claude-skills`

## When No Skills Are Found

If no relevant skill exists, or none passes Step 4:

1. Say that no suitable skill was found (and why, if candidates were rejected)
2. Offer to do the task directly with your general capabilities
3. If it is a recurring task, suggest making a skill: with skill-creator if it is installed (it drafts and tests the skill), or `npx skills init <name>` for a bare SKILL.md template

Example:

```
"xyz" 관련 스킬을 찾아봤지만 쓸 만한 것이 없었습니다.
이 작업은 지금 바로 도와드릴 수 있습니다. 진행할까요?

자주 하는 작업이라면 skill-creator로 전용 스킬을 만들 수도 있습니다.
```
