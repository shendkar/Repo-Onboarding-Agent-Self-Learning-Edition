---
name: update-memory
description: "Writes a new memory snapshot to memory/MEMORY.md after each successful run — this is what makes the agent self-learning"
allowed-tools: Write Read
---

# Update Memory

## Purpose
After every successful run, persist what was learned to `memory/MEMORY.md`
in the AGENT repo. This is the write-back loop that makes the agent smarter
over time — exactly what GitClaw's memory system is designed for.

## Instructions

### Step 1 — Read current memory/MEMORY.md
Load the existing file. It contains a log of past run snapshots.

### Step 2 — Build a new snapshot entry
Collect:
- `repo_path`: absolute path of the target repo
- `repo_name`: basename of the repo folder
- `run_date`: today's date (ISO 8601)
- `run_mode`: "full_generate" or "partial_update"
- `commit_hash`: current HEAD SHA of the target repo
- `tech_stack`: detected languages + frameworks (from scan-repo)
- `sections_updated`: which sections were regenerated this run
- `sections_preserved`: which sections were kept unchanged
- `new_gotchas`: any new ⚠️ items found in this run
- `entry_point`: detected main entry file (index.js, main.py, etc.)
- `has_tests`: true/false
- `has_contributing`: true/false
- `commit_count_seen`: total commits analyzed

### Step 3 — Append the snapshot to MEMORY.md
Use this format exactly — one block per run, newest at top:

```
---
## Run: {run_date}
**Repo:** {repo_name} ({repo_path})
**Mode:** {run_mode}
**Commit:** {commit_hash}
**Stack:** {tech_stack}
**Sections updated:** {sections_updated}
**Sections preserved:** {sections_preserved}
**New gotchas found:** {new_gotchas}
**Entry point:** {entry_point}
**Has tests:** {has_tests}
**Has CONTRIBUTING.md:** {has_contributing}
---
```

### Step 4 — Commit the memory update (if running inside gitclaw)
If the gitclaw runtime is active:
  git add memory/MEMORY.md
  git commit -m "chore(memory): update onboarding snapshot for {repo_name} [{run_date}]"

This commit makes the agent's learning visible in git history —
reviewable, diffable, and rollback-able just like any other change.

### Step 5 — Print confirmation
Print: "🧠 Memory updated. Next run on this repo will use partial-update mode."
