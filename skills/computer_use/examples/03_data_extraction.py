"""
Example 3: Data Extraction

Demonstrates extracting structured data from visual interfaces:
- Navigating to data views
- Configuring filters
- Extracting data as JSON
- Handling pagination

This is a conceptual example showing the pattern.
"""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()


def main():
    """Demonstrate data extraction workflow."""

    print("Data Extraction Example")
    print("=" * 50)
    print()

    # Example extracted data (what you'd get from client.extract())
    example_extracted_data = {
        "dashboard_title": "Sales Dashboard - Q4 2024",
        "date_range": "Oct 1 - Dec 31, 2024",
        "metrics": {
            "total_revenue": "$1,234,567",
            "total_orders": 5432,
            "average_order_value": "$227.15",
            "conversion_rate": "3.2%",
        },
        "top_products": [
            {"name": "Widget Pro", "sales": 1250, "revenue": "$312,500"},
            {"name": "Widget Basic", "sales": 2100, "revenue": "$210,000"},
            {"name": "Widget Plus", "sales": 890, "revenue": "$178,000"},
        ],
        "sales_by_region": {
            "North America": "$567,890",
            "Europe": "$345,678",
            "Asia Pacific": "$234,567",
            "Other": "$86,432",
        },
    }

    # Workflow steps
    workflow = [
        {
            "step": 1,
            "description": "Navigate to dashboard",
            "code": """
client.click("Reports menu")
client.click("Sales Dashboard")
client.wait_for("dashboard has finished loading")
""",
        },
        {
            "step": 2,
            "description": "Configure date range",
            "code": """
client.click("Date Range dropdown")
client.click("Q4 2024 option")
client.wait_for("data has refreshed")
""",
        },
        {
            "step": 3,
            "description": "Extract main metrics",
            "code": """
metrics = client.extract(
    "the main metrics cards showing revenue, orders, AOV, and conversion rate"
)
print(f"Metrics: {metrics.data}")
""",
        },
        {
            "step": 4,
            "description": "Extract table data",
            "code": """
products = client.extract(
    "the top products table with product name, sales count, and revenue"
)
print(f"Top Products: {products.data}")
""",
        },
        {
            "step": 5,
            "description": "Handle pagination if needed",
            "code": """
all_data = []
while True:
    page_data = client.extract("table data on current page")
    all_data.extend(page_data.data)

    # Check for next page
    result = client.click("Next Page button")
    if not result.success:
        break  # No more pages

    client.wait_for("new page data has loaded")
""",
        },
    ]

    print("Workflow Steps:")
    print("-" * 50)
    for step in workflow:
        print(f"\nStep {step['step']}: {step['description']}")
        print("  Code:")
        for line in step['code'].strip().split('\n'):
            print(f"    {line}")

    print()
    print("-" * 50)
    print("Example extracted data:")
    print(json.dumps(example_extracted_data, indent=2))

    print()
    print("Key patterns used:")
    print("  • extract(): Returns structured JSON from visual content")
    print("  • wait_for(): Ensures data is loaded before extraction")
    print("  • Pagination loop: Handles multi-page data")
    print("  • Specific extraction targets: Clear descriptions get better results")


if __name__ == "__main__":
    main()
