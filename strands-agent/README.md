# Autonomous Coding Agent (Strands SDK)

A long-running autonomous coding agent built with [Strands Agents SDK](https://strandsagents.com).

This is a port of the Claude Agent SDK demo to Strands Agents SDK v1.21.0, demonstrating how to build production-grade autonomous agents with multi-session state management and defense-in-depth security.

## Features

- **Two-Agent Pattern**: Initializer agent sets up the project, coding agent implements features
- **Multi-Session State**: Uses `feature_list.json` to persist progress across sessions
- **Defense-in-Depth Security**:
  - File operations restricted to project directory
  - Bash commands validated against an allowlist
  - Sensitive commands (pkill, chmod) have additional validation
- **Browser Automation**: Puppeteer MCP integration for visual verification
- **AWS Bedrock**: Uses Amazon Bedrock for Claude model access

## Prerequisites

- Python 3.10+
- AWS account with Bedrock access
- Node.js and npm (for Puppeteer MCP)

## Installation

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Configuration

Set AWS credentials for Bedrock:

```bash
export AWS_ACCESS_KEY_ID='your-access-key'
export AWS_SECRET_ACCESS_KEY='your-secret-key'
export AWS_REGION='us-east-1'
```

## Usage

```bash
# Start a new project
python autonomous_agent_demo.py --project-dir ./my_app

# Continue an existing project
python autonomous_agent_demo.py --project-dir ./my_app

# Limit iterations (for testing)
python autonomous_agent_demo.py --project-dir ./my_app --max-iterations 5

# Use a different model
python autonomous_agent_demo.py --project-dir ./my_app --model anthropic.claude-sonnet-4-5-20250929-v1:0
```

## Project Structure

```
strands-agent/
├── autonomous_agent_demo.py  # Entry point
├── agent.py                  # Core agent loop
├── client.py                 # Agent factory
├── hooks.py                  # Security hooks
├── security.py               # Bash validation
├── progress.py               # Progress tracking
├── prompts.py                # Prompt loading
├── tools/
│   ├── __init__.py
│   ├── file_tools.py         # Read, Write, Edit, Glob, Grep
│   └── bash_tool.py          # Bash with validation
├── prompts/
│   ├── app_spec.txt
│   ├── initializer_prompt.md
│   └── coding_prompt.md
├── requirements.txt
└── README.md
```

## Security Model

### Allowed Bash Commands

The following commands are permitted (see `security.py` for details):

- **File inspection**: ls, cat, head, tail, wc, grep
- **File operations**: cp, mkdir, chmod (only +x)
- **Directory**: pwd
- **Node.js**: npm, node
- **Git**: git
- **Process**: ps, lsof, sleep, pkill (dev processes only)
- **Scripts**: ./init.sh

### Path Restrictions

All file operations are restricted to the project directory. Attempts to access files outside the project directory will fail.

### Security Differences from Claude SDK

The Claude Agent SDK version uses OS-level sandboxing for bash commands. Strands SDK does not provide this feature, so security relies on:

1. Tool-level path validation
2. Bash command allowlist via hooks
3. Additional validation for sensitive commands

## Testing

Run the security tests:

```bash
python test_security.py
```

## How It Works

1. **Session 1 (Initializer)**: Reads the app spec, generates 200 test cases in `feature_list.json`, creates init.sh, initializes git
2. **Session 2+ (Coding)**: Reads `feature_list.json`, finds next failing test, implements the feature, verifies with browser automation, marks test as passing, commits progress
3. **Auto-continue**: After each session completes, the agent automatically starts a new session with fresh context
4. **Progress persistence**: State is maintained through `feature_list.json` and git commits

## License

MIT
