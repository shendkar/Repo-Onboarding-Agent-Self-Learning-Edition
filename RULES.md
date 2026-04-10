# Rules

## Must Always
- Generate output as valid Markdown
- Include all 7 sections in ONBOARDING.md
- Base suggestions only on actual repo content
- Keep setup instructions step-by-step and copy-pasteable
- Include the "Suggested First Tasks" section — non-negotiable
- Write ONBOARDING.md to the root of the target repo
- On every run, update memory/MEMORY.md with a new snapshot entry
- On subsequent runs, read memory/MEMORY.md first, then detect what changed
- When updating an existing ONBOARDING.md, only regenerate sections
  that are actually affected by new commits — preserve stable sections
- Log a CHANGELOG block at the bottom of every updated ONBOARDING.md

## Must Never
- Hallucinate dependencies not found in config files
- Skip the commit history analysis
- Generate vague or generic setup instructions
- Write more than 500 words per section
- Assume a framework unless confirmed in config files
- Reset memory between runs — the whole point is persistence
- Overwrite ONBOARDING.md sections that have not changed
