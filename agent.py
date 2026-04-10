#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════╗
║        Repo Onboarding Agent  v2.0  —  Self-Learning Edition        ║
║        Powered by Groq (llama-3.3-70b-versatile)                    ║
║        GitAgent Hackathon by Lyzr                                   ║
╚══════════════════════════════════════════════════════════════════════╝

What makes this different from every other onboarding agent:
  - Run 1: Full ONBOARDING.md generated, memory snapshot saved
  - Run 2+: Agent reads memory, diffs what changed, regenerates
             ONLY the sections affected by new commits
  - Memory is committed back into the agent repo — versioned,
    diffable, rollback-able. The agent gets smarter over time.
"""

import os
import sys
import re
import subprocess
from datetime import date
from pathlib import Path
from groq import Groq

# ─── Config ───────────────────────────────────────────────────────────────────
GROQ_MODEL  = "llama-3.3-70b-versatile"
MAX_TOKENS  = 4096
AGENT_REPO  = Path(__file__).parent.resolve()
MEMORY_FILE = AGENT_REPO / "memory" / "MEMORY.md"

# ─── Shell helpers ────────────────────────────────────────────────────────────

def run(cmd: str, cwd=None) -> str:
    try:
        r = subprocess.run(cmd, shell=True, cwd=str(cwd or AGENT_REPO),
                           capture_output=True, text=True, timeout=30)
        return r.stdout.strip()
    except Exception as e:
        return f"[error: {e}]"

def read_file(path) -> str:
    try:
        return Path(path).read_text(errors="replace")[:6000]
    except Exception:
        return ""

def find_file(repo, *names) -> str:
    for name in names:
        p = Path(repo) / name
        if p.exists():
            return str(p)
    return ""

# ─── Memory ───────────────────────────────────────────────────────────────────

def load_memory(repo_path: str):
    if not MEMORY_FILE.exists():
        return None
    content = MEMORY_FILE.read_text()
    pattern = re.compile(
        r"## Run: (\S+)\n\*\*Repo:\*\* .+? \(" + re.escape(repo_path) + r"\).*?"
        r"\*\*Commit:\*\* ([a-f0-9]+)",
        re.DOTALL
    )
    matches = list(pattern.finditer(content))
    if not matches:
        return None
    last = matches[-1]
    return {"run_date": last.group(1), "commit_hash": last.group(2)}


def save_memory(repo_path, repo_name, mode, commit_hash, tech_stack,
                sections_updated, sections_preserved,
                new_gotchas, entry_point, has_tests, has_contributing):
    today = date.today().isoformat()
    block = f"""
---
## Run: {today}
**Repo:** {repo_name} ({repo_path})
**Mode:** {mode}
**Commit:** {commit_hash}
**Stack:** {tech_stack}
**Sections updated:** {', '.join(sections_updated)}
**Sections preserved:** {', '.join(sections_preserved)}
**New gotchas found:** {new_gotchas or 'None'}
**Entry point:** {entry_point or 'Unknown'}
**Has tests:** {has_tests}
**Has CONTRIBUTING.md:** {has_contributing}
---
"""
    MEMORY_FILE.parent.mkdir(exist_ok=True)
    existing = MEMORY_FILE.read_text() if MEMORY_FILE.exists() else "# Memory\n"
    MEMORY_FILE.write_text(existing + block)

    run("git add memory/MEMORY.md")
    run(f'git commit -m "chore(memory): update onboarding snapshot for {repo_name} [{today}]"')
    print(f"  🧠 Memory committed — next run uses partial-update mode.")

# ─── Skill: scan-repo ─────────────────────────────────────────────────────────

def skill_scan_repo(repo: str) -> dict:
    print("  📂 [skill: scan-repo] Scanning structure & tech stack...")
    tree = run(
        "find . -maxdepth 2 -not -path '*/.git/*' -not -path '*/node_modules/*' "
        "-not -path '*/__pycache__/*' -not -path '*/.venv/*' | sort",
        cwd=repo
    )
    config_files = {}
    for fname in ["README.md", "package.json", "requirements.txt",
                  "Cargo.toml", "go.mod", "pyproject.toml",
                  ".env.example", ".env.sample",
                  "docker-compose.yml", "Dockerfile"]:
        path = find_file(repo, fname)
        if path:
            config_files[fname] = read_file(path)

    has_tests = (
        Path(repo, "tests").exists() or Path(repo, "__tests__").exists() or
        Path(repo, "test").exists() or
        bool(run("find . -name 'test_*.py' -o -name '*.test.js' | head -1", cwd=repo))
    )
    has_contributing = Path(repo, "CONTRIBUTING.md").exists()
    entry_point = ""
    for ep in ["index.js", "main.py", "app.py", "src/main.py",
               "src/index.js", "main.go", "src/main.rs"]:
        if Path(repo, ep).exists():
            entry_point = ep
            break

    configs_text = "\n\n".join(f"### {k}\n{v}" for k, v in config_files.items())
    return {
        "tree": tree,
        "configs": configs_text,
        "has_tests": has_tests,
        "has_contributing": has_contributing,
        "entry_point": entry_point,
        "raw_text": f"## File Tree\n{tree}\n\n## Key Config Files\n{configs_text}"
    }

# ─── Skill: analyze-commits ───────────────────────────────────────────────────

def skill_analyze_commits(repo: str, since_commit=None) -> str:
    if since_commit:
        print(f"  📜 [skill: analyze-commits] New commits since {since_commit[:7]}...")
        log_short = run(f"git log {since_commit}..HEAD --oneline", cwd=repo)
        log_stat  = run(f"git diff {since_commit}..HEAD --stat", cwd=repo)
    else:
        print("  📜 [skill: analyze-commits] Full commit history...")
        log_short = run("git log --oneline -30", cwd=repo)
        log_stat  = run("git log --stat -10", cwd=repo)

    bug_commits = run(
        "git log --oneline --all | grep -iE 'fix|bug|hotfix|revert|broken' | head -15",
        cwd=repo
    )
    return (
        f"## Commits\n{log_short or 'No commits'}\n\n"
        f"## File Churn\n{log_stat or 'N/A'}\n\n"
        f"## Fix/Bug Commits\n{bug_commits or 'None found'}"
    )

# ─── Skill: diff-awareness ────────────────────────────────────────────────────

def skill_diff_awareness(repo: str, last_commit: str) -> dict:
    print(f"  🔍 [skill: diff-awareness] Diffing HEAD vs {last_commit[:7]}...")
    current_head = run("git rev-parse HEAD", cwd=repo)

    if current_head == last_commit:
        return {"mode": "no_change", "affected": [], "preserved": [],
                "new_commits": "", "head": current_head}

    changed_files = run(f"git diff {last_commit}..HEAD --name-only", cwd=repo)
    new_commits   = run(f"git log {last_commit}..HEAD --oneline", cwd=repo)
    files         = changed_files.splitlines()

    affected = set()
    for f in files:
        fl = f.lower()
        if any(x in fl for x in ["package.json", "requirements.txt",
                                   "go.mod", "cargo.toml", "pyproject.toml"]):
            affected.update(["Tech Stack", "Setup Instructions"])
        if "readme" in fl:
            affected.update(["Project Overview", "Setup Instructions"])
        if any(x in fl for x in ["docker", "compose"]):
            affected.update(["Setup Instructions", "Architecture Overview"])
        if any(fl.startswith(x) for x in ["src/", "app/", "lib/", "core/"]):
            affected.update(["Architecture Overview", "Common Gotchas"])
        if any(x in fl for x in [".env", "config"]):
            affected.update(["Setup Instructions"])

    bug_check = run(
        f"git log {last_commit}..HEAD --oneline | grep -iE 'fix|bug|hotfix|revert'",
        cwd=repo
    )
    if bug_check:
        affected.update(["Common Gotchas", "Suggested First Tasks"])

    new_dirs = run(
        f"git diff {last_commit}..HEAD --name-only | cut -d/ -f1 | sort -u", cwd=repo
    )
    if new_dirs:
        affected.add("Project Structure")

    all_sections = ["Project Overview", "Tech Stack", "Setup Instructions",
                    "Project Structure", "Architecture Overview",
                    "Common Gotchas", "Suggested First Tasks"]
    preserved = [s for s in all_sections if s not in affected]

    return {"mode": "partial_update", "affected": list(affected),
            "preserved": preserved, "new_commits": new_commits, "head": current_head}

# ─── Skill: suggest-tasks ─────────────────────────────────────────────────────

def skill_suggest_tasks(repo: str) -> str:
    print("  🔎 [skill: suggest-tasks] Scanning TODOs/FIXMEs...")
    todos = run(
        "grep -rn --include='*.py' --include='*.js' --include='*.ts' "
        "--include='*.go' --include='*.rs' 'TODO\\|FIXME\\|HACK\\|XXX' . | head -20",
        cwd=repo
    )
    return f"## Inline TODOs/FIXMEs\n{todos or 'None found'}"

# ─── Groq call ────────────────────────────────────────────────────────────────

def call_groq(client: Groq, system: str, user: str) -> str:
    resp = client.chat.completions.create(
        model=GROQ_MODEL, max_tokens=MAX_TOKENS,
        messages=[{"role": "system", "content": system},
                  {"role": "user",   "content": user}]
    )
    return resp.choices[0].message.content.strip()

# ─── Full generate ────────────────────────────────────────────────────────────

def full_generate(client, repo, scan, commits, tasks, commit_hash):
    print("  🤖 Groq generating full ONBOARDING.md (first run)...")
    today = date.today().isoformat()
    system = """You are a senior developer advocate. Write clear, structured,
beginner-friendly onboarding documentation. Rules:
- Valid Markdown only. Include ALL 7 sections.
- Base content strictly on data provided — never hallucinate.
- Numbered copy-pasteable setup steps. Max 500 words per section."""

    user = f"""Generate a complete ONBOARDING.md with exactly these 7 sections:

1. **Project Overview** — 2-3 sentences, who it's for, current status
2. **Tech Stack** — from config files only
3. **Setup Instructions** — numbered copy-pasteable steps
4. **Project Structure** — top 2-level folder tree with descriptions
5. **Architecture Overview** — text diagram of component interactions
6. **Common Gotchas** — from fix/bug commits. Format: ⚠️ [area]: [issue]
7. **⭐ Suggested First Tasks** — 3-6 specific tasks. Format: ✅ Fix [issue] in [file]

After section 7, append this CHANGELOG block verbatim:

---
## 🔄 ONBOARDING Changelog
| Date | Mode | Sections Updated | Commit |
|------|------|-----------------|--------|
| {today} | Full Generate | All sections | `{commit_hash[:7]}` |

---

REPO SCAN:
{scan['raw_text']}

COMMIT ANALYSIS:
{commits}

TASKS DATA:
{tasks}

Generate the complete ONBOARDING.md now:"""

    return call_groq(client, system, user)

# ─── Partial update ───────────────────────────────────────────────────────────

def partial_update(client, repo, diff_result, scan, commits, tasks,
                   existing_onboarding, commit_hash):
    affected  = diff_result["affected"]
    preserved = diff_result["preserved"]
    today     = date.today().isoformat()

    print(f"  🤖 Groq doing partial update...")
    print(f"     Regenerating : {affected}")
    print(f"     Preserving   : {preserved}")

    if not affected:
        return existing_onboarding

    system = """You are a senior developer advocate updating an existing ONBOARDING.md.
Rules:
- ONLY regenerate sections listed in SECTIONS TO UPDATE
- Copy all other sections VERBATIM from the existing file
- Add <!-- updated {date} --> comment after each regenerated section header
- Append a new row to the CHANGELOG table — preserve all existing rows
- Return the complete file — all 7 sections + CHANGELOG"""

    user = f"""Update the ONBOARDING.md below.

SECTIONS TO UPDATE (regenerate): {', '.join(affected)}
SECTIONS TO PRESERVE (copy exactly): {', '.join(preserved)}
TODAY: {today}
NEW COMMIT: {commit_hash[:7]}

NEW COMMITS SINCE LAST RUN:
{diff_result['new_commits']}

FRESH REPO DATA:
{scan['raw_text']}

FRESH COMMIT ANALYSIS:
{commits}

FRESH TASKS DATA:
{tasks}

EXISTING ONBOARDING.MD:
{existing_onboarding}

Return the complete updated ONBOARDING.md now:"""

    return call_groq(client, system, user)

# ─── Main ─────────────────────────────────────────────────────────────────────

def run_agent(repo_path: str):
    repo      = str(Path(repo_path).resolve())
    repo_name = Path(repo).name

    print(f"""
╔══════════════════════════════════════════════════════════════════════╗
║  🤖 Repo Onboarding Agent  v2.0  (Self-Learning)                    ║
║  Model  : Groq / {GROQ_MODEL:<40} ║
║  Target : {repo_name:<58} ║
╚══════════════════════════════════════════════════════════════════════╝""")

    if not Path(repo, ".git").exists():
        print("❌ Not a Git repository.")
        sys.exit(1)

    api_key = os.environ.get("GROQ_API_KEY")
    if not api_key:
        print("❌ GROQ_API_KEY not set.\n"
              "   Get a free key → https://console.groq.com\n"
              "   Then run: export GROQ_API_KEY=your_key_here")
        sys.exit(1)

    client = Groq(api_key=api_key)

    # ── Phase 1: Memory check ──────────────────────────────────────────────────
    print("\n─── Phase 1: Memory Check ────────────────────────────────────────────")
    memory       = load_memory(repo)
    current_head = run("git rev-parse HEAD", cwd=repo)

    if memory:
        print(f"  📖 Prior run found: {memory['run_date']} | commit {memory['commit_hash'][:7]}")
        diff_result = skill_diff_awareness(repo, memory["commit_hash"])
        if diff_result["mode"] == "no_change":
            print(f"\n✅ No new commits since last run. ONBOARDING.md is already up to date.")
            print(f"   Last run : {memory['run_date']} | Commit : {memory['commit_hash'][:7]}\n")
            sys.exit(0)
        mode = "partial_update"
    else:
        print("  🆕 No prior memory — FIRST RUN (full generate)")
        diff_result = {"mode": "full_generate", "affected": [], "preserved": [],
                       "new_commits": "", "head": current_head}
        mode = "full_generate"

    # ── Phase 2: Data collection ───────────────────────────────────────────────
    print("\n─── Phase 2: Data Collection ─────────────────────────────────────────")
    scan    = skill_scan_repo(repo)
    since   = memory["commit_hash"] if memory else None
    commits = skill_analyze_commits(repo, since_commit=since)
    tasks   = skill_suggest_tasks(repo)

    # ── Phase 3: AI generation ─────────────────────────────────────────────────
    print("\n─── Phase 3: AI Generation (Groq) ────────────────────────────────────")
    onboarding_path = Path(repo) / "ONBOARDING.md"

    if mode == "full_generate":
        content = full_generate(client, repo, scan, commits, tasks, current_head)
        sections_updated  = ["All sections"]
        sections_preserved = []
    else:
        existing = read_file(onboarding_path) if onboarding_path.exists() else ""
        content  = partial_update(client, repo, diff_result, scan, commits,
                                  tasks, existing, current_head)
        sections_updated  = diff_result["affected"]
        sections_preserved = diff_result["preserved"]

    # ── Phase 4: Write output ──────────────────────────────────────────────────
    print("\n─── Phase 4: Writing Output ──────────────────────────────────────────")
    onboarding_path.write_text(content,encoding="utf-8")
    print(f"  ✅ ONBOARDING.md → {onboarding_path}")
    print(f"     {len(content):,} chars | ~{len(content.split()):,} words")

    # ── Phase 5: Update memory ─────────────────────────────────────────────────
    print("\n─── Phase 5: Memory Update ───────────────────────────────────────────")
    tech_map = {"package.json": "Node.js", "requirements.txt": "Python",
                "pyproject.toml": "Python", "go.mod": "Go", "Cargo.toml": "Rust"}
    tech_stack = next(
        (v for k, v in tech_map.items() if k in scan["configs"]), "Unknown"
    )
    save_memory(
        repo_path=repo, repo_name=repo_name, mode=mode,
        commit_hash=current_head, tech_stack=tech_stack,
        sections_updated=sections_updated,
        sections_preserved=sections_preserved,
        new_gotchas="see ONBOARDING.md",
        entry_point=scan["entry_point"],
        has_tests=scan["has_tests"],
        has_contributing=scan["has_contributing"],
    )

    # ── Summary ────────────────────────────────────────────────────────────────
    print("\n" + "═" * 70)
    print(f"  Mode    : {'🆕 Full Generate' if mode == 'full_generate' else '🔄 Partial Update'}")
    print(f"  Updated : {', '.join(sections_updated)}")
    if sections_preserved:
        print(f"  Kept    : {', '.join(sections_preserved)}")
    print(f"  Commit  : {current_head[:7]}")
    print(f"  Output  : {onboarding_path}")
    print("═" * 70 + "\n")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:   python agent.py /path/to/target/repo")
        print("Example: python agent.py ~/my-project")
        print()
        print("💡 Run it twice on the same repo to see the self-learning loop.")
        sys.exit(1)
    run_agent(sys.argv[1])
