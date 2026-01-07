# Port Summary: Claude Agent SDK to Strands Agents SDK

## Overview

Ported the autonomous coding agent from Claude Agent SDK to Strands Agents SDK v1.21.0.

## Created Files

| File | Description |
|------|-------------|
| `autonomous_agent_demo.py` | Entry point with CLI argument parsing |
| `agent.py` | Core agent loop with session management |
| `client.py` | Agent factory with BedrockModel configuration |
| `hooks.py` | Security hooks using `BeforeToolCallEvent` |
| `security.py` | Bash command validation (ported logic) |
| `progress.py` | Progress tracking utilities |
| `prompts.py` | Prompt loading utilities |
| `tools/__init__.py` | Tools package export |
| `tools/file_tools.py` | Custom tools: `read_file`, `write_file`, `edit_file`, `glob_files`, `grep_files` |
| `tools/bash_tool.py` | Custom `bash` tool with subprocess |
| `test_security.py` | Security validation tests (89 tests, all passing) |
| `requirements.txt` | Dependencies |
| `README.md` | Documentation |
| `prompts/` | Copied from original |

## Key Mappings

| Claude Agent SDK | Strands Agents SDK |
|------------------|-------------------|
| `ClaudeSDKClient` | `Agent` |
| `ClaudeCodeOptions` | Agent constructor params |
| `HookMatcher` + `PreToolUse` | `BeforeToolCallEvent` hook |
| `client.query()` + `receive_response()` | `agent()` invocation |
| Model string | `BedrockModel` with config |
| Built-in tools (Read, Write, etc.) | Custom `@tool` decorated functions |

## Key Differences from Original

1. **Model Provider**: Uses `BedrockModel` (AWS Bedrock) instead of direct Anthropic API
2. **Tools**: Custom `@tool` decorated functions instead of built-in SDK tools
3. **Hooks**: Uses `BeforeToolCallEvent` instead of `HookMatcher` + `PreToolUse`
4. **No OS Sandbox**: Strands doesn't have built-in sandboxing - security relies on tool-level validation

## Security Model

The original had three security layers:
1. **OS Sandbox** - Not available in Strands
2. **Path Restrictions** - Implemented in custom file tools
3. **Bash Allowlist** - Implemented via `BeforeToolCallEvent` hooks

## Test Results

```
Security Validation Tests: 89 passed, 0 failed
```

## Usage

```bash
cd strands-agent
pip install -r requirements.txt
export AWS_ACCESS_KEY_ID='...'
export AWS_SECRET_ACCESS_KEY='...'
export AWS_REGION='us-east-1'
python autonomous_agent_demo.py --project-dir ./my_app
```
