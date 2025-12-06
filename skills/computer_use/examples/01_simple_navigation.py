"""
Example 1: Simple Navigation

Demonstrates basic Computer Use actions:
- Taking screenshots
- Clicking elements
- Typing text
- Scrolling

This is a conceptual example showing the pattern.
In production, you would have actual screenshot capture and action execution.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()


def main():
    """Demonstrate simple navigation actions."""

    print("Simple Navigation Example")
    print("=" * 50)
    print()

    # In production, you would initialize like this:
    # from patterns import ComputerUseClient
    # client = ComputerUseClient()

    # Example workflow steps
    workflow = [
        {
            "step": 1,
            "action": "screenshot",
            "description": "Capture initial screen state",
            "code": "screenshot = client.screenshot()",
        },
        {
            "step": 2,
            "action": "click",
            "target": "Settings icon in top right corner",
            "description": "Click on settings",
            "code": "client.click('Settings icon in top right corner')",
        },
        {
            "step": 3,
            "action": "wait",
            "target": "settings menu appears",
            "description": "Wait for menu to open",
            "code": "client.wait_for('settings menu is visible')",
        },
        {
            "step": 4,
            "action": "click",
            "target": "Profile option",
            "description": "Navigate to profile",
            "code": "client.click('Profile option in menu')",
        },
        {
            "step": 5,
            "action": "scroll",
            "direction": "down",
            "description": "Scroll to see more options",
            "code": "client.scroll('down', amount='moderate')",
        },
    ]

    print("Workflow Steps:")
    print("-" * 50)
    for step in workflow:
        print(f"\nStep {step['step']}: {step['description']}")
        print(f"  Action: {step['action']}")
        if 'target' in step:
            print(f"  Target: {step['target']}")
        print(f"  Code: {step['code']}")

    print()
    print("-" * 50)
    print("To run this for real:")
    print("1. Set up screenshot capture for your environment")
    print("2. Set up action execution (mouse/keyboard)")
    print("3. Initialize ComputerUseClient with custom functions")
    print("4. Execute the workflow")


if __name__ == "__main__":
    main()
