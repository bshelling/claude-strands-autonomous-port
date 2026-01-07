#!/usr/bin/env python3
"""
Autonomous Coding Agent Demo (Strands SDK)
==========================================

A minimal harness demonstrating long-running autonomous coding with Strands Agents.
This script implements the two-agent pattern (initializer + coding agent) and
incorporates all the strategies from the long-running agents guide.

This is a port of the Claude Agent SDK demo to Strands Agents SDK v1.21.0.

Example Usage:
    python autonomous_agent_demo.py --project-dir ./claude_clone_demo
    python autonomous_agent_demo.py --project-dir ./claude_clone_demo --max-iterations 5

Environment Variables:
    AWS_ACCESS_KEY_ID       AWS access key for Bedrock
    AWS_SECRET_ACCESS_KEY   AWS secret key for Bedrock
    AWS_REGION              AWS region (e.g., us-east-1)
"""

import argparse
import asyncio
import os
from pathlib import Path

from agent import run_autonomous_agent


# Configuration - Bedrock model ID
DEFAULT_MODEL = "anthropic.claude-sonnet-4-5-20250929-v1:0"


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Autonomous Coding Agent Demo (Strands SDK) - Long-running agent harness",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start fresh project
  python autonomous_agent_demo.py --project-dir ./claude_clone

  # Use a specific model
  python autonomous_agent_demo.py --project-dir ./claude_clone --model anthropic.claude-sonnet-4-5-20250929-v1:0

  # Limit iterations for testing
  python autonomous_agent_demo.py --project-dir ./claude_clone --max-iterations 5

  # Continue existing project
  python autonomous_agent_demo.py --project-dir ./claude_clone

Environment Variables:
  AWS_ACCESS_KEY_ID       AWS access key for Bedrock
  AWS_SECRET_ACCESS_KEY   AWS secret key for Bedrock
  AWS_REGION              AWS region (e.g., us-east-1)
        """,
    )

    parser.add_argument(
        "--project-dir",
        type=Path,
        default=Path("./autonomous_demo_project"),
        help="Directory for the project (default: generations/autonomous_demo_project). Relative paths automatically placed in generations/ directory.",
    )

    parser.add_argument(
        "--max-iterations",
        type=int,
        default=None,
        help="Maximum number of agent iterations (default: unlimited)",
    )

    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        help=f"Bedrock model ID to use (default: {DEFAULT_MODEL})",
    )

    return parser.parse_args()


def check_aws_credentials() -> bool:
    """Check if AWS credentials are configured."""
    required = ["AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY", "AWS_REGION"]
    missing = [v for v in required if not os.environ.get(v)]

    if missing:
        print("Error: Missing AWS environment variables for Bedrock:")
        for var in missing:
            print(f"  - {var}")
        print("\nSet these for Bedrock access:")
        print("  export AWS_ACCESS_KEY_ID='your-access-key'")
        print("  export AWS_SECRET_ACCESS_KEY='your-secret-key'")
        print("  export AWS_REGION='us-east-1'")
        return False

    return True


def main() -> None:
    """Main entry point."""
    args = parse_args()

    # Check for AWS credentials
    if not check_aws_credentials():
        return

    # Automatically place projects in generations/ directory unless already specified
    project_dir = args.project_dir
    if not str(project_dir).startswith("generations/"):
        # Convert relative paths to be under generations/
        if project_dir.is_absolute():
            # If absolute path, use as-is
            pass
        else:
            # Prepend generations/ to relative paths
            project_dir = Path("generations") / project_dir

    # Run the agent
    try:
        asyncio.run(
            run_autonomous_agent(
                project_dir=project_dir,
                model=args.model,
                max_iterations=args.max_iterations,
            )
        )
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        print("To resume, run the same command again")
    except Exception as e:
        print(f"\nFatal error: {e}")
        raise


if __name__ == "__main__":
    main()
