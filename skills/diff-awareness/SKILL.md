---
name: diff-awareness
description: "Reads memory to find the last-known commit hash, then diffs what changed since — so only affected ONBOARDING.md sections get regenerated"
allowed-tools: Bash Read
---

# Diff Awareness

## Purpose
This skill gives the agent its self-improvement superpower.
Instead of blindly regenerating the entire ONBOARDING.md every run,
it finds exactly what changed since the last run and targets updates surgically.

## Instructions

### Step 1 — Read last known state from memory
Read `memory/MEMORY.md` in the AGENT repo.
Look for the most recent entry block that matches the target repo path.
Extract:
- `last_commit`: the SHA of the last commit seen
- `last_run_date`: when the agent last ran
- `known_stack`: the tech stack detected last time
- `known_sections`: which sections were stable

If no memory entry exists for this repo → this is a FIRST RUN.
Set mode = "full_generate" and skip to generate-guide.

### Step 2 — Get current HEAD commit
Run: git rev-parse HEAD
Compare to `last_commit`.

If they are identical → repo has not changed since last run.
Print: "✅ No new commits since last run. ONBOARDING.md is up to date."
Exit early.

### Step 3 — Get the diff since last run
Run: git log {last_commit}..HEAD --oneline
→ List of new commits

Run: git diff {last_commit}..HEAD --stat
→ List of files changed

### Step 4 — Classify which ONBOARDING sections are affected
Map changed files to sections:

| Changed file pattern          | Affected section(s)              |
|-------------------------------|----------------------------------|
| package.json / requirements.txt / go.mod | Tech Stack, Setup Instructions |
| README.md                     | Project Overview, Setup Instructions |
| docker-compose / Dockerfile   | Setup Instructions, Architecture |
| src/ app/ lib/ (core code)    | Architecture Overview, Gotchas   |
| Any new fix/bug commits       | Common Gotchas, Suggested Tasks  |
| New folders at root           | Project Structure                |

### Step 5 — Output a change manifest
Return:
- mode: "partial_update" or "full_generate"
- new_commits: list
- affected_sections: list of section names to regenerate
- unchanged_sections: list of section names to preserve as-is
- new_commit_hash: current HEAD SHA (to write back to memory after)
