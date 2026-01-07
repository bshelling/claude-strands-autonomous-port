"""
File Operation Tools
====================

Custom tools for file operations: Read, Write, Edit, Glob, Grep.
These replicate the functionality of Claude Agent SDK built-in tools.
"""

import os
import re
from pathlib import Path
from typing import Optional
from glob import glob as glob_module

from strands import tool


# Global project directory - set by client.py before agent runs
_project_dir: Optional[Path] = None


def set_project_dir(project_dir: Path) -> None:
    """Set the project directory for path validation."""
    global _project_dir
    _project_dir = project_dir.resolve()


def _validate_path(file_path: str) -> Path:
    """
    Validate that a path is within the project directory.

    Args:
        file_path: Path to validate (can be relative or absolute)

    Returns:
        Resolved absolute Path

    Raises:
        ValueError: If path escapes project directory
    """
    if _project_dir is None:
        raise ValueError("Project directory not set. Call set_project_dir() first.")

    # Handle relative paths
    if not os.path.isabs(file_path):
        resolved = (_project_dir / file_path).resolve()
    else:
        resolved = Path(file_path).resolve()

    # Ensure path is within project directory
    try:
        resolved.relative_to(_project_dir)
    except ValueError:
        raise ValueError(
            f"Path '{file_path}' is outside the project directory '{_project_dir}'"
        )

    return resolved


@tool
def read_file(file_path: str, offset: int = 0, limit: int = 2000) -> str:
    """
    Read a file from the filesystem.

    Args:
        file_path: Path to the file to read (relative to project directory)
        offset: Line number to start reading from (0-indexed)
        limit: Maximum number of lines to read

    Returns:
        File contents with line numbers
    """
    try:
        resolved_path = _validate_path(file_path)

        if not resolved_path.exists():
            return f"Error: File not found: {file_path}"

        if resolved_path.is_dir():
            return f"Error: '{file_path}' is a directory, not a file"

        with open(resolved_path, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()

        # Apply offset and limit
        selected_lines = lines[offset:offset + limit]

        # Format with line numbers (1-indexed for display)
        result_lines = []
        for i, line in enumerate(selected_lines, start=offset + 1):
            # Truncate long lines
            if len(line) > 2000:
                line = line[:2000] + "...\n"
            result_lines.append(f"{i:6}\t{line.rstrip()}")

        return "\n".join(result_lines)

    except ValueError as e:
        return f"Error: {e}"
    except Exception as e:
        return f"Error reading file: {e}"


@tool
def write_file(file_path: str, content: str) -> str:
    """
    Write content to a file, creating directories if needed.

    Args:
        file_path: Path to the file to write (relative to project directory)
        content: Content to write to the file

    Returns:
        Success message or error
    """
    try:
        resolved_path = _validate_path(file_path)

        # Create parent directories if needed
        resolved_path.parent.mkdir(parents=True, exist_ok=True)

        with open(resolved_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return f"Successfully wrote {len(content)} characters to {file_path}"

    except ValueError as e:
        return f"Error: {e}"
    except Exception as e:
        return f"Error writing file: {e}"


@tool
def edit_file(file_path: str, old_string: str, new_string: str, replace_all: bool = False) -> str:
    """
    Edit a file by replacing text.

    Args:
        file_path: Path to the file to edit (relative to project directory)
        old_string: Text to find and replace
        new_string: Text to replace with
        replace_all: If True, replace all occurrences; if False, old_string must be unique

    Returns:
        Success message or error
    """
    try:
        resolved_path = _validate_path(file_path)

        if not resolved_path.exists():
            return f"Error: File not found: {file_path}"

        with open(resolved_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check for old_string
        count = content.count(old_string)

        if count == 0:
            return f"Error: '{old_string[:100]}...' not found in {file_path}"

        if count > 1 and not replace_all:
            return (
                f"Error: '{old_string[:50]}...' appears {count} times in {file_path}. "
                "Use replace_all=True to replace all occurrences, or provide more context "
                "to make the string unique."
            )

        # Perform replacement
        if replace_all:
            new_content = content.replace(old_string, new_string)
            replacements = count
        else:
            new_content = content.replace(old_string, new_string, 1)
            replacements = 1

        with open(resolved_path, 'w', encoding='utf-8') as f:
            f.write(new_content)

        return f"Successfully made {replacements} replacement(s) in {file_path}"

    except ValueError as e:
        return f"Error: {e}"
    except Exception as e:
        return f"Error editing file: {e}"


@tool
def glob_files(pattern: str, path: str = ".") -> str:
    """
    Find files matching a glob pattern.

    Args:
        pattern: Glob pattern to match (e.g., "**/*.py", "src/**/*.ts")
        path: Directory to search in (relative to project directory)

    Returns:
        Newline-separated list of matching file paths
    """
    try:
        resolved_path = _validate_path(path)

        if not resolved_path.exists():
            return f"Error: Directory not found: {path}"

        if not resolved_path.is_dir():
            return f"Error: '{path}' is not a directory"

        # Find matching files
        full_pattern = str(resolved_path / pattern)
        matches = glob_module(full_pattern, recursive=True)

        # Convert to relative paths and filter out directories
        relative_matches = []
        for match in matches:
            match_path = Path(match)
            if match_path.is_file():
                try:
                    rel_path = match_path.relative_to(_project_dir)
                    relative_matches.append(str(rel_path))
                except ValueError:
                    pass  # Skip files outside project directory

        # Sort by modification time (newest first)
        relative_matches.sort(
            key=lambda p: Path(_project_dir / p).stat().st_mtime,
            reverse=True
        )

        if not relative_matches:
            return f"No files found matching '{pattern}' in '{path}'"

        return "\n".join(relative_matches)

    except ValueError as e:
        return f"Error: {e}"
    except Exception as e:
        return f"Error searching files: {e}"


@tool
def grep_files(
    pattern: str,
    path: str = ".",
    file_glob: Optional[str] = None,
    context_lines: int = 0,
) -> str:
    """
    Search for a regex pattern in files.

    Args:
        pattern: Regular expression pattern to search for
        path: Directory to search in (relative to project directory)
        file_glob: Optional glob pattern to filter files (e.g., "*.py")
        context_lines: Number of lines to show before and after matches

    Returns:
        Matching lines with file paths and line numbers
    """
    try:
        resolved_path = _validate_path(path)

        if not resolved_path.exists():
            return f"Error: Path not found: {path}"

        # Compile regex
        try:
            regex = re.compile(pattern)
        except re.error as e:
            return f"Error: Invalid regex pattern: {e}"

        results = []

        # Determine files to search
        if resolved_path.is_file():
            files_to_search = [resolved_path]
        else:
            if file_glob:
                files_to_search = list(resolved_path.glob(f"**/{file_glob}"))
            else:
                files_to_search = list(resolved_path.rglob("*"))
            files_to_search = [f for f in files_to_search if f.is_file()]

        for file_path in files_to_search:
            try:
                with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
                    lines = f.readlines()

                for i, line in enumerate(lines):
                    if regex.search(line):
                        rel_path = file_path.relative_to(_project_dir)

                        if context_lines > 0:
                            # Show context
                            start = max(0, i - context_lines)
                            end = min(len(lines), i + context_lines + 1)

                            results.append(f"\n{rel_path}:{i + 1}:")
                            for j in range(start, end):
                                prefix = "--" if j == i else "  "
                                results.append(f"{prefix}{j + 1}: {lines[j].rstrip()}")
                        else:
                            results.append(f"{rel_path}:{i + 1}: {line.rstrip()}")

            except (UnicodeDecodeError, PermissionError):
                continue  # Skip binary or unreadable files

        if not results:
            return f"No matches found for pattern '{pattern}'"

        # Limit output
        if len(results) > 100:
            results = results[:100]
            results.append(f"\n... (truncated, showing first 100 results)")

        return "\n".join(results)

    except ValueError as e:
        return f"Error: {e}"
    except Exception as e:
        return f"Error searching: {e}"
