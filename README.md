# 🧠 Repo Onboarding Agent — Self-Learning Edition

> A Git-native AI agent that generates ONBOARDING.md for any repo —
> and gets smarter every time it runs.

Built for the **GitAgent Hackathon by Lyzr** using the GitAgent standard,
GitClaw runtime, and **Groq (llama-3.3-70b-versatile)**.

---

## 💡 What Makes This Different

Every other onboarding agent generates a doc and forgets everything.
This one **remembers**.

| Feature | Typical Agent | This Agent |
|---|---|---|
| First run | Generates ONBOARDING.md | Generates ONBOARDING.md ✅ |
| Second run | Regenerates entire file | Reads memory, diffs commits, updates **only changed sections** ✅ |
| No new commits | Regenerates anyway | Exits immediately: "already up to date" ✅ |
| Memory | Resets every run | Persisted in `memory/MEMORY.md`, **committed to git** ✅ |
| ONBOARDING.md | No history | Includes **CHANGELOG table** — every update traceable ✅ |

This directly demonstrates GitClaw's self-improvement loop:
*"memory persists across sessions, successful behavior gets captured into the repo."*

---

## 🔄 How the Self-Learning Loop Works

```
Run 1 (any repo):
  scan-repo → analyze-commits → suggest-tasks
  → Groq generates full ONBOARDING.md (7 sections)
  → memory/MEMORY.md ← snapshot committed to agent repo
  → ONBOARDING.md ← written to target repo

Run 2+ (same repo, new commits):
  read memory → diff-awareness compares HEAD vs last commit
  → only affected sections identified (e.g. "Tech Stack changed")
  → Groq regenerates ONLY those sections
  → preserved sections copied verbatim (no AI cost, no drift)
  → CHANGELOG row appended to ONBOARDING.md
  → memory/MEMORY.md ← updated snapshot committed

Run 2+ (same repo, NO new commits):
  → "✅ Already up to date" — exits immediately
```

---

## 🛠️ Skills (6 total)

| Skill | What it does |
|---|---|
| `scan-repo` | File tree, tech stack, entry point detection |
| `analyze-commits` | Full or incremental commit history analysis |
| `diff-awareness` | Maps changed files → affected ONBOARDING sections |
| `generate-guide` | Full generate (run 1) or surgical partial update (run 2+) |
| `suggest-tasks` | TODOs, FIXMEs, missing tests |
| `update-memory` | Writes back snapshot to `memory/MEMORY.md`, commits it |

---

## 🚀 How to Run

### Prerequisites
```bash
pip install -r requirements.txt

# Get a free Groq API key at https://console.groq.com
export GROQ_API_KEY=your_key_here
```

### Run on any local Git repo
```bash
# First run — full generate
python agent.py /path/to/any/repo

# Second run — partial update (only changed sections)
python agent.py /path/to/any/repo

# Run on itself
python agent.py .
```

### Validate the GitAgent structure
```bash
npx @open-gitagent/gitagent@latest validate
npx @open-gitagent/gitagent@latest info
```

### Run via GitClaw
```bash
npm install gitclaw
gitclaw --dir . "onboard me to this repo"
```

---

## 📁 Structure

```
repo-onboarding-agent/
├── agent.yaml              # Manifest — name, model, skills
├── agent.py                # Main runtime (Groq-powered)
├── SOUL.md                 # Agent identity & values
├── RULES.md                # Hard constraints
├── requirements.txt        # groq, gitpython
├── memory/
│   └── MEMORY.md           # Persisted run snapshots (grows over time)
├── skills/
│   ├── scan-repo/          # Repo structure analysis
│   ├── analyze-commits/    # Git history analysis
│   ├── diff-awareness/     # ★ What changed since last run?
│   ├── generate-guide/     # Full or partial ONBOARDING generation
│   ├── suggest-tasks/      # TODO/FIXME scanner
│   └── update-memory/      # ★ Write-back memory persistence
└── tools/
    ├── git-log.yaml
    ├── read-files.yaml
    └── write-file.yaml
```

---

## Built With
- **GitAgent Standard** (agent.yaml, SOUL.md, RULES.md, skills/, memory/)
- **GitClaw SDK** — runtime that reads the repo as a live agent workspace
- **Groq API** — llama-3.3-70b-versatile (fast, free tier available)
