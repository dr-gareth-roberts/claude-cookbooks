"""
Verification patterns for reliable Computer Use automation.

The #1 cause of flaky automation is assuming actions succeeded.
These patterns ensure you verify before proceeding.

Key Patterns:
    - verify_action: Check if an action achieved its goal
    - verification_loop: Retry until verified or max attempts
    - StateVerifier: Track state transitions through workflows

Example:
    from patterns import ComputerUseClient, verify_action, verification_loop

    client = ComputerUseClient()

    # Simple verification
    result = verify_action(
        client,
        expected="the form shows 'Thank you for submitting'"
    )

    # Verification loop with retries
    result = verification_loop(
        client,
        action=lambda: client.click("Submit button"),
        expected="confirmation page appears",
        max_retries=3
    )
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Callable

if TYPE_CHECKING:
    from patterns.computer_use_client import ComputerUseClient, Screenshot


@dataclass
class VerificationResult:
    """
    Result of a verification check.

    Attributes:
        success: Whether the expected condition was met
        confidence: Model's confidence in the verification (0-1)
        evidence: Description of what was observed
        screenshot: Screenshot used for verification
        attempts: Number of verification attempts made
        duration: Time spent verifying
    """

    success: bool
    confidence: float = 0.0
    evidence: str = ""
    screenshot: "Screenshot | None" = None
    attempts: int = 1
    duration: float = 0.0


@dataclass
class StateTransition:
    """A state transition in a workflow."""

    from_state: str
    to_state: str
    via_action: str
    verified: bool = False
    timestamp: float = field(default_factory=time.time)


def verify_action(
    client: "ComputerUseClient",
    expected: str,
    timeout: int = 10,
    poll_interval: float = 1.0,
) -> VerificationResult:
    """
    Verify an action succeeded by checking screen state.

    This is the fundamental verification pattern. After any important action,
    use this to confirm it achieved the desired result.

    Args:
        client: The ComputerUseClient instance
        expected: Natural language description of expected state
                 (e.g., "the form shows 'Thank you'",
                  "a dropdown menu is visible",
                  "the page navigated to the dashboard")
        timeout: Maximum seconds to wait for expected state
        poll_interval: Seconds between checks

    Returns:
        VerificationResult with success status, confidence, and evidence

    Example:
        # After clicking submit
        result = verify_action(
            client,
            expected="confirmation message appears with order number"
        )

        if result.success:
            print(f"Verified: {result.evidence}")
        else:
            print(f"Verification failed after {result.attempts} attempts")
            handle_failure(result.screenshot)

    Common Patterns:
        # Verify navigation
        verify_action(client, "the URL shows /dashboard")

        # Verify element appearance
        verify_action(client, "a modal dialog appeared")

        # Verify element disappearance
        verify_action(client, "the loading spinner is no longer visible")

        # Verify content
        verify_action(client, "the table shows 10 rows of data")
    """
    start_time = time.time()
    attempts = 0
    deadline = start_time + timeout
    last_screenshot = None

    while time.time() < deadline:
        attempts += 1

        # Take screenshot
        try:
            screenshot = client.screenshot()
            last_screenshot = screenshot
        except Exception as e:
            return VerificationResult(
                success=False,
                evidence=f"Failed to capture screenshot: {e}",
                attempts=attempts,
                duration=time.time() - start_time,
            )

        # Check condition
        verification = client._verify_condition(expected, screenshot)

        if verification.get("verified", False):
            return VerificationResult(
                success=True,
                confidence=verification.get("confidence", 0.8),
                evidence=verification.get("reason", "Condition verified"),
                screenshot=screenshot,
                attempts=attempts,
                duration=time.time() - start_time,
            )

        # Wait before next attempt
        if time.time() + poll_interval < deadline:
            time.sleep(poll_interval)

    return VerificationResult(
        success=False,
        confidence=0.0,
        evidence=f"Timeout after {timeout}s waiting for: {expected}",
        screenshot=last_screenshot,
        attempts=attempts,
        duration=time.time() - start_time,
    )


def verification_loop(
    client: "ComputerUseClient",
    action: Callable[[], Any],
    expected: str,
    max_retries: int = 3,
    retry_delay: float = 1.0,
    verification_timeout: int = 5,
) -> VerificationResult:
    """
    Execute action and verify, retrying on failure.

    This is the recommended pattern for important actions where you want
    automatic retry on failure. The action is executed, then verified.
    If verification fails, the action is retried.

    Args:
        client: The ComputerUseClient instance
        action: Callable that performs the action (e.g., lambda: client.click("Submit"))
        expected: Expected state after action succeeds
        max_retries: Maximum number of retry attempts
        retry_delay: Seconds to wait between retries
        verification_timeout: Seconds to wait for verification per attempt

    Returns:
        VerificationResult indicating overall success

    Example:
        # Click and verify with retries
        result = verification_loop(
            client,
            action=lambda: client.click("Submit Order button"),
            expected="order confirmation page with order number",
            max_retries=3
        )

        if result.success:
            print("Order submitted successfully!")
        else:
            print(f"Failed after {result.attempts} attempts")
            escalate_to_human(result.screenshot)

    Why Use This Pattern:
        - UI elements can be temporarily obscured
        - Network latency can cause race conditions
        - Animations may delay element visibility
        - Retrying automatically handles transient failures
    """
    start_time = time.time()
    total_attempts = 0
    last_screenshot = None

    for attempt in range(max_retries):
        total_attempts += 1

        # Execute the action
        try:
            action()
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
                continue
            return VerificationResult(
                success=False,
                evidence=f"Action failed: {e}",
                attempts=total_attempts,
                duration=time.time() - start_time,
            )

        # Verify the result
        result = verify_action(
            client,
            expected=expected,
            timeout=verification_timeout,
        )
        last_screenshot = result.screenshot

        if result.success:
            return VerificationResult(
                success=True,
                confidence=result.confidence,
                evidence=result.evidence,
                screenshot=result.screenshot,
                attempts=total_attempts,
                duration=time.time() - start_time,
            )

        # Wait before retry
        if attempt < max_retries - 1:
            time.sleep(retry_delay)

    return VerificationResult(
        success=False,
        confidence=0.0,
        evidence=f"Failed after {max_retries} attempts: {expected}",
        screenshot=last_screenshot,
        attempts=total_attempts,
        duration=time.time() - start_time,
    )


class StateVerifier:
    """
    Track expected state transitions through a workflow.

    Use this for complex workflows where you need to ensure
    the application moves through expected states in order.

    Example:
        verifier = StateVerifier(client)

        # Define expected workflow states
        verifier.expect_state("login page visible")

        # Perform action and verify transition
        client.type_text("user@example.com", target="email field")
        client.type_text("password123", target="password field")
        client.click("Login button")

        verifier.transition_to(
            "dashboard page",
            via="clicking Login button"
        )

        # Check workflow completed successfully
        if verifier.all_transitions_verified():
            print("Login workflow completed!")
        else:
            print(f"Failed at: {verifier.current_state}")
            for failed in verifier.failed_transitions():
                print(f"  - {failed.from_state} -> {failed.to_state}")

    Benefits:
        - Documents expected workflow behavior
        - Catches unexpected state changes
        - Provides clear debugging info on failure
        - Can generate workflow diagrams
    """

    def __init__(
        self,
        client: "ComputerUseClient",
        verification_timeout: int = 10,
    ):
        """
        Initialize the state verifier.

        Args:
            client: ComputerUseClient instance
            verification_timeout: Default timeout for state checks
        """
        self.client = client
        self.verification_timeout = verification_timeout
        self.current_state: str | None = None
        self.transitions: list[StateTransition] = []
        self._expected_state: str | None = None

    def expect_state(self, state: str) -> VerificationResult:
        """
        Assert the current state and verify it.

        Args:
            state: Description of expected current state

        Returns:
            VerificationResult indicating if state matches
        """
        result = verify_action(
            self.client,
            expected=state,
            timeout=self.verification_timeout,
        )

        if result.success:
            self.current_state = state
            self._expected_state = state

        return result

    def transition_to(
        self,
        new_state: str,
        via: str = "action",
    ) -> VerificationResult:
        """
        Verify transition to a new state.

        Args:
            new_state: Description of expected new state
            via: Description of action that caused transition

        Returns:
            VerificationResult indicating if transition succeeded
        """
        from_state = self.current_state or "unknown"

        result = verify_action(
            self.client,
            expected=new_state,
            timeout=self.verification_timeout,
        )

        transition = StateTransition(
            from_state=from_state,
            to_state=new_state,
            via_action=via,
            verified=result.success,
        )
        self.transitions.append(transition)

        if result.success:
            self.current_state = new_state

        return result

    def all_transitions_verified(self) -> bool:
        """Check if all transitions were verified successfully."""
        return all(t.verified for t in self.transitions)

    def failed_transitions(self) -> list[StateTransition]:
        """Get list of failed transitions."""
        return [t for t in self.transitions if not t.verified]

    def successful_transitions(self) -> list[StateTransition]:
        """Get list of successful transitions."""
        return [t for t in self.transitions if t.verified]

    def workflow_summary(self) -> str:
        """Generate a summary of the workflow execution."""
        lines = ["Workflow Summary:", "=" * 40]

        for i, t in enumerate(self.transitions, 1):
            status = "OK" if t.verified else "FAILED"
            lines.append(f"{i}. [{status}] {t.from_state} -> {t.to_state}")
            lines.append(f"   via: {t.via_action}")

        total = len(self.transitions)
        passed = len(self.successful_transitions())
        lines.append("=" * 40)
        lines.append(f"Result: {passed}/{total} transitions verified")

        return "\n".join(lines)

    def reset(self) -> None:
        """Reset the verifier for a new workflow."""
        self.current_state = None
        self.transitions = []
        self._expected_state = None
