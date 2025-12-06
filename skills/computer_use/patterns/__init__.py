"""
Computer Use Patterns - Reusable modules for reliable automation.

This package provides high-level abstractions for common Computer Use patterns:

- ComputerUseClient: Simplified client with built-in verification
- Verification: Patterns for confirming actions succeeded
- Error Recovery: Retry, fallback, and graceful degradation
- Wait Strategies: Handling async UIs and loading states
- Human Escalation: When to ask for help

Example:
    from patterns import ComputerUseClient

    client = ComputerUseClient()
    result = client.click("Submit button", verify="confirmation message appears")
"""

from patterns.computer_use_client import ComputerUseClient, ActionResult, Screenshot
from patterns.verification import (
    verify_action,
    verification_loop,
    VerificationResult,
    StateVerifier,
)
from patterns.error_recovery import (
    RecoveryStrategy,
    FailureContext,
    with_retry,
    with_fallback,
    RecoveryHandler,
)
from patterns.wait_strategies import (
    wait_for_element,
    wait_for_state,
    wait_for_change,
    LoadingHandler,
)
from patterns.human_escalation import (
    EscalationLevel,
    EscalationRequest,
    HumanEscalationHandler,
)

__all__ = [
    # Client
    "ComputerUseClient",
    "ActionResult",
    "Screenshot",
    # Verification
    "verify_action",
    "verification_loop",
    "VerificationResult",
    "StateVerifier",
    # Error Recovery
    "RecoveryStrategy",
    "FailureContext",
    "with_retry",
    "with_fallback",
    "RecoveryHandler",
    # Wait Strategies
    "wait_for_element",
    "wait_for_state",
    "wait_for_change",
    "LoadingHandler",
    # Human Escalation
    "EscalationLevel",
    "EscalationRequest",
    "HumanEscalationHandler",
]
