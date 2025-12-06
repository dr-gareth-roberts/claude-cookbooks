"""
Error recovery patterns for robust Computer Use automation.

Things will go wrong. These patterns help you handle failures gracefully
and build resilient automations that don't break on edge cases.

Key Patterns:
    - with_retry: Retry with exponential backoff
    - with_fallback: Try alternative approaches on failure
    - RecoveryHandler: Configurable error handling strategies

Common Failure Modes:
    - Element not found (UI changed, element not loaded)
    - Element obscured (popup, tooltip, loading overlay)
    - Network timeout (slow page load, API failure)
    - Unexpected state (error message, login prompt, CAPTCHA)
    - Action failed (click didn't register, type was intercepted)

Example:
    from patterns import with_retry, with_fallback, RecoveryHandler

    # Simple retry
    result = with_retry(
        lambda: client.click("Submit button"),
        max_attempts=3
    )

    # Fallback to alternative
    result = with_fallback(
        primary=lambda: client.click("Submit"),
        fallback=lambda: client.click("Send"),  # Alternative label
    )

    # Configurable recovery
    handler = RecoveryHandler()
    handler.on_error("element not found", RecoveryStrategy.RETRY)
    handler.on_error("login required", RecoveryStrategy.ESCALATE)
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, Any, Callable, TypeVar

if TYPE_CHECKING:
    from patterns.computer_use_client import Screenshot

T = TypeVar("T")


class RecoveryStrategy(Enum):
    """
    Strategies for handling failures.

    RETRY: Try the same action again (transient failure)
    FALLBACK: Try an alternative approach
    SKIP: Skip this step and continue (non-critical)
    ABORT: Stop the workflow entirely
    ESCALATE: Ask a human for help
    """

    RETRY = "retry"
    FALLBACK = "fallback"
    SKIP = "skip"
    ABORT = "abort"
    ESCALATE = "escalate"


@dataclass
class FailureContext:
    """
    Context information about a failure.

    Provides details needed to decide how to recover
    and to log/debug the issue.
    """

    action: str
    error: str
    error_type: str = "unknown"
    screenshot: "Screenshot | None" = None
    attempt: int = 1
    max_attempts: int = 3
    timestamp: float = field(default_factory=time.time)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class RecoveryResult:
    """Result of a recovery attempt."""

    success: bool
    strategy_used: RecoveryStrategy
    attempts: int
    final_error: str | None = None
    result: Any = None
    duration: float = 0.0


def with_retry(
    action: Callable[[], T],
    max_attempts: int = 3,
    delay_seconds: float = 1.0,
    backoff: float = 2.0,
    on_retry: Callable[[int, Exception], None] | None = None,
) -> T:
    """
    Retry an action with exponential backoff.

    Use this for actions that might fail due to transient issues
    like network latency, loading spinners, or race conditions.

    Args:
        action: Callable to execute
        max_attempts: Maximum number of attempts
        delay_seconds: Initial delay between retries
        backoff: Multiplier for delay after each failure
        on_retry: Optional callback called before each retry

    Returns:
        Result of the action if successful

    Raises:
        The last exception if all attempts fail

    Example:
        # Simple retry
        result = with_retry(
            lambda: client.click("Submit button"),
            max_attempts=3,
            delay_seconds=1.0
        )

        # With logging
        def log_retry(attempt, error):
            print(f"Attempt {attempt} failed: {error}, retrying...")

        result = with_retry(
            lambda: client.extract("order total"),
            max_attempts=5,
            on_retry=log_retry
        )

    Backoff Pattern:
        - Attempt 1: immediate
        - Attempt 2: wait 1s
        - Attempt 3: wait 2s
        - Attempt 4: wait 4s
        (with backoff=2.0, delay_seconds=1.0)
    """
    last_exception: Exception | None = None
    current_delay = delay_seconds

    for attempt in range(1, max_attempts + 1):
        try:
            return action()
        except Exception as e:
            last_exception = e

            if attempt < max_attempts:
                if on_retry:
                    on_retry(attempt, e)
                time.sleep(current_delay)
                current_delay *= backoff

    raise last_exception  # type: ignore


def with_fallback(
    primary: Callable[[], T],
    fallback: Callable[[], T],
    on_failure: Callable[[Exception], bool] | None = None,
) -> T:
    """
    Try primary action, fall back to alternative on failure.

    Use this when there are multiple ways to achieve the same goal,
    like clicking a button that might have different labels.

    Args:
        primary: Primary action to try first
        fallback: Fallback action if primary fails
        on_failure: Optional function to decide whether to use fallback.
                   Return True to use fallback, False to re-raise.

    Returns:
        Result from whichever action succeeds

    Raises:
        Exception from fallback if both fail

    Example:
        # Different button labels
        result = with_fallback(
            primary=lambda: client.click("Submit"),
            fallback=lambda: client.click("Send"),
        )

        # Different navigation paths
        result = with_fallback(
            primary=lambda: client.click("Settings in top menu"),
            fallback=lambda: client.click("gear icon in sidebar"),
        )

        # With conditional fallback
        def should_fallback(error):
            return "not found" in str(error).lower()

        result = with_fallback(
            primary=lambda: client.click("Export CSV"),
            fallback=lambda: client.click("Download") then client.click("CSV"),
            on_failure=should_fallback
        )
    """
    try:
        return primary()
    except Exception as e:
        if on_failure and not on_failure(e):
            raise
        return fallback()


def with_fallback_chain(
    actions: list[Callable[[], T]],
    on_failure: Callable[[int, Exception], bool] | None = None,
) -> T:
    """
    Try multiple actions in sequence until one succeeds.

    Args:
        actions: List of actions to try in order
        on_failure: Optional callback for each failure

    Returns:
        Result from first successful action

    Raises:
        Last exception if all actions fail

    Example:
        result = with_fallback_chain([
            lambda: client.click("Export to CSV"),
            lambda: client.click("Download CSV"),
            lambda: client.click("Export") and client.click("CSV format"),
        ])
    """
    last_exception: Exception | None = None

    for i, action in enumerate(actions):
        try:
            return action()
        except Exception as e:
            last_exception = e
            if on_failure:
                on_failure(i, e)

    raise last_exception  # type: ignore


class RecoveryHandler:
    """
    Configurable error recovery for workflows.

    Define recovery strategies for different error types,
    then use the handler to wrap your actions.

    Example:
        handler = RecoveryHandler()

        # Configure strategies for different error types
        handler.on_error("element not found", RecoveryStrategy.RETRY)
        handler.on_error("unexpected popup", RecoveryStrategy.FALLBACK)
        handler.on_error("login required", RecoveryStrategy.ESCALATE)
        handler.on_error("captcha detected", RecoveryStrategy.ESCALATE)

        # Set fallback actions
        handler.set_fallback("click", lambda ctx: client.click(ctx.metadata["alt_target"]))

        # Set escalation handler
        handler.set_escalation_handler(notify_human_and_wait)

        # Use the handler
        result = handler.execute(
            lambda: client.click("Submit"),
            action_name="submit form"
        )

    Configuration Options:
        - Default strategy for unknown errors
        - Max retries per strategy
        - Retry delays and backoff
        - Custom fallback actions
        - Human escalation handlers
    """

    def __init__(
        self,
        default_strategy: RecoveryStrategy = RecoveryStrategy.RETRY,
        max_retries: int = 3,
        retry_delay: float = 1.0,
        retry_backoff: float = 2.0,
    ):
        """
        Initialize the recovery handler.

        Args:
            default_strategy: Strategy for unrecognized errors
            max_retries: Default max retries for RETRY strategy
            retry_delay: Initial delay between retries
            retry_backoff: Backoff multiplier for retries
        """
        self.default_strategy = default_strategy
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.retry_backoff = retry_backoff

        # Error pattern -> strategy mapping
        self._error_strategies: dict[str, RecoveryStrategy] = {}

        # Fallback actions by action type
        self._fallback_actions: dict[str, Callable[[FailureContext], Any]] = {}

        # Escalation handler
        self._escalation_handler: Callable[[FailureContext], Any] | None = None

        # Event callbacks
        self._on_retry: list[Callable[[FailureContext], None]] = []
        self._on_failure: list[Callable[[FailureContext], None]] = []
        self._on_recovery: list[Callable[[FailureContext, RecoveryResult], None]] = []

    def on_error(self, pattern: str, strategy: RecoveryStrategy) -> "RecoveryHandler":
        """
        Set recovery strategy for errors matching pattern.

        Args:
            pattern: Substring to match in error message (case-insensitive)
            strategy: Recovery strategy to use

        Returns:
            self for chaining
        """
        self._error_strategies[pattern.lower()] = strategy
        return self

    def set_fallback(
        self,
        action_type: str,
        fallback: Callable[[FailureContext], Any],
    ) -> "RecoveryHandler":
        """
        Set fallback action for an action type.

        Args:
            action_type: Type of action (e.g., "click", "type")
            fallback: Function to call with FailureContext

        Returns:
            self for chaining
        """
        self._fallback_actions[action_type] = fallback
        return self

    def set_escalation_handler(
        self,
        handler: Callable[[FailureContext], Any],
    ) -> "RecoveryHandler":
        """
        Set handler for human escalation.

        Args:
            handler: Function called when escalation is needed.
                    Should pause and wait for human input.

        Returns:
            self for chaining
        """
        self._escalation_handler = handler
        return self

    def add_retry_callback(
        self,
        callback: Callable[[FailureContext], None],
    ) -> "RecoveryHandler":
        """Add callback called before each retry."""
        self._on_retry.append(callback)
        return self

    def add_failure_callback(
        self,
        callback: Callable[[FailureContext], None],
    ) -> "RecoveryHandler":
        """Add callback called on final failure."""
        self._on_failure.append(callback)
        return self

    def execute(
        self,
        action: Callable[[], T],
        action_name: str = "action",
        action_type: str = "unknown",
        metadata: dict[str, Any] | None = None,
    ) -> RecoveryResult:
        """
        Execute action with configured recovery handling.

        Args:
            action: The action to execute
            action_name: Name for logging/debugging
            action_type: Type for fallback lookup
            metadata: Additional context for recovery

        Returns:
            RecoveryResult with outcome details
        """
        start_time = time.time()
        attempts = 0
        current_delay = self.retry_delay

        while attempts < self.max_retries:
            attempts += 1

            try:
                result = action()
                return RecoveryResult(
                    success=True,
                    strategy_used=RecoveryStrategy.RETRY if attempts > 1 else RecoveryStrategy.RETRY,
                    attempts=attempts,
                    result=result,
                    duration=time.time() - start_time,
                )
            except Exception as e:
                error_str = str(e).lower()
                strategy = self._get_strategy(error_str)

                context = FailureContext(
                    action=action_name,
                    error=str(e),
                    error_type=type(e).__name__,
                    attempt=attempts,
                    max_attempts=self.max_retries,
                    metadata=metadata or {},
                )

                # Handle based on strategy
                if strategy == RecoveryStrategy.ABORT:
                    for callback in self._on_failure:
                        callback(context)
                    return RecoveryResult(
                        success=False,
                        strategy_used=RecoveryStrategy.ABORT,
                        attempts=attempts,
                        final_error=str(e),
                        duration=time.time() - start_time,
                    )

                elif strategy == RecoveryStrategy.SKIP:
                    return RecoveryResult(
                        success=True,  # Considered success for workflow
                        strategy_used=RecoveryStrategy.SKIP,
                        attempts=attempts,
                        final_error=str(e),
                        duration=time.time() - start_time,
                    )

                elif strategy == RecoveryStrategy.ESCALATE:
                    if self._escalation_handler:
                        try:
                            result = self._escalation_handler(context)
                            return RecoveryResult(
                                success=True,
                                strategy_used=RecoveryStrategy.ESCALATE,
                                attempts=attempts,
                                result=result,
                                duration=time.time() - start_time,
                            )
                        except Exception as escalation_error:
                            return RecoveryResult(
                                success=False,
                                strategy_used=RecoveryStrategy.ESCALATE,
                                attempts=attempts,
                                final_error=f"Escalation failed: {escalation_error}",
                                duration=time.time() - start_time,
                            )
                    else:
                        return RecoveryResult(
                            success=False,
                            strategy_used=RecoveryStrategy.ESCALATE,
                            attempts=attempts,
                            final_error="Escalation needed but no handler configured",
                            duration=time.time() - start_time,
                        )

                elif strategy == RecoveryStrategy.FALLBACK:
                    fallback = self._fallback_actions.get(action_type)
                    if fallback:
                        try:
                            result = fallback(context)
                            return RecoveryResult(
                                success=True,
                                strategy_used=RecoveryStrategy.FALLBACK,
                                attempts=attempts,
                                result=result,
                                duration=time.time() - start_time,
                            )
                        except Exception:
                            pass  # Fall through to retry

                # Default: RETRY
                for callback in self._on_retry:
                    callback(context)

                if attempts < self.max_retries:
                    time.sleep(current_delay)
                    current_delay *= self.retry_backoff

        # All retries exhausted
        final_context = FailureContext(
            action=action_name,
            error="Max retries exceeded",
            attempt=attempts,
            max_attempts=self.max_retries,
            metadata=metadata or {},
        )
        for callback in self._on_failure:
            callback(final_context)

        return RecoveryResult(
            success=False,
            strategy_used=RecoveryStrategy.RETRY,
            attempts=attempts,
            final_error="Max retries exceeded",
            duration=time.time() - start_time,
        )

    def _get_strategy(self, error_str: str) -> RecoveryStrategy:
        """Determine strategy based on error message."""
        for pattern, strategy in self._error_strategies.items():
            if pattern in error_str:
                return strategy
        return self.default_strategy
