"""
Human escalation patterns for handling edge cases.

Sometimes the best automation knows when to ask for help.
These patterns help you build human-in-the-loop workflows
that gracefully handle situations automation can't solve.

Key Patterns:
    - EscalationRequest: Structured request for human help
    - HumanEscalationHandler: Configurable escalation management
    - Checkpoint logging for audit trails

Common Escalation Scenarios:
    - CAPTCHA challenges
    - Multi-factor authentication prompts
    - Unexpected error dialogs
    - Ambiguous UI states
    - Decisions requiring human judgment

Example:
    from patterns import HumanEscalationHandler, EscalationLevel

    # Setup handler with notification
    handler = HumanEscalationHandler(
        notify_func=send_slack_message,
        response_func=wait_for_slack_response,
    )

    # In your workflow
    if captcha_detected:
        response = handler.escalate(
            level=EscalationLevel.BLOCKING,
            situation="CAPTCHA detected on login page",
            options=["solved", "skip", "abort"]
        )
        if response == "solved":
            continue_workflow()
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, Any, Callable

if TYPE_CHECKING:
    from patterns.computer_use_client import Screenshot


class EscalationLevel(Enum):
    """
    Severity levels for escalation requests.

    INFO: FYI notification, automation continues
    WARNING: Unusual situation, human should be aware
    BLOCKING: Cannot proceed without human input
    CRITICAL: Urgent issue requiring immediate attention
    """

    INFO = "info"
    WARNING = "warning"
    BLOCKING = "blocking"
    CRITICAL = "critical"


@dataclass
class EscalationRequest:
    """
    A structured request for human intervention.

    Contains all context needed for a human to understand
    and respond to the situation.
    """

    level: EscalationLevel
    situation: str
    screenshot: "Screenshot | None" = None
    options: list[str] = field(default_factory=list)
    context: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    workflow_id: str = ""
    step_name: str = ""


@dataclass
class EscalationResponse:
    """Response from human to an escalation request."""

    action: str
    message: str = ""
    data: dict[str, Any] = field(default_factory=dict)
    responder: str = ""
    response_time: float = 0.0


@dataclass
class Checkpoint:
    """A logged checkpoint in the workflow."""

    description: str
    screenshot: "Screenshot | None" = None
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: dict[str, Any] = field(default_factory=dict)


class HumanEscalationHandler:
    """
    Handle situations requiring human intervention.

    Configure how to notify humans and wait for responses,
    then use the handler when automation gets stuck.

    Example:
        # Simple console-based handler
        handler = HumanEscalationHandler()

        # Slack-based handler
        handler = HumanEscalationHandler(
            notify_func=lambda req: slack.post_message(
                channel="#automation-alerts",
                text=f"{req.level.value.upper()}: {req.situation}",
                attachments=[{"image_url": save_screenshot(req.screenshot)}]
            ),
            response_func=lambda: slack.wait_for_reaction(timeout=300),
        )

        # In workflow
        try:
            client.click("Login button")
        except CaptchaError:
            response = handler.escalate(
                level=EscalationLevel.BLOCKING,
                situation="CAPTCHA challenge detected",
                options=["solved", "skip", "abort"]
            )
            if response.action == "abort":
                raise WorkflowAborted()

    Integration Options:
        - Slack/Teams notifications
        - Email alerts
        - SMS for critical issues
        - Web dashboard with response buttons
        - Console input for testing
    """

    def __init__(
        self,
        notify_func: Callable[[EscalationRequest], None] | None = None,
        response_func: Callable[[], str] | None = None,
        default_timeout: int = 300,
        auto_abort_on_timeout: bool = False,
    ):
        """
        Initialize the escalation handler.

        Args:
            notify_func: Function to notify human of escalation.
                        Receives EscalationRequest, returns None.
            response_func: Function to wait for and get human response.
                          Returns the action string.
            default_timeout: Default seconds to wait for response
            auto_abort_on_timeout: If True, abort on timeout. Otherwise raise.
        """
        self._notify_func = notify_func or self._default_notify
        self._response_func = response_func or self._default_response
        self.default_timeout = default_timeout
        self.auto_abort_on_timeout = auto_abort_on_timeout

        # Track escalations and checkpoints
        self._escalation_history: list[tuple[EscalationRequest, EscalationResponse | None]] = []
        self._checkpoints: list[Checkpoint] = []

        # Callbacks
        self._on_escalation: list[Callable[[EscalationRequest], None]] = []
        self._on_response: list[Callable[[EscalationRequest, EscalationResponse], None]] = []

    def escalate(
        self,
        level: EscalationLevel,
        situation: str,
        screenshot: "Screenshot | None" = None,
        options: list[str] | None = None,
        context: dict[str, Any] | None = None,
        timeout: int | None = None,
        workflow_id: str = "",
        step_name: str = "",
    ) -> EscalationResponse:
        """
        Request human intervention and wait for response.

        Args:
            level: Severity level of the escalation
            situation: Clear description of what happened
            screenshot: Current screen state (highly recommended)
            options: List of valid response actions
            context: Additional context for the human
            timeout: Seconds to wait (None for default, 0 for no wait)
            workflow_id: Identifier for the workflow
            step_name: Name of the current step

        Returns:
            EscalationResponse with human's decision

        Raises:
            TimeoutError: If no response within timeout and auto_abort_on_timeout=False

        Example:
            response = handler.escalate(
                level=EscalationLevel.BLOCKING,
                situation="Unexpected error dialog appeared",
                screenshot=client.screenshot(),
                options=["dismiss", "retry", "abort"],
                context={"error_text": "Connection failed"}
            )

            if response.action == "dismiss":
                client.click("OK button")
            elif response.action == "retry":
                retry_last_action()
            elif response.action == "abort":
                raise WorkflowAborted()
        """
        request = EscalationRequest(
            level=level,
            situation=situation,
            screenshot=screenshot,
            options=options or ["continue", "abort"],
            context=context or {},
            workflow_id=workflow_id,
            step_name=step_name,
        )

        # Notify callbacks
        for callback in self._on_escalation:
            callback(request)

        # Send notification
        start_time = time.time()
        self._notify_func(request)

        # Handle based on level
        if level == EscalationLevel.INFO:
            # INFO doesn't wait for response
            response = EscalationResponse(
                action="acknowledged",
                response_time=0,
            )
        else:
            # Wait for response
            timeout = timeout if timeout is not None else self.default_timeout

            if timeout > 0:
                try:
                    action = self._response_func()
                    response = EscalationResponse(
                        action=action,
                        response_time=time.time() - start_time,
                    )
                except TimeoutError:
                    if self.auto_abort_on_timeout:
                        response = EscalationResponse(
                            action="abort",
                            message="Timeout - auto abort",
                            response_time=timeout,
                        )
                    else:
                        raise
            else:
                response = EscalationResponse(
                    action="no_wait",
                    response_time=0,
                )

        # Record history
        self._escalation_history.append((request, response))

        # Notify response callbacks
        for callback in self._on_response:
            callback(request, response)

        return response

    def checkpoint(
        self,
        description: str,
        screenshot: "Screenshot | None" = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        """
        Log a checkpoint for human review (non-blocking).

        Checkpoints create an audit trail of the automation's progress.
        Useful for debugging and compliance.

        Args:
            description: What the automation just completed
            screenshot: Current screen state
            metadata: Additional data to log

        Example:
            handler.checkpoint("Logged into the system")
            handler.checkpoint(
                "Submitted form",
                screenshot=client.screenshot(),
                metadata={"form_data": form_values}
            )
        """
        checkpoint = Checkpoint(
            description=description,
            screenshot=screenshot,
            metadata=metadata or {},
        )
        self._checkpoints.append(checkpoint)

        # Optionally notify (INFO level)
        if self._notify_func != self._default_notify:
            request = EscalationRequest(
                level=EscalationLevel.INFO,
                situation=f"Checkpoint: {description}",
                screenshot=screenshot,
            )
            self._notify_func(request)

    def add_escalation_callback(
        self,
        callback: Callable[[EscalationRequest], None],
    ) -> "HumanEscalationHandler":
        """Add callback called when escalation is triggered."""
        self._on_escalation.append(callback)
        return self

    def add_response_callback(
        self,
        callback: Callable[[EscalationRequest, EscalationResponse], None],
    ) -> "HumanEscalationHandler":
        """Add callback called when response is received."""
        self._on_response.append(callback)
        return self

    def get_escalation_history(
        self,
    ) -> list[tuple[EscalationRequest, EscalationResponse | None]]:
        """Get history of all escalations."""
        return self._escalation_history.copy()

    def get_checkpoints(self) -> list[Checkpoint]:
        """Get all logged checkpoints."""
        return self._checkpoints.copy()

    def clear_history(self) -> None:
        """Clear escalation history and checkpoints."""
        self._escalation_history.clear()
        self._checkpoints.clear()

    def generate_report(self) -> str:
        """Generate a human-readable report of the session."""
        lines = [
            "Escalation Report",
            "=" * 50,
            "",
            f"Total Escalations: {len(self._escalation_history)}",
            f"Total Checkpoints: {len(self._checkpoints)}",
            "",
        ]

        if self._escalation_history:
            lines.append("Escalations:")
            lines.append("-" * 30)
            for i, (req, resp) in enumerate(self._escalation_history, 1):
                lines.append(f"{i}. [{req.level.value.upper()}] {req.situation}")
                if resp:
                    lines.append(f"   Response: {resp.action} ({resp.response_time:.1f}s)")
                lines.append("")

        if self._checkpoints:
            lines.append("Checkpoints:")
            lines.append("-" * 30)
            for i, cp in enumerate(self._checkpoints, 1):
                lines.append(f"{i}. {cp.timestamp.strftime('%H:%M:%S')} - {cp.description}")

        return "\n".join(lines)

    def _default_notify(self, request: EscalationRequest) -> None:
        """Default notification - print to console."""
        level_emoji = {
            EscalationLevel.INFO: "ℹ️",
            EscalationLevel.WARNING: "⚠️",
            EscalationLevel.BLOCKING: "🛑",
            EscalationLevel.CRITICAL: "🚨",
        }
        emoji = level_emoji.get(request.level, "❓")

        print(f"\n{emoji} ESCALATION: {request.situation}")
        if request.options:
            print(f"   Options: {', '.join(request.options)}")

    def _default_response(self) -> str:
        """Default response - read from console."""
        response = input("Enter response: ").strip().lower()
        return response


class ConditionalEscalation:
    """
    Helper for conditional escalation based on screen state.

    Checks for specific conditions and escalates automatically
    when they're detected.

    Example:
        conditional = ConditionalEscalation(client, handler)

        # Register conditions to watch for
        conditional.on_condition(
            "CAPTCHA challenge is visible",
            level=EscalationLevel.BLOCKING,
            message="Please solve the CAPTCHA",
            options=["solved", "abort"]
        )

        conditional.on_condition(
            "session expired dialog appeared",
            level=EscalationLevel.WARNING,
            message="Session expired, need to re-login"
        )

        # Check before each action
        conditional.check()  # Escalates if any condition matches
    """

    def __init__(
        self,
        client: "ComputerUseClient",
        handler: HumanEscalationHandler,
    ):
        self.client = client
        self.handler = handler
        self._conditions: list[dict] = []

    def on_condition(
        self,
        condition: str,
        level: EscalationLevel = EscalationLevel.WARNING,
        message: str = "",
        options: list[str] | None = None,
    ) -> "ConditionalEscalation":
        """Register a condition to watch for."""
        self._conditions.append({
            "condition": condition,
            "level": level,
            "message": message or condition,
            "options": options or ["continue", "abort"],
        })
        return self

    def check(self) -> EscalationResponse | None:
        """
        Check all registered conditions and escalate if any match.

        Returns:
            EscalationResponse if escalation was triggered, None otherwise
        """
        try:
            screenshot = self.client.screenshot()
        except Exception:
            return None

        for cond in self._conditions:
            verification = self.client._verify_condition(
                cond["condition"],
                screenshot,
            )
            if verification.get("verified", False):
                return self.handler.escalate(
                    level=cond["level"],
                    situation=cond["message"],
                    screenshot=screenshot,
                    options=cond["options"],
                )

        return None
