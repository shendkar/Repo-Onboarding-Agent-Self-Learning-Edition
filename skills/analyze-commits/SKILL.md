---
name: analyze-commits
description: "Analyzes git commit history to find patterns, issues, and important changes"
allowed-tools: Bash
---

# Analyze Commits

## Instructions
1. Run: git log --oneline -30
   → Gets last 30 commits

2. Run: git log --stat -10
   → Sees which files change most frequently

3. Look for:
   - Most frequently changed files (high churn = complex/important)
   - Commits with: fix, bug, hotfix, revert, broken
     → These reveal known problem areas / gotchas
   - Commits with: feat, add, implement
     → These reveal core features

4. Output:
   - Top 5 most changed files
   - List of known issues found in fix/bug commits
   - List of major features added over time
   - Any reverted files (high risk areas)
