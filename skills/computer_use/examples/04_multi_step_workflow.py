"""
Example 4: Multi-Step Workflow with Error Handling

Demonstrates a complete workflow with:
- Multiple sequential steps
- Verification at each step
- Error recovery with retries
- Human escalation for edge cases
- Logging and monitoring

This is a conceptual example showing the pattern.
"""

import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv

load_dotenv()


@dataclass
class WorkflowLog:
    """Log entry for a workflow step."""
    timestamp: str
    step: str
    action: str
    result: str
    duration_ms: int
    screenshot_path: str = ""


def main():
    """Demonstrate a complete multi-step workflow."""

    print("Multi-Step Workflow Example")
    print("=" * 50)
    print()
    print("Scenario: Sync new orders from Shopify to legacy inventory system")
    print()

    # Simulated workflow execution
    workflow_logs: list[dict[str, Any]] = []

    steps = [
        {
            "name": "login_source",
            "description": "Log into Shopify admin",
            "actions": [
                "navigate to shopify.com/admin",
                "enter email and password",
                "click Login button",
                "verify dashboard appears",
            ],
            "success_rate": 0.99,
            "avg_duration_ms": 3500,
        },
        {
            "name": "fetch_orders",
            "description": "Get new orders from Shopify",
            "actions": [
                "click Orders menu",
                "filter by 'Unfulfilled'",
                "extract order list with details",
            ],
            "success_rate": 0.98,
            "avg_duration_ms": 2800,
        },
        {
            "name": "login_target",
            "description": "Log into legacy inventory system",
            "actions": [
                "open new tab",
                "navigate to legacy system URL",
                "enter credentials",
                "verify main menu visible",
            ],
            "success_rate": 0.95,
            "avg_duration_ms": 5200,
        },
        {
            "name": "enter_orders",
            "description": "Enter each order into legacy system",
            "actions": [
                "click New Order",
                "fill customer details",
                "add line items",
                "verify totals match",
                "submit order",
                "capture confirmation number",
            ],
            "success_rate": 0.92,
            "avg_duration_ms": 8500,
        },
        {
            "name": "mark_processed",
            "description": "Mark orders as processed in Shopify",
            "actions": [
                "switch to Shopify tab",
                "update order status",
                "add internal note with legacy order ID",
            ],
            "success_rate": 0.97,
            "avg_duration_ms": 2100,
        },
    ]

    print("Workflow Steps:")
    print("-" * 50)
    for i, step in enumerate(steps, 1):
        print(f"\n{i}. {step['description']} ({step['name']})")
        print(f"   Success rate: {step['success_rate']*100:.0f}%")
        print(f"   Avg duration: {step['avg_duration_ms']}ms")
        print("   Actions:")
        for action in step['actions']:
            print(f"     - {action}")

    print()
    print("=" * 50)
    print("Implementation Pattern:")
    print("=" * 50)

    implementation = '''
from patterns import (
    ComputerUseClient,
    LoadingHandler,
    RecoveryHandler,
    RecoveryStrategy,
    HumanEscalationHandler,
    EscalationLevel,
)

def sync_orders():
    """Sync orders from Shopify to legacy system."""

    # Initialize client with helpers
    client = ComputerUseClient()
    loading = LoadingHandler(client)
    loading.register_spinner("loading indicator")
    loading.register_overlay("gray overlay")

    # Configure error recovery
    recovery = RecoveryHandler(max_retries=3)
    recovery.on_error("element not found", RecoveryStrategy.RETRY)
    recovery.on_error("session expired", RecoveryStrategy.ESCALATE)

    # Configure human escalation
    escalation = HumanEscalationHandler(
        notify_func=send_slack_alert,
        default_timeout=300,
    )

    try:
        # Step 1: Login to Shopify
        with loading.wait_for_ready():
            client.click("Shopify admin login")

        result = recovery.execute(
            lambda: login_to_shopify(client),
            action_name="shopify_login"
        )
        if not result.success:
            escalation.escalate(
                EscalationLevel.BLOCKING,
                "Failed to login to Shopify"
            )
            return

        # Step 2: Fetch orders
        orders = client.extract("unfulfilled orders list")

        # Step 3: Login to legacy system
        client.click("open new browser tab")
        # ... continue with workflow

        # Step 4: For each order
        for order in orders.data:
            result = recovery.execute(
                lambda: enter_order(client, order),
                action_name=f"enter_order_{order['id']}"
            )

            if not result.success:
                # Log failure, continue with next order
                log_failure(order, result.final_error)
                continue

            # Mark as processed
            mark_order_processed(client, order)

        # Generate summary
        return generate_sync_report()

    except Exception as e:
        escalation.escalate(
            EscalationLevel.CRITICAL,
            f"Workflow failed: {e}",
            screenshot=client.screenshot()
        )
        raise
'''

    print(implementation)

    print()
    print("=" * 50)
    print("Key patterns demonstrated:")
    print("  • LoadingHandler: Automatic wait for page loads")
    print("  • RecoveryHandler: Configurable retry strategies")
    print("  • HumanEscalationHandler: Alert humans when needed")
    print("  • Logging: Track every action for debugging")
    print("  • Error isolation: One order failure doesn't stop all")
    print()
    print("Expected outcomes:")
    print("  • 95%+ orders processed automatically")
    print("  • ~5% require human intervention")
    print("  • Complete audit trail for compliance")
    print("  • 10x faster than manual processing")


if __name__ == "__main__":
    main()
