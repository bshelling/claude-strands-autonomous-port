"""
Tools Package
=============

Exports all custom tools for the autonomous coding agent.
"""

from .file_tools import (
    read_file,
    write_file,
    edit_file,
    glob_files,
    grep_files,
    set_project_dir as set_file_tools_project_dir,
)
from .bash_tool import (
    bash,
    set_project_dir as set_bash_project_dir,
)


def set_project_dir(project_dir):
    """Set project directory for all tools."""
    set_file_tools_project_dir(project_dir)
    set_bash_project_dir(project_dir)


__all__ = [
    "read_file",
    "write_file",
    "edit_file",
    "glob_files",
    "grep_files",
    "bash",
    "set_project_dir",
]
