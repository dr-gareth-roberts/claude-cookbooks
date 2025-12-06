"""
Core Computer Use client with sensible defaults.

Provides a simplified interface for common Computer Use operations
with built-in verification and error handling.

Example:
    from patterns import ComputerUseClient

    client = ComputerUseClient()

    # Simple click with verification
    result = client.click(
        target="the Submit button",
        verify="form submitted successfully"
    )

    # Extract data from screen
    data = client.extract("the order total and confirmation number")

    # Multi-step workflow
    result = client.execute_workflow([
        {"action": "click", "target": "Settings menu"},
        {"action": "click", "target": "Export option"},
        {"action": "wait_for", "condition": "export dialog appears"},
        {"action": "click", "target": "Download button"},
    ])
"""

from __future__ import annotations

import base64
import os
import time
from dataclasses import dataclass, field
from enum import Enum
from io import BytesIO
from typing import Any, Callable

from anthropic import Anthropic
from PIL import Image


class ActionType(Enum):
    """Types of computer use actions."""

    CLICK = "click"
    TYPE = "type"
    SCROLL = "scroll"
    KEY = "key"
    MOVE = "move"
    SCREENSHOT = "screenshot"
    WAIT = "wait"
    EXTRACT = "extract"


@dataclass
class Screenshot:
    """
    Represents a screenshot capture.

    Attributes:
        image: PIL Image object
        base64_data: Base64 encoded image data for API calls
        timestamp: When the screenshot was taken
        width: Image width in pixels
        height: Image height in pixels
    """

    image: Image.Image
    base64_data: str
    timestamp: float
    width: int
    height: int

    @classmethod
    def from_base64(cls, data: str) -> Screenshot:
        """Create Screenshot from base64 encoded data."""
        image_data = base64.b64decode(data)
        image = Image.open(BytesIO(image_data))
        return cls(
            image=image,
            base64_data=data,
            timestamp=time.time(),
            width=image.width,
            height=image.height,
        )

    @classmethod
    def from_file(cls, path: str) -> Screenshot:
        """Create Screenshot from file path."""
        image = Image.open(path)
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        base64_data = base64.b64encode(buffer.getvalue()).decode()
        return cls(
            image=image,
            base64_data=base64_data,
            timestamp=time.time(),
            width=image.width,
            height=image.height,
        )

    def save(self, path: str) -> None:
        """Save screenshot to file."""
        self.image.save(path)


@dataclass
class ActionResult:
    """
    Result of a computer use action.

    Attributes:
        success: Whether the action completed successfully
        action_type: Type of action that was performed
        target: What the action targeted (if applicable)
        screenshot: Screenshot taken after the action
        verification: Result of verification check (if requested)
        error: Error message if action failed
        data: Extracted data (for extract actions)
        duration: How long the action took in seconds
    """

    success: bool
    action_type: ActionType
    target: str | None = None
    screenshot: Screenshot | None = None
    verification: str | None = None
    error: str | None = None
    data: dict[str, Any] | None = None
    duration: float = 0.0


@dataclass
class WorkflowStep:
    """
    A single step in a workflow.

    Attributes:
        action: Action type (click, type, scroll, etc.)
        target: Target element description
        value: Value for type actions
        verify: Optional verification condition
        wait_after: Seconds to wait after action
    """

    action: str
    target: str | None = None
    value: str | None = None
    verify: str | None = None
    wait_after: float = 0.5


@dataclass
class WorkflowResult:
    """
    Result of executing a multi-step workflow.

    Attributes:
        success: Whether all steps completed successfully
        steps_completed: Number of steps that completed
        total_steps: Total number of steps in workflow
        results: List of ActionResult for each step
        data: Aggregated extracted data from all steps
        duration: Total time to execute workflow
        error: Error message if workflow failed
    """

    success: bool
    steps_completed: int
    total_steps: int
    results: list[ActionResult] = field(default_factory=list)
    data: dict[str, Any] = field(default_factory=dict)
    duration: float = 0.0
    error: str | None = None


class ComputerUseClient:
    """
    High-level client for Computer Use operations.

    Wraps the Anthropic API with patterns for:
    - Action verification
    - Automatic retries
    - Screenshot management
    - Natural language targeting

    Example:
        client = ComputerUseClient()

        # Take action with automatic verification
        result = client.click(
            target="the Submit button",
            verify="form submitted successfully"
        )

        # Check result
        if result.success:
            print("Button clicked and verified!")
        else:
            print(f"Failed: {result.error}")
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str = "claude-sonnet-4-20250514",
        display_width: int = 1920,
        display_height: int = 1080,
        screenshot_func: Callable[[], Screenshot] | None = None,
        action_func: Callable[[dict], bool] | None = None,
    ):
        """
        Initialize the Computer Use client.

        Args:
            api_key: Anthropic API key (defaults to ANTHROPIC_API_KEY env var)
            model: Model to use (must support computer use)
            display_width: Screen width in pixels
            display_height: Screen height in pixels
            screenshot_func: Custom function to capture screenshots
            action_func: Custom function to execute actions
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError(
                "API key required. Set ANTHROPIC_API_KEY environment variable "
                "or pass api_key parameter."
            )

        self.client = Anthropic(api_key=self.api_key)
        self.model = model
        self.display_width = display_width
        self.display_height = display_height

        # Custom functions for screenshot and action execution
        # These allow testing and custom environments
        self._screenshot_func = screenshot_func
        self._action_func = action_func

        # Conversation history for multi-turn interactions
        self._messages: list[dict] = []

    def screenshot(self) -> Screenshot:
        """
        Capture the current screen state.

        Returns:
            Screenshot object with image data

        Note:
            Override _screenshot_func in constructor for custom capture logic.
        """
        if self._screenshot_func:
            return self._screenshot_func()

        # Default implementation placeholder
        # In real usage, this would capture the actual screen
        raise NotImplementedError(
            "Screenshot capture requires a custom screenshot_func. "
            "See documentation for setup instructions."
        )

    def click(
        self,
        target: str,
        verify: str | None = None,
        timeout: int = 10,
    ) -> ActionResult:
        """
        Click on a UI element.

        Args:
            target: Natural language description of what to click
                   (e.g., "the blue Submit button", "Settings icon in top right")
            verify: Optional condition to verify after clicking
                   (e.g., "a dropdown menu appears", "page navigates to dashboard")
            timeout: Seconds to wait for verification

        Returns:
            ActionResult with success status, screenshot, and any errors

        Example:
            # Simple click
            result = client.click("the Login button")

            # Click with verification
            result = client.click(
                target="Submit Order button",
                verify="order confirmation page appears"
            )
        """
        start_time = time.time()

        # Take initial screenshot
        try:
            current_screen = self.screenshot()
        except NotImplementedError:
            return ActionResult(
                success=False,
                action_type=ActionType.CLICK,
                target=target,
                error="Screenshot capture not configured",
            )

        # Ask Claude to identify and click the target
        response = self._request_action(
            action="click",
            target=target,
            screenshot=current_screen,
        )

        if not response["success"]:
            return ActionResult(
                success=False,
                action_type=ActionType.CLICK,
                target=target,
                screenshot=current_screen,
                error=response.get("error", "Failed to identify click target"),
                duration=time.time() - start_time,
            )

        # Execute the click
        if self._action_func:
            action_success = self._action_func(response["action"])
        else:
            action_success = self._execute_action(response["action"])

        if not action_success:
            return ActionResult(
                success=False,
                action_type=ActionType.CLICK,
                target=target,
                screenshot=current_screen,
                error="Failed to execute click action",
                duration=time.time() - start_time,
            )

        # Take post-action screenshot
        time.sleep(0.3)  # Brief wait for UI to update
        post_screenshot = self.screenshot()

        # Verify if requested
        verification_result = None
        if verify:
            verification_result = self._verify_condition(
                condition=verify,
                screenshot=post_screenshot,
                timeout=timeout,
            )
            if not verification_result["verified"]:
                return ActionResult(
                    success=False,
                    action_type=ActionType.CLICK,
                    target=target,
                    screenshot=post_screenshot,
                    verification=verification_result.get("reason"),
                    error=f"Verification failed: {verify}",
                    duration=time.time() - start_time,
                )

        return ActionResult(
            success=True,
            action_type=ActionType.CLICK,
            target=target,
            screenshot=post_screenshot,
            verification=verification_result.get("reason") if verification_result else None,
            duration=time.time() - start_time,
        )

    def type_text(
        self,
        text: str,
        target: str | None = None,
        verify: str | None = None,
        clear_first: bool = False,
    ) -> ActionResult:
        """
        Type text, optionally into a specific field.

        Args:
            text: Text to type
            target: Optional field to click first
                   (e.g., "the email input field", "search box")
            verify: Optional condition to verify after typing
            clear_first: Whether to clear the field before typing

        Returns:
            ActionResult with success status

        Example:
            # Type into focused field
            result = client.type_text("hello@example.com")

            # Click field first, then type
            result = client.type_text(
                text="hello@example.com",
                target="email input field",
                verify="email field shows the typed text"
            )
        """
        start_time = time.time()

        # Click target first if specified
        if target:
            click_result = self.click(target)
            if not click_result.success:
                return ActionResult(
                    success=False,
                    action_type=ActionType.TYPE,
                    target=target,
                    error=f"Failed to click target field: {click_result.error}",
                    duration=time.time() - start_time,
                )

        # Clear field if requested
        if clear_first:
            self._execute_action({"type": "key", "key": "ctrl+a"})
            time.sleep(0.1)

        # Type the text
        action_success = self._execute_action({"type": "type", "text": text})

        if not action_success:
            return ActionResult(
                success=False,
                action_type=ActionType.TYPE,
                target=target,
                error="Failed to execute type action",
                duration=time.time() - start_time,
            )

        # Take post-action screenshot and verify
        time.sleep(0.2)
        post_screenshot = self.screenshot()

        verification_result = None
        if verify:
            verification_result = self._verify_condition(verify, post_screenshot)
            if not verification_result["verified"]:
                return ActionResult(
                    success=False,
                    action_type=ActionType.TYPE,
                    target=target,
                    screenshot=post_screenshot,
                    error=f"Verification failed: {verify}",
                    duration=time.time() - start_time,
                )

        return ActionResult(
            success=True,
            action_type=ActionType.TYPE,
            target=target,
            screenshot=post_screenshot,
            duration=time.time() - start_time,
        )

    def scroll(
        self,
        direction: str = "down",
        amount: str = "moderate",
        target: str | None = None,
    ) -> ActionResult:
        """
        Scroll the page or a specific element.

        Args:
            direction: "up", "down", "left", or "right"
            amount: "small", "moderate", or "large"
            target: Optional element to scroll within

        Returns:
            ActionResult with success status
        """
        start_time = time.time()

        scroll_amounts = {"small": 200, "moderate": 500, "large": 1000}
        pixels = scroll_amounts.get(amount, 500)

        if direction in ("up", "left"):
            pixels = -pixels

        action = {
            "type": "scroll",
            "direction": direction,
            "amount": pixels,
        }

        action_success = self._execute_action(action)
        time.sleep(0.3)
        post_screenshot = self.screenshot()

        return ActionResult(
            success=action_success,
            action_type=ActionType.SCROLL,
            target=target,
            screenshot=post_screenshot,
            duration=time.time() - start_time,
        )

    def extract(
        self,
        what: str,
        format: str = "auto",
    ) -> ActionResult:
        """
        Extract structured data from the current screen.

        Args:
            what: Description of what to extract
                 (e.g., "the order total and shipping address",
                  "all items in the table with their prices")
            format: Output format - "auto", "json", "text", "table"

        Returns:
            ActionResult with extracted data in the 'data' field

        Example:
            result = client.extract("the invoice number and total amount")
            print(result.data)
            # {"invoice_number": "INV-12345", "total_amount": "$150.00"}
        """
        start_time = time.time()

        try:
            current_screen = self.screenshot()
        except NotImplementedError:
            return ActionResult(
                success=False,
                action_type=ActionType.EXTRACT,
                error="Screenshot capture not configured",
            )

        # Ask Claude to extract the requested information
        response = self.client.messages.create(
            model=self.model,
            max_tokens=2048,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/png",
                                "data": current_screen.base64_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": f"""Extract the following information from this screenshot:
{what}

Return the extracted information as a JSON object. If any information cannot be found, use null for that field.
Only return the JSON object, no other text.""",
                        },
                    ],
                }
            ],
        )

        # Parse the response
        try:
            import json

            response_text = response.content[0].text
            # Try to extract JSON from the response
            if "```json" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                json_str = response_text.split("```")[1].split("```")[0]
            else:
                json_str = response_text

            extracted_data = json.loads(json_str.strip())
        except (json.JSONDecodeError, IndexError) as e:
            return ActionResult(
                success=False,
                action_type=ActionType.EXTRACT,
                screenshot=current_screen,
                error=f"Failed to parse extracted data: {e}",
                duration=time.time() - start_time,
            )

        return ActionResult(
            success=True,
            action_type=ActionType.EXTRACT,
            screenshot=current_screen,
            data=extracted_data,
            duration=time.time() - start_time,
        )

    def wait_for(
        self,
        condition: str,
        timeout: int = 30,
        poll_interval: float = 1.0,
    ) -> ActionResult:
        """
        Wait until a condition is visible/true on screen.

        Args:
            condition: What to wait for
                      (e.g., "the loading spinner disappears",
                       "a success message appears")
            timeout: Maximum seconds to wait
            poll_interval: Seconds between checks

        Returns:
            ActionResult indicating if condition was met
        """
        start_time = time.time()
        deadline = start_time + timeout

        while time.time() < deadline:
            try:
                current_screen = self.screenshot()
            except NotImplementedError:
                return ActionResult(
                    success=False,
                    action_type=ActionType.WAIT,
                    error="Screenshot capture not configured",
                )

            verification = self._verify_condition(condition, current_screen)

            if verification["verified"]:
                return ActionResult(
                    success=True,
                    action_type=ActionType.WAIT,
                    screenshot=current_screen,
                    verification=verification.get("reason"),
                    duration=time.time() - start_time,
                )

            time.sleep(poll_interval)

        return ActionResult(
            success=False,
            action_type=ActionType.WAIT,
            screenshot=current_screen,
            error=f"Timeout waiting for: {condition}",
            duration=time.time() - start_time,
        )

    def execute_workflow(
        self,
        steps: list[dict | WorkflowStep],
        stop_on_error: bool = True,
    ) -> WorkflowResult:
        """
        Execute a multi-step workflow with verification.

        Args:
            steps: List of workflow steps, each with:
                  - action: "click", "type", "scroll", "wait_for", "extract"
                  - target: Target element (for click, type)
                  - value: Text to type (for type action)
                  - verify: Optional verification condition
                  - wait_after: Seconds to wait after action (default 0.5)
            stop_on_error: Whether to stop on first error

        Returns:
            WorkflowResult with aggregated results

        Example:
            result = client.execute_workflow([
                {"action": "click", "target": "Login button"},
                {"action": "wait_for", "condition": "login form appears"},
                {"action": "type", "target": "username field", "value": "user@example.com"},
                {"action": "type", "target": "password field", "value": "secret"},
                {"action": "click", "target": "Submit", "verify": "dashboard loads"},
            ])
        """
        start_time = time.time()
        results: list[ActionResult] = []
        aggregated_data: dict[str, Any] = {}

        for i, step in enumerate(steps):
            # Convert dict to WorkflowStep if needed
            if isinstance(step, dict):
                step = WorkflowStep(**step)

            # Execute the action
            action = step.action.lower()

            if action == "click":
                result = self.click(target=step.target, verify=step.verify)
            elif action == "type":
                result = self.type_text(
                    text=step.value or "",
                    target=step.target,
                    verify=step.verify,
                )
            elif action == "scroll":
                result = self.scroll(direction=step.value or "down", target=step.target)
            elif action == "wait_for":
                result = self.wait_for(condition=step.target or step.value or "")
            elif action == "extract":
                result = self.extract(what=step.target or step.value or "")
                if result.data:
                    aggregated_data.update(result.data)
            else:
                result = ActionResult(
                    success=False,
                    action_type=ActionType.CLICK,
                    error=f"Unknown action type: {action}",
                )

            results.append(result)

            # Handle failure
            if not result.success and stop_on_error:
                return WorkflowResult(
                    success=False,
                    steps_completed=i,
                    total_steps=len(steps),
                    results=results,
                    data=aggregated_data,
                    error=f"Step {i + 1} failed: {result.error}",
                    duration=time.time() - start_time,
                )

            # Wait after action
            if step.wait_after:
                time.sleep(step.wait_after)

        return WorkflowResult(
            success=True,
            steps_completed=len(steps),
            total_steps=len(steps),
            results=results,
            data=aggregated_data,
            duration=time.time() - start_time,
        )

    def _request_action(
        self,
        action: str,
        target: str,
        screenshot: Screenshot,
    ) -> dict:
        """Request Claude to identify action coordinates."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/png",
                                "data": screenshot.base64_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": f"""I need to {action} on: {target}

Identify the exact coordinates for this action. Return a JSON object with:
- "found": boolean indicating if the target was found
- "x": x-coordinate (pixels from left)
- "y": y-coordinate (pixels from top)
- "confidence": confidence level (0-1)
- "description": brief description of what was found

Only return the JSON object, no other text.""",
                        },
                    ],
                }
            ],
        )

        try:
            import json

            response_text = response.content[0].text
            if "```json" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                json_str = response_text.split("```")[1].split("```")[0]
            else:
                json_str = response_text

            result = json.loads(json_str.strip())

            if result.get("found", False):
                return {
                    "success": True,
                    "action": {
                        "type": action,
                        "x": result["x"],
                        "y": result["y"],
                    },
                }
            else:
                return {
                    "success": False,
                    "error": f"Target not found: {target}",
                }
        except (json.JSONDecodeError, KeyError) as e:
            return {
                "success": False,
                "error": f"Failed to parse response: {e}",
            }

    def _verify_condition(
        self,
        condition: str,
        screenshot: Screenshot,
        timeout: int = 10,
    ) -> dict:
        """Verify a condition is met in the screenshot."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=512,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/png",
                                "data": screenshot.base64_data,
                            },
                        },
                        {
                            "type": "text",
                            "text": f"""Check if this condition is true in the screenshot:
"{condition}"

Return a JSON object with:
- "verified": boolean indicating if the condition is met
- "confidence": confidence level (0-1)
- "reason": brief explanation

Only return the JSON object, no other text.""",
                        },
                    ],
                }
            ],
        )

        try:
            import json

            response_text = response.content[0].text
            if "```json" in response_text:
                json_str = response_text.split("```json")[1].split("```")[0]
            elif "```" in response_text:
                json_str = response_text.split("```")[1].split("```")[0]
            else:
                json_str = response_text

            return json.loads(json_str.strip())
        except (json.JSONDecodeError, KeyError):
            return {"verified": False, "reason": "Failed to parse verification response"}

    def _execute_action(self, action: dict) -> bool:
        """
        Execute a low-level action.

        Override this method or provide action_func in constructor
        for custom execution logic.
        """
        if self._action_func:
            return self._action_func(action)

        # Default implementation placeholder
        # In real usage, this would execute the actual action
        raise NotImplementedError(
            "Action execution requires a custom action_func. "
            "See documentation for setup instructions."
        )
