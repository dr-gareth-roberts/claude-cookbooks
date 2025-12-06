"""
Example 2: Form Filling

Demonstrates how to fill out forms using Computer Use:
- Clicking input fields
- Typing text
- Handling dropdowns
- Form submission with verification

This is a conceptual example showing the pattern.
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()


def main():
    """Demonstrate form filling workflow."""

    print("Form Filling Example")
    print("=" * 50)
    print()

    # Sample data to enter
    form_data = {
        "name": "John Doe",
        "email": "john.doe@example.com",
        "company": "Acme Corp",
        "role": "Developer",
        "message": "Hello, I'm interested in learning more about your product.",
    }

    print("Data to enter:")
    for field, value in form_data.items():
        print(f"  {field}: {value}")
    print()

    # Workflow steps
    workflow = [
        {
            "step": 1,
            "description": "Navigate to contact form",
            "code": """
client.click("Contact Us link")
client.wait_for("contact form is visible")
""",
        },
        {
            "step": 2,
            "description": "Fill name field",
            "code": """
client.type_text(
    text="John Doe",
    target="Name input field",
    clear_first=True
)
""",
        },
        {
            "step": 3,
            "description": "Fill email field",
            "code": """
client.type_text(
    text="john.doe@example.com",
    target="Email input field"
)
""",
        },
        {
            "step": 4,
            "description": "Fill company field",
            "code": """
client.type_text(
    text="Acme Corp",
    target="Company input field"
)
""",
        },
        {
            "step": 5,
            "description": "Select role from dropdown",
            "code": """
client.click("Role dropdown")
client.wait_for("dropdown options are visible")
client.click("Developer option")
""",
        },
        {
            "step": 6,
            "description": "Fill message field",
            "code": """
client.type_text(
    text="Hello, I'm interested in learning more...",
    target="Message text area"
)
""",
        },
        {
            "step": 7,
            "description": "Submit form with verification",
            "code": """
result = client.click(
    target="Submit button",
    verify="success message appears"
)
if result.success:
    print("Form submitted successfully!")
else:
    print(f"Submission failed: {result.error}")
""",
        },
    ]

    print("Workflow Steps:")
    print("-" * 50)
    for step in workflow:
        print(f"\nStep {step['step']}: {step['description']}")
        print(f"  Code:")
        for line in step['code'].strip().split('\n'):
            print(f"    {line}")

    print()
    print("-" * 50)
    print("Key patterns used:")
    print("  • type_text with target: Clicks field first, then types")
    print("  • clear_first: Clears existing text before typing")
    print("  • click with verify: Confirms action succeeded")
    print("  • wait_for: Waits for dynamic content")


if __name__ == "__main__":
    main()
