"""
Bash Tool
=========

Custom tool for executing bash commands with subprocess.
Security validation is handled by the BeforeToolCallEvent hook in hooks.py.
"""

import subprocess
import os
from pathlib import Path
from typing import Optional

from strands import tool


# Global project directory - set by client.py before agent runs
_project_dir: Optional[Path] = None


def set_project_dir(project_dir: Path) -> None:
    """Set the project directory for command execution."""
    global _project_dir
    _project_dir = project_dir.resolve()


@tool
def bash(command: str, timeout: int = 120) -> str:
    """
    Execute a bash command.

    Security Note: Commands are validated against an allowlist by the
    BeforeToolCallEvent hook before this function is called.

    Args:
        command: The bash command to execute
        timeout: Timeout in seconds (default: 120)

    Returns:
        Command output (stdout + stderr) or error message
    """
    if _project_dir is None:
        return "Error: Project directory not set. Call set_project_dir() first."

    try:
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=str(_project_dir),
            env={**os.environ, "FORCE_COLOR": "0"},  # Disable color codes
        )

        output = ""

        if result.stdout:
            output += result.stdout

        if result.stderr:
            if output:
                output += "\n"
            output += result.stderr

        if not output:
            if result.returncode == 0:
                output = "(command completed successfully with no output)"
            else:
                output = f"(command failed with exit code {result.returncode})"

        # Truncate long output
        max_chars = 30000
        if len(output) > max_chars:
            output = output[:max_chars] + f"\n\n... (output truncated at {max_chars} characters)"

        return output

    except subprocess.TimeoutExpired:
        return f"Error: Command timed out after {timeout} seconds"
    except Exception as e:
        return f"Error executing command: {e}"
