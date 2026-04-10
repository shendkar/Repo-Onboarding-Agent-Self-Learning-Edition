---
name: suggest-tasks
description: "Scans for TODOs, FIXMEs, missing tests to suggest beginner-friendly first tasks"
allowed-tools: Bash Read
---

# Suggest Tasks

## Instructions
1. Run:
   grep -r "TODO\|FIXME\|HACK\|XXX" --include="*.js"
   --include="*.py" --include="*.ts" -n .
   → Finds all inline task markers with line numbers

2. Check if tests/ or __tests__/ folder exists
   - If missing: suggest "Add test coverage for [main module]"

3. Check if CONTRIBUTING.md exists
   - If missing: suggest "Create CONTRIBUTING.md"

4. Cross-reference with bug commits from analyze-commits

5. Output top 3-6 specific actionable tasks:
   - File name + line number where possible
   - Clear description of what needs doing
   - Difficulty: [Easy] or [Medium]
