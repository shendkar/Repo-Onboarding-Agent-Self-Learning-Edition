# repo-onboarding-agent Onboarding Guide

Welcome to the **repo-onboarding-agent** project! This guide will help new developers understand the repository structure and get started quickly.

## Project Overview

**repo-onboarding-agent** is an AI-powered tool that reads any Git repository and generates a complete `ONBOARDING.md` document for new developers. It leverages specialized skills to analyze commits, generate guides, and suggest tasks based on the codebase.

- **Project Type**: Developer Tools / Git-Native Automation
- **Primary Model**: Google Gemini 1.5 Flash
- **Version**: 1.0.0

## Directory Structure

```
repo-onboarding-agent/
├── agent.yaml              # Agent configuration and metadata
├── gitclaw                 # Gitclaw CLI executable
├── README.md               # Project README
├── RULES.md                # Agent behavior rules
├── SOUL.md                 # Agent identity and values
├── memory/
│   └── MEMORY.md           # Agent memory storage
├── skills/                 # Specialized workflow skills
│   ├── analyze-commits/    # Skill: analyze repository commits
│   ├── generate-guide/     # Skill: generate onboarding guides
│   ├── scan-repo/          # Skill: scan repository structure
│   └── suggest-tasks/      # Skill: suggest development tasks
├── tools/                  # Declarative tools
│   ├── git-log.yaml        # Git log tool definition
│   ├── read-files.yaml     # File reading tool definition
│   └── write-file.yaml     # File writing tool definition
└── workspace/              # Output directory for generated artifacts
    └── ONBOARDING.md       # Generated onboarding documentation
```

## Key Components

### Agent Configuration (`agent.yaml`)
The main configuration file that defines:
- Agent metadata (name, version, description)
- Model preferences (Gemini 1.5 Flash)
- Enabled skills
- Runtime settings (timeout: 30000ms)

### Skills
The project includes four core skills for analyzing and documenting repositories:

1. **scan-repo**: Analyze repository structure and files
2. **analyze-commits**: Review git commit history for insights
3. **generate-guide**: Create comprehensive onboarding guides
4. **suggest-tasks**: Recommend tasks for new developers

### Tools
Declarative tools for common operations:
- `git-log.yaml`: Execute git log commands
- `read-files.yaml`: Read and parse repository files
- `write-file.yaml`: Write generated documentation files

### Identity Files
- **SOUL.md**: Defines the agent's purpose and values
- **RULES.md**: Stands for agent behavior and constraints
- **MEMORY.md**: Agent's persistent memory across sessions

## Getting Started

### Prerequisites
- Node.js v20.20.2 or higher
- Git
- Google Gemini API key (`GOOGLE_API_KEY` or `GEMINI_API_KEY` environment variable)

### Environment Setup
Set your Gemini API key:

```bash
# Windows CMD
setx GEMINI_API_KEY "your_api_key_here"

# Windows PowerShell
$env:GEMINI_API_KEY = 'your_api_key_here'

# Linux/macOS
export GEMINI_API_KEY='your_api_key_here'
```

### Running the Agent

**Single-shot mode** (runs and exits):
```bash
cd "C:\Users\DELL\OneDrive\Desktop\TY\repo-onboarding-agent"
gitclaw --agent . "onboard me to this repo"
```

**Interactive mode** (REPL):
```bash
cd "C:\Users\DELL\OneDrive\Desktop\TY\repo-onboarding-agent"
gitclaw --agent .
```

## Common Tasks

### Generate Onboarding for a Repository
```bash
gitclaw --agent . "Please analyze this repository and create a polished ONBOARDING.md for new developers"
```

### Ask About Project Structure
```bash
gitclaw --agent . "What is the main structure of this project?"
```

### List Available Skills
At the interactive prompt, type:
```
/skills
```

### View Agent Memory
At the interactive prompt, type:
```
/memory
```

## Development Workflow

1. **Define Skills**: Add new capabilities by creating skill folders in `skills/`
2. **Configure Tools**: Define tool YAML files in `tools/` for external operations
3. **Test**: Run interactive mode to test skills with sample prompts
4. **Document**: Update `SOUL.md`, `RULES.md` for agent behavior
5. **Deploy**: Use single-shot mode for automation pipelines

## Troubleshooting

### "No API key for provider: google"
Ensure `GOOGLE_API_KEY` or `GEMINI_API_KEY` environment variable is set. Persist it with:
```bash
setx GEMINI_API_KEY "your_key"
```

### "Cannot read properties of undefined (reading 'timeout')"
Ensure `runtime.timeout` is defined in `agent.yaml`:
```yaml
runtime:
  timeout: 30000
```

### Agent exits silently
Run in interactive mode to see detailed output:
```bash
gitclaw --agent .
```

## Resources

- **Framework**: Gitclaw agent framework (git-native, memory-backed)
- **Model**: Google Gemini 1.5 Flash API
- **Git-Based**: Uses git for versioning memory and session tracking

## Next Steps

1. Review `SOUL.md` to understand the agent's identity
2. Check `RULES.md` for behavior constraints
3. Explore individual skill folders to see how capabilities are structured
4. Run a test analysis on this repository itself
5. Extend the agent with custom skills for your use cases

## Support

For issues or questions:
- Check the README.md for additional documentation
- Review skill implementations in `skills/*/SKILL.md`
- Inspect `.gitagent/state.json` for session details

---

Generated for: repo-onboarding-agent v1.0.0  
Last Updated: April 2, 2026


