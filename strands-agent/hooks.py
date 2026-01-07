"""
Security Hooks for Strands Agent
================================

Pre-tool-call hooks that validate bash commands using the security allowlist.
"""

from strands.hooks.registry import HookProvider, HookRegistry
from strands.hooks.events import BeforeToolCallEvent

from security import validate_bash_command


class SecurityHookProvider(HookProvider):
    """
    Hook provider that validates bash commands against the security allowlist.

    This implements defense-in-depth by intercepting tool calls before they execute
    and blocking any bash commands that aren't in the allowlist.
    """

    def register_hooks(self, registry: HookRegistry) -> None:
        """Register the security validation hook."""
        registry.add_callback(BeforeToolCallEvent, self.validate_bash_tool)

    def validate_bash_tool(self, event: BeforeToolCallEvent) -> None:
        """
        Validate bash commands before execution.

        If the command is not allowed, sets cancel_tool=True to prevent execution.
        """
        # Only validate bash tool calls
        tool_name = getattr(event.tool, 'name', '') or getattr(event.tool, '__name__', '')
        if tool_name != "bash":
            return

        # Get the command from tool input
        tool_input = event.tool_input or {}
        command = tool_input.get("command", "")

        if not command:
            return

        # Validate the command
        allowed, reason = validate_bash_command(command)

        if not allowed:
            # Cancel the tool call and provide the reason
            event.cancel_tool = True
            # Store the reason in a custom attribute for the agent to see
            event.cancel_reason = f"BLOCKED: {reason}"
            print(f"\n[SECURITY] Blocked command: {command}")
            print(f"[SECURITY] Reason: {reason}\n")


class PrintingCallbackHandler:
    """
    Callback handler that prints tool usage and results.

    This is separate from the hooks and handles real-time output during agent execution.
    """

    def on_tool_start(self, tool_name: str, tool_input: dict) -> None:
        """Called when a tool starts execution."""
        print(f"\n[Tool: {tool_name}]", flush=True)
        if tool_input:
            input_str = str(tool_input)
            if len(input_str) > 200:
                print(f"   Input: {input_str[:200]}...", flush=True)
            else:
                print(f"   Input: {input_str}", flush=True)

    def on_tool_end(self, tool_name: str, result: str, is_error: bool = False) -> None:
        """Called when a tool finishes execution."""
        if is_error:
            error_str = str(result)[:500]
            print(f"   [Error] {error_str}", flush=True)
        elif "blocked" in str(result).lower():
            print(f"   [BLOCKED] {result}", flush=True)
        else:
            print("   [Done]", flush=True)

    def on_text(self, text: str) -> None:
        """Called when the agent produces text output."""
        print(text, end="", flush=True)
