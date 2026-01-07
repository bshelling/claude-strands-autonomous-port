"""
Strands Agent Client Configuration
==================================

Functions for creating and configuring the Strands Agent with BedrockModel.
"""

import os
from pathlib import Path

from strands import Agent
from strands.models.bedrock import BedrockModel
from strands.tools.mcp import MCPClient
from strands.tools.mcp.mcp_client import StdioTransport

from tools import (
    read_file,
    write_file,
    edit_file,
    glob_files,
    grep_files,
    bash,
    set_project_dir,
)
from hooks import SecurityHookProvider


# Default model ID for Bedrock Claude
DEFAULT_MODEL_ID = "anthropic.claude-sonnet-4-5-20250929-v1:0"

# System prompt for the agent
SYSTEM_PROMPT = """You are an expert full-stack developer building a production-quality web application.

You have access to the following tools:
- read_file: Read files from the project directory
- write_file: Write content to files
- edit_file: Make precise edits to existing files
- glob_files: Find files matching patterns
- grep_files: Search for patterns in files
- bash: Execute shell commands (limited to safe commands)

When working on tasks:
1. Always read existing files before modifying them
2. Use edit_file for precise changes, write_file for new files
3. Run tests and verify your changes work
4. Commit progress with meaningful commit messages

For bash commands, only the following are allowed:
- File inspection: ls, cat, head, tail, wc, grep
- File operations: cp, mkdir, chmod +x
- Node.js: npm, node
- Git: git
- Process: ps, lsof, sleep, pkill (dev processes only)
- Scripts: ./init.sh"""


def create_mcp_client(command: str, args: list[str]) -> MCPClient:
    """
    Create an MCP client with stdio transport.

    Args:
        command: Command to run (e.g., "npx")
        args: Arguments for the command (e.g., ["puppeteer-mcp-server"])

    Returns:
        Configured MCPClient
    """
    def transport_factory():
        return StdioTransport(command=command, args=args)

    return MCPClient(transport_callable=transport_factory)


def create_agent(
    project_dir: Path,
    model_id: str = DEFAULT_MODEL_ID,
    use_puppeteer: bool = True,
) -> Agent:
    """
    Create a Strands Agent configured for autonomous coding.

    Args:
        project_dir: Directory for the project (tools will be restricted to this)
        model_id: Bedrock model ID to use
        use_puppeteer: Whether to include Puppeteer MCP tools

    Returns:
        Configured Agent

    Security:
        - File operations restricted to project_dir
        - Bash commands validated against allowlist via hooks
        - Note: Unlike Claude SDK, Strands doesn't have OS-level sandbox

    Environment Variables Required:
        - AWS_ACCESS_KEY_ID: AWS access key
        - AWS_SECRET_ACCESS_KEY: AWS secret key
        - AWS_REGION: AWS region (e.g., us-east-1)
    """
    # Validate AWS credentials
    required_vars = ["AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_REGION"]
    missing = [v for v in required_vars if not os.environ.get(v)]
    if missing:
        raise ValueError(
            f"Missing required AWS environment variables: {', '.join(missing)}\n"
            "Set these for Bedrock access:\n"
            "  export AWS_ACCESS_KEY_ID='your-access-key'\n"
            "  export AWS_SECRET_ACCESS_KEY='your-secret-key'\n"
            "  export AWS_REGION='us-east-1'"
        )

    # Ensure project directory exists
    project_dir = Path(project_dir).resolve()
    project_dir.mkdir(parents=True, exist_ok=True)

    # Set project directory for tools (path validation)
    set_project_dir(project_dir)

    print(f"Created agent configuration:")
    print(f"   - Model: {model_id}")
    print(f"   - Project directory: {project_dir}")
    print("   - File operations restricted to project directory")
    print("   - Bash commands restricted to allowlist (see security.py)")
    if use_puppeteer:
        print("   - MCP servers: puppeteer (browser automation)")
    print()

    # Configure model
    model = BedrockModel(
        model_id=model_id,
        max_tokens=8192,
    )

    # Collect tools
    tools = [
        read_file,
        write_file,
        edit_file,
        glob_files,
        grep_files,
        bash,
    ]

    # Add Puppeteer MCP if enabled
    mcp_clients = []
    if use_puppeteer:
        try:
            puppeteer_mcp = create_mcp_client("npx", ["puppeteer-mcp-server"])
            mcp_clients.append(puppeteer_mcp)
        except Exception as e:
            print(f"Warning: Could not create Puppeteer MCP client: {e}")
            print("Browser automation will not be available.")

    # Create agent with security hooks
    agent = Agent(
        model=model,
        tools=tools + mcp_clients,
        system_prompt=SYSTEM_PROMPT,
        hooks=SecurityHookProvider(),
    )

    return agent


def cleanup_mcp_clients(agent: Agent) -> None:
    """
    Clean up MCP clients when done.

    Args:
        agent: The agent to clean up
    """
    try:
        agent.cleanup()
    except Exception as e:
        print(f"Warning: Error during cleanup: {e}")
