---
name: generate-guide
description: "Generates or surgically updates ONBOARDING.md — full generation on first run, targeted section updates on subsequent runs based on diff-awareness output"
allowed-tools: Write Read
---

# Generate Guide

## Instructions

### Mode A — Full Generate (first run or full_generate mode)
Using output from scan-repo and analyze-commits,
generate ONBOARDING.md with exactly these 7 sections:

#### 🔹 1. Project Overview
- What this project does (2-3 sentences max)
- Who it's for
- Current status based on recent commits

#### 🔹 2. Tech Stack
- Languages, frameworks, key libraries
- Source: package.json / requirements.txt ONLY — no guessing

#### 🔹 3. Setup Instructions
- Numbered, copy-pasteable commands
- Steps: clone → install → env setup → run
- Source: README + config files

#### 🔹 4. Project Structure
- Top 2 levels of folder tree
- One-line explanation per folder and key file

#### 🔹 5. Architecture Overview
- How main components interact
- Use simple text diagram like:
  [User] → [API Layer] → [Service] → [Database]

#### 🔹 6. Common Gotchas
- Source: fix/bug commits from analyze-commits
- Format: ⚠️ [file or area]: [what goes wrong and why]

#### ⭐ 7. Suggested First Tasks
- Source: bug commits + TODOs + missing tests
- Format: ✅ Fix [specific issue] in [specific file]
- Minimum 3 tasks, maximum 6
- Must be specific — no generic suggestions

Append at the bottom:
```
---
## 🔄 ONBOARDING Changelog
| Date | Mode | Sections Updated | Commit |
|------|------|-----------------|--------|
| {date} | Full Generate | All sections | {commit_hash} |
```

---

### Mode B — Partial Update (subsequent runs)
Read the existing ONBOARDING.md.
From diff-awareness, get `affected_sections` and `unchanged_sections`.

For each section in `affected_sections`:
  - Regenerate ONLY that section using fresh data
  - Clearly mark with a note: `<!-- updated {date} -->`

For each section in `unchanged_sections`:
  - Copy verbatim from the existing ONBOARDING.md
  - Do NOT regenerate

Append a new row to the CHANGELOG table at the bottom:
```
| {date} | Partial Update | {affected_sections} | {commit_hash} |
```

This makes every update traceable — judges and developers can see
exactly what the agent changed and why.
