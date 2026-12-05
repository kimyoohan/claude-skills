#!/usr/bin/env python3
"""skill-upgrader 보조 스크립트: 버전 백업·복원·비교, 실패 기록 관리.

표준 라이브러리만 사용한다. 모든 데이터는 대상 스킬 폴더 밖
(~/.claude/skill-upgrader-data/<스킬이름>/)에 저장해서 스킬 자체를 무겁게 만들지 않는다.

사용법 (python 대신 python3 또는 py 를 써도 된다):
  python upgrader.py info     --skill <스킬폴더>
  python upgrader.py backup   --skill <스킬폴더> [--label 이름] [--note 메모]
  python upgrader.py versions --skill <스킬폴더>
  python upgrader.py diff     --skill <스킬폴더> --version N [--to M]
  python upgrader.py restore  --skill <스킬폴더> --version N
  python upgrader.py failure-add     --skill <스킬폴더> --from-json <파일>
  python upgrader.py failure-list    --skill <스킬폴더> [--open]
  python upgrader.py failure-resolve --skill <스킬폴더> --ids 1,2 --version N
  python upgrader.py blind    --skill <스킬폴더> --iteration N [--force] [--seed S]
"""

import argparse
import difflib
import hashlib
import json
import os
import random
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

# 한국어 Windows(cp949)에서도 한글이 깨지지 않게 입출력을 UTF-8로 고정한다.
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

DATA_ROOT = Path(os.environ.get("SKILL_UPGRADER_DATA", Path.home() / ".claude" / "skill-upgrader-data"))
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")


def fail(msg: str, code: int = 1):
    print(f"오류: {msg}", file=sys.stderr)
    sys.exit(code)


def resolve_skill(path_str: str) -> Path:
    p = Path(path_str).expanduser()
    if p.name == "SKILL.md":
        p = p.parent
    p = p.resolve()
    if not (p / "SKILL.md").is_file():
        fail(f"SKILL.md가 없는 폴더입니다: {p}")
    return p


def data_dir_for(skill: Path) -> Path:
    """스킬 이름으로 데이터 폴더를 정한다. 같은 이름의 다른 스킬과 겹치면 경로 해시를 붙인다."""
    base = DATA_ROOT / skill.name
    manifest = base / "manifest.json"
    if manifest.exists():
        saved = json.loads(manifest.read_text(encoding="utf-8")).get("source_path")
        if saved and Path(saved).resolve() != skill:
            h = hashlib.sha1(str(skill).lower().encode("utf-8")).hexdigest()[:6]
            base = DATA_ROOT / f"{skill.name}@{h}"
    return base


def load_manifest(skill: Path) -> tuple[Path, dict]:
    d = data_dir_for(skill)
    m = d / "manifest.json"
    if m.exists():
        data = json.loads(m.read_text(encoding="utf-8"))
    else:
        data = {"skill_name": skill.name, "source_path": str(skill), "versions": []}
    return d, data


def save_manifest(d: Path, data: dict):
    d.mkdir(parents=True, exist_ok=True)
    (d / "manifest.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def tree_hash(folder: Path) -> str:
    h = hashlib.sha256()
    for f in sorted(x for x in folder.rglob("*") if x.is_file() and "__pycache__" not in x.parts):
        h.update(str(f.relative_to(folder)).replace("\\", "/").encode("utf-8"))
        h.update(f.read_bytes())
    return h.hexdigest()[:12]


def find_version(data: dict, num: int) -> dict:
    for v in data["versions"]:
        if v["id"] == num:
            return v
    fail(f"버전 {num}을(를) 찾을 수 없습니다. 'versions' 명령으로 목록을 확인하세요.")


def do_backup(skill: Path, label: str, note: str, quiet: bool = False) -> dict:
    d, data = load_manifest(skill)
    current_hash = tree_hash(skill)
    if data["versions"] and data["versions"][-1]["hash"] == current_hash:
        v = data["versions"][-1]
        if not quiet:
            print(f"변경 없음: 현재 상태가 이미 버전 {v['id']}로 백업돼 있습니다.")
            print(json.dumps(v, ensure_ascii=False))
        return v
    num = (data["versions"][-1]["id"] + 1) if data["versions"] else 1
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = d / "versions" / f"v{num:03d}_{stamp}"
    shutil.copytree(skill, dest, ignore=IGNORE)
    v = {
        "id": num,
        "created": datetime.now().isoformat(timespec="seconds"),
        "label": label,
        "note": note,
        "hash": current_hash,
        "path": str(dest),
    }
    data["source_path"] = str(skill)
    data["versions"].append(v)
    save_manifest(d, data)
    if not quiet:
        print(f"백업 완료: 버전 {num} ({label})")
        print(json.dumps(v, ensure_ascii=False))
    return v


def cmd_info(a):
    skill = resolve_skill(a.skill)
    d, data = load_manifest(skill)
    failures = load_failures(d)
    print(json.dumps({
        "skill_path": str(skill),
        "data_dir": str(d),
        "versions": len(data["versions"]),
        "latest_version": data["versions"][-1]["id"] if data["versions"] else None,
        "current_matches_latest": bool(data["versions"]) and data["versions"][-1]["hash"] == tree_hash(skill),
        "open_failures": sum(1 for f in failures if f["status"] == "open"),
        "evals_file": str(d / "evals" / "evals.json"),
        "workspace": str(d / "workspace"),
        "under_plugin_cache": "plugins" in [p.lower() for p in skill.parts],
    }, ensure_ascii=False, indent=2))


def cmd_backup(a):
    do_backup(resolve_skill(a.skill), a.label, a.note)


def cmd_versions(a):
    skill = resolve_skill(a.skill)
    _, data = load_manifest(skill)
    if not data["versions"]:
        print("백업된 버전이 없습니다.")
        return
    cur = tree_hash(skill)
    for v in data["versions"]:
        mark = "  ← 현재 상태와 같음" if v["hash"] == cur else ""
        note = f" — {v['note']}" if v.get("note") else ""
        print(f"v{v['id']}  {v['created']}  [{v['label']}]{note}{mark}")


def read_tree(folder: Path) -> dict:
    out = {}
    for f in sorted(folder.rglob("*")):
        if f.is_file() and "__pycache__" not in f.parts:
            rel = str(f.relative_to(folder)).replace("\\", "/")
            try:
                out[rel] = f.read_text(encoding="utf-8").splitlines(keepends=True)
            except UnicodeDecodeError:
                out[rel] = None  # 바이너리
    return out


def cmd_diff(a):
    skill = resolve_skill(a.skill)
    _, data = load_manifest(skill)
    left_v = find_version(data, a.version)
    left = read_tree(Path(left_v["path"]))
    if a.to:
        right_v = find_version(data, a.to)
        right, rname = read_tree(Path(right_v["path"])), f"v{a.to}"
    else:
        right, rname = read_tree(skill), "현재"
    changed = False
    for rel in sorted(set(left) | set(right)):
        l, r = left.get(rel), right.get(rel)
        if l == r:
            continue
        changed = True
        in_l, in_r = rel in left, rel in right
        if (in_l and l is None) or (in_r and r is None):
            print(f"*** 바이너리 파일 변경: {rel}")
            continue
        if not in_l:
            print(f"+++ 새 파일: {rel}")
            l = []
        if not in_r:
            print(f"--- 삭제된 파일: {rel}")
            r = []
        sys.stdout.writelines(difflib.unified_diff(l, r, f"v{a.version}/{rel}", f"{rname}/{rel}"))
    if not changed:
        print("차이 없음")


def cmd_restore(a):
    skill = resolve_skill(a.skill)
    _, data = load_manifest(skill)
    target = find_version(data, a.version)
    src = Path(target["path"])
    if not (src / "SKILL.md").is_file():
        fail(f"백업 폴더가 손상됐습니다: {src}")
    # 되돌리기 전에 현재 상태를 반드시 먼저 백업한다 (되돌리기도 되돌릴 수 있게).
    before = do_backup(skill, "before-restore", f"v{a.version}로 되돌리기 직전 상태", quiet=True)
    for child in skill.iterdir():
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()
    for child in src.iterdir():
        if child.is_dir():
            shutil.copytree(child, skill / child.name, ignore=IGNORE)
        else:
            shutil.copy2(child, skill / child.name)
    print(f"복원 완료: 버전 {a.version} 상태로 되돌렸습니다. (되돌리기 직전 상태는 버전 {before['id']}에 보관)")


# ---------- 실패 기록 ----------

def load_failures(d: Path) -> list:
    f = d / "failures.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []


def save_failures(d: Path, items: list):
    d.mkdir(parents=True, exist_ok=True)
    (d / "failures.json").write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")


def cmd_failure_add(a):
    skill = resolve_skill(a.skill)
    d, data = load_manifest(skill)
    if not (d / "manifest.json").exists():
        save_manifest(d, data)
    entry = json.loads(Path(a.from_json).read_text(encoding="utf-8"))
    required = ["summary", "request", "expected", "actual"]
    missing = [k for k in required if not str(entry.get(k, "")).strip()]
    if missing:
        fail(f"필수 항목이 비었습니다: {', '.join(missing)}")
    items = load_failures(d)
    entry = {
        "id": (max(x["id"] for x in items) + 1) if items else 1,
        "recorded": datetime.now().isoformat(timespec="seconds"),
        "summary": entry["summary"],
        "request": entry["request"],
        "expected": entry["expected"],
        "actual": entry["actual"],
        "suspected_cause": entry.get("suspected_cause", ""),
        "status": "open",
        "resolved_in_version": None,
    }
    items.append(entry)
    save_failures(d, items)
    open_count = sum(1 for x in items if x["status"] == "open")
    print(f"실패 기록 #{entry['id']} 저장. 미해결 {open_count}건.")


def cmd_failure_list(a):
    skill = resolve_skill(a.skill)
    d, _ = load_manifest(skill)
    items = load_failures(d)
    if a.open:
        items = [x for x in items if x["status"] == "open"]
    print(json.dumps(items, ensure_ascii=False, indent=2) if items else "[]")


def cmd_failure_resolve(a):
    skill = resolve_skill(a.skill)
    d, _ = load_manifest(skill)
    items = load_failures(d)
    ids = {int(x) for x in a.ids.split(",") if x.strip()}
    hit = []
    for x in items:
        if x["id"] in ids:
            x["status"] = "resolved"
            x["resolved_in_version"] = a.version
            hit.append(x["id"])
    save_failures(d, items)
    missing = sorted(ids - set(hit))
    print(f"해결 처리: {sorted(hit)}" + (f" / 없는 번호: {missing}" if missing else ""))


# ---------- 블라인드 비교 준비 ----------

LEAK_HINTS = re.compile(r"skill-upgrader-data|versions[/\\]|원본|새 버전|이전 버전|\b(old|new)\b", re.IGNORECASE)


def scrub_text(text: str, literals: list) -> str:
    for s in literals:
        text = text.replace(s, "<skill>")
    text = re.sub(r"\b(old|new)_skill\b", "skill", text)
    text = re.sub(r"\bv\d{3}(_\d{8}-\d{6})?\b", "vX", text)
    return text


def cmd_blind(a):
    """old_skill/new_skill 결과를 A/B로 무작위로 옮기고 버전 흔적을 지운다. 대응표는 blind 폴더 밖에 둔다."""
    skill = resolve_skill(a.skill)
    d, data = load_manifest(skill)
    ws = d / "workspace" / f"iteration-{a.iteration}"
    if not ws.is_dir():
        fail(f"시험 폴더가 없습니다: {ws}")
    out = ws / "blind"
    if out.exists():
        if not a.force:
            fail(f"이미 있습니다: {out} (다시 만들려면 --force)")
        shutil.rmtree(out)
    paths = [str(skill)] + [v["path"] for v in data["versions"]] + [str(d)]
    literals = []
    for s in paths:
        for form in (s, s.replace("\\", "/"), s.replace("\\", "\\\\")):
            if form not in literals:
                literals.append(form)
    literals.sort(key=len, reverse=True)
    rng = random.Random(a.seed)
    mapping, warnings = {}, []
    tests = sorted(x for x in ws.iterdir() if x.is_dir() and x.name != "blind")
    for test in tests:
        old, new = test / "old_skill", test / "new_skill"
        if not (old.is_dir() and new.is_dir()):
            warnings.append(f"{test.name}: old_skill/new_skill 중 하나가 없어 건너뜀")
            continue
        pair = [("old", old), ("new", new)]
        rng.shuffle(pair)
        mapping[test.name] = {}
        for letter, (which, src) in zip("AB", pair):
            mapping[test.name][letter] = which
            dest = out / test.name / letter
            for f in sorted(src.rglob("*")):
                if not f.is_file():
                    continue
                target = dest / f.relative_to(src)
                target.parent.mkdir(parents=True, exist_ok=True)
                try:
                    text = scrub_text(f.read_text(encoding="utf-8"), literals)
                except UnicodeDecodeError:
                    shutil.copy2(f, target)
                    continue
                target.write_text(text, encoding="utf-8")
                for i, line in enumerate(text.splitlines(), 1):
                    if LEAK_HINTS.search(line):
                        warnings.append(f"{target.relative_to(out)}:{i}: {line.strip()[:120]}")
    if not mapping:
        fail("옮길 시험 결과가 없습니다. <시험 이름>/old_skill, new_skill 폴더가 있어야 합니다.")
    (ws / "blind_map.json").write_text(json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"블라인드 폴더: {out}")
    print(f"대응표: {ws / 'blind_map.json'} (채점이 끝날 때까지 비교 담당에게 주지 않는다)")
    print(f"시험 {len(mapping)}개를 A/B로 옮겼습니다.")
    if warnings:
        print("확인할 줄 (버전이 드러나는 표현이면 손으로 지운다):")
        for w in warnings:
            print("  " + w)


def main():
    ap = argparse.ArgumentParser(description="skill-upgrader 보조 스크립트")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn):
        p = sub.add_parser(name)
        p.add_argument("--skill", required=True, help="대상 스킬 폴더 또는 SKILL.md 경로")
        p.set_defaults(fn=fn)
        return p

    add("info", cmd_info)
    p = add("backup", cmd_backup)
    p.add_argument("--label", default="manual")
    p.add_argument("--note", default="")
    add("versions", cmd_versions)
    p = add("diff", cmd_diff)
    p.add_argument("--version", type=int, required=True)
    p.add_argument("--to", type=int)
    p = add("restore", cmd_restore)
    p.add_argument("--version", type=int, required=True)
    p = add("failure-add", cmd_failure_add)
    p.add_argument("--from-json", required=True, help="summary, request, expected, actual, suspected_cause 를 담은 UTF-8 JSON 파일")
    p = add("failure-list", cmd_failure_list)
    p.add_argument("--open", action="store_true")
    p = add("failure-resolve", cmd_failure_resolve)
    p.add_argument("--ids", required=True)
    p.add_argument("--version", type=int, required=True)
    p = add("blind", cmd_blind)
    p.add_argument("--iteration", type=int, required=True)
    p.add_argument("--force", action="store_true", help="이미 있는 blind 폴더를 지우고 다시 만든다")
    p.add_argument("--seed", type=int, help="A/B 배정을 재현할 때만 쓴다")

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
