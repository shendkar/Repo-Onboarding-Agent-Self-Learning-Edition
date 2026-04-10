---
name: scan-repo
description: "Scans repository structure, reads key files, detects tech stack"
allowed-tools: Bash Read
---

# Scan Repo

## Instructions
1. Run this to get full file tree:
   find . -type f -not -path '*/node_modules/*' -not -path '*/.git/*'

2. Read these files if they exist:
   - README.md
   - package.json OR requirements.txt OR Cargo.toml OR go.mod
   - .env.example OR .env.sample
   - docker-compose.yml OR Dockerfile
   - Any config.* file at root level

3. Identify:
   - Primary language (from file extensions + config files)
   - Framework (from dependencies)
   - Entry point (index.js, main.py, app.py, src/main.*)
   - Purpose of top-level folders (src/, tests/, docs/, etc.)

4. Output structured summary:
   - File tree (max 2 levels deep)
   - Tech stack list
   - Key files with one-line descriptions
