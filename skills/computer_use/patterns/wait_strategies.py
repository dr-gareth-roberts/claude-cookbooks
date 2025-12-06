"""
Wait strategies for handling dynamic content and loading states.

Modern UIs are asynchronous. Elements appear, disappear, and change
based on network requests, animations, and user interactions.
These patterns help you wait for the right moment to act.

Key Patterns:
    - wait_for_element: Wait until element is visible
    - wait_for_state: Wait until condition is true
    - wait_for_change: Wait until screen changes
    - LoadingHandler: Automatic loading state management

Common Scenarios:
    - Page loading (spinner, skeleton screens)
    - AJAX updates (data appearing after fetch)
    - Animations (modals sliding in, elements fading)
    - Navigation (page transitions)

Example:
    from patterns import wait_for_element, wait_for_state, LoadingHandler

    # Wait for element
    if wait_for_element(client, "the Submit button"):
        client.click("Submit button")

    # Wait for state
    wait_for_state(client, "the form has finished loading")

    # Automatic loading handling
    handler = LoadingHandler(client)
    with handler.wait_for_ready():
        client.click("Load More button")
"""

from __future__ import annotations

import time
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Generator

if TYPE_CHECKING:
    from patterns.computer_use_client import ComputerUseClient, Screenshot


@dataclass
class WaitResult:
    """Result of a wait operation."""

    success: bool
    elapsed: float
    attempts: int
    screenshot: "Screenshot | None" = None
    reason: str = ""


def wait_for_element(
    client: "ComputerUseClient",
    description: str,
    timeout: int = 30,
    poll_interval: float = 1.0,
    should_exist: bool = True,
) -> WaitResult:
    """
    Wait until an element matching description is visible (or not visible).

    Use this to wait for elements to appear after page loads,
    AJAX requests, or animations complete.

    Args:
        client: ComputerUseClient instance
        description: Natural language description of element
                    (e.g., "the blue Submit button",
                     "loading spinner",
                     "error message banner")
        timeout: Maximum seconds to wait
        poll_interval: Seconds between visibility checks
        should_exist: True to wait for appearance, False for disappearance

    Returns:
        WaitResult with success status and timing

    Example:
        # Wait for element to appear
        result = wait_for_element(client, "the confirmation dialog")
        if result.success:
            client.click("OK button in dialog")

        # Wait for loading to finish (element disappears)
        result = wait_for_element(
            client,
            "the spinning loader",
            should_exist=False  # Wait for it to disappear
        )

        # Short wait for quick animations
        wait_for_element(client, "dropdown menu", timeout=5)
    """
    start_time = time.time()
    deadline = start_time + timeout
    attempts = 0
    last_screenshot = None

    condition = f"{description} is visible" if should_exist else f"{description} is not visible"

    while time.time() < deadline:
        attempts += 1

        try:
            screenshot = client.screenshot()
            last_screenshot = screenshot
        except Exception as e:
            return WaitResult(
                success=False,
                elapsed=time.time() - start_time,
                attempts=attempts,
                reason=f"Screenshot failed: {e}",
            )

        verification = client._verify_condition(condition, screenshot)

        if verification.get("verified", False):
            return WaitResult(
                success=True,
                elapsed=time.time() - start_time,
                attempts=attempts,
                screenshot=screenshot,
                reason=verification.get("reason", "Element found"),
            )

        time.sleep(poll_interval)

    action = "appear" if should_exist else "disappear"
    return WaitResult(
        success=False,
        elapsed=time.time() - start_time,
        attempts=attempts,
        screenshot=last_screenshot,
        reason=f"Timeout waiting for '{description}' to {action}",
    )


def wait_for_state(
    client: "ComputerUseClient",
    condition: str,
    timeout: int = 30,
    poll_interval: float = 1.0,
) -> WaitResult:
    """
    Wait until a condition is true on the screen.

    More flexible than wait_for_element - can check for any
    observable state, not just element visibility.

    Args:
        client: ComputerUseClient instance
        condition: Natural language description of expected state
        timeout: Maximum seconds to wait
        poll_interval: Seconds between checks

    Returns:
        WaitResult with success status

    Example:
        # Wait for page state
        wait_for_state(client, "the page has fully loaded")

        # Wait for data
        wait_for_state(client, "the table shows at least 10 rows")

        # Wait for form validation
        wait_for_state(client, "no error messages are visible")

        # Wait for specific content
        wait_for_state(client, "the order total shows $99.99")

        # Complex conditions
        wait_for_state(
            client,
            "the form is complete: all required fields have values "
            "and no validation errors are shown"
        )
    """
    start_time = time.time()
    deadline = start_time + timeout
    attempts = 0
    last_screenshot = None

    while time.time() < deadline:
        attempts += 1

        try:
            screenshot = client.screenshot()
            last_screenshot = screenshot
        except Exception as e:
            return WaitResult(
                success=False,
                elapsed=time.time() - start_time,
                attempts=attempts,
                reason=f"Screenshot failed: {e}",
            )

        verification = client._verify_condition(condition, screenshot)

        if verification.get("verified", False):
            return WaitResult(
                success=True,
                elapsed=time.time() - start_time,
                attempts=attempts,
                screenshot=screenshot,
                reason=verification.get("reason", "Condition met"),
            )

        time.sleep(poll_interval)

    return WaitResult(
        success=False,
        elapsed=time.time() - start_time,
        attempts=attempts,
        screenshot=last_screenshot,
        reason=f"Timeout waiting for: {condition}",
    )


def wait_for_change(
    client: "ComputerUseClient",
    timeout: int = 30,
    poll_interval: float = 0.5,
    stability_time: float = 0.5,
) -> WaitResult:
    """
    Wait until the screen content changes, then stabilizes.

    Useful after clicking buttons or triggering actions
    when you don't know exactly what will change.

    Args:
        client: ComputerUseClient instance
        timeout: Maximum seconds to wait for change
        poll_interval: Seconds between checks
        stability_time: Seconds the screen must be stable after change

    Returns:
        WaitResult with the stabilized screenshot

    Example:
        # Click and wait for any change
        client.click("Refresh button")
        result = wait_for_change(client)

        # Wait for page to stabilize after navigation
        client.click("Next Page")
        result = wait_for_change(client, stability_time=1.0)
        if result.success:
            # Page has loaded and stabilized
            client.extract("page content")
    """
    start_time = time.time()
    deadline = start_time + timeout
    attempts = 0

    # Get initial screenshot
    try:
        initial = client.screenshot()
    except Exception as e:
        return WaitResult(
            success=False,
            elapsed=0,
            attempts=1,
            reason=f"Initial screenshot failed: {e}",
        )

    last_change_time = None
    last_screenshot = initial

    while time.time() < deadline:
        attempts += 1
        time.sleep(poll_interval)

        try:
            current = client.screenshot()
        except Exception as e:
            return WaitResult(
                success=False,
                elapsed=time.time() - start_time,
                attempts=attempts,
                reason=f"Screenshot failed: {e}",
            )

        # Check if screen changed (simple comparison)
        changed = _screenshots_differ(last_screenshot, current)

        if changed:
            last_change_time = time.time()
            last_screenshot = current
        elif last_change_time is not None:
            # Screen is stable - check if stable long enough
            stable_duration = time.time() - last_change_time
            if stable_duration >= stability_time:
                return WaitResult(
                    success=True,
                    elapsed=time.time() - start_time,
                    attempts=attempts,
                    screenshot=current,
                    reason="Screen changed and stabilized",
                )

    return WaitResult(
        success=False,
        elapsed=time.time() - start_time,
        attempts=attempts,
        screenshot=last_screenshot,
        reason="Timeout waiting for screen change",
    )


def _screenshots_differ(a: "Screenshot", b: "Screenshot") -> bool:
    """
    Compare two screenshots for differences.

    This is a simple comparison - in production you might
    want more sophisticated image comparison.
    """
    # Simple size check
    if a.width != b.width or a.height != b.height:
        return True

    # Compare base64 data (exact match)
    # For fuzzy comparison, use image processing libraries
    return a.base64_data != b.base64_data


@dataclass
class LoadingIndicator:
    """Configuration for a loading indicator."""

    description: str
    wait_for_disappear: bool = True


class LoadingHandler:
    """
    Handle common loading patterns automatically.

    Register loading indicators once, then use context manager
    to automatically wait for loading to complete after actions.

    Example:
        handler = LoadingHandler(client)

        # Register common loading patterns
        handler.register_spinner("circular loading spinner")
        handler.register_overlay("gray overlay covering the page")
        handler.register_skeleton("skeleton placeholder cards")

        # Automatically wait for loading after action
        with handler.wait_for_ready():
            client.click("Load Data button")

        # The context manager waits for all registered
        # loading indicators to disappear before continuing

        # Now safe to interact with loaded content
        client.extract("the data table contents")

    Benefits:
        - DRY: Define loading patterns once
        - Consistent: Same wait logic everywhere
        - Maintainable: Update patterns in one place
    """

    def __init__(
        self,
        client: "ComputerUseClient",
        default_timeout: int = 30,
        poll_interval: float = 0.5,
    ):
        """
        Initialize the loading handler.

        Args:
            client: ComputerUseClient instance
            default_timeout: Default wait timeout
            poll_interval: Default polling interval
        """
        self.client = client
        self.default_timeout = default_timeout
        self.poll_interval = poll_interval
        self._indicators: list[LoadingIndicator] = []

    def register_spinner(self, description: str) -> "LoadingHandler":
        """Register a spinner/loader indicator."""
        self._indicators.append(
            LoadingIndicator(description=description, wait_for_disappear=True)
        )
        return self

    def register_overlay(self, description: str) -> "LoadingHandler":
        """Register an overlay indicator."""
        self._indicators.append(
            LoadingIndicator(description=description, wait_for_disappear=True)
        )
        return self

    def register_skeleton(self, description: str) -> "LoadingHandler":
        """Register a skeleton screen indicator."""
        self._indicators.append(
            LoadingIndicator(description=description, wait_for_disappear=True)
        )
        return self

    def register_indicator(
        self,
        description: str,
        wait_for_disappear: bool = True,
    ) -> "LoadingHandler":
        """Register a custom loading indicator."""
        self._indicators.append(
            LoadingIndicator(
                description=description,
                wait_for_disappear=wait_for_disappear,
            )
        )
        return self

    @contextmanager
    def wait_for_ready(
        self,
        timeout: int | None = None,
        additional_wait: float = 0.5,
    ) -> Generator[None, None, None]:
        """
        Context manager that waits for loading to complete.

        Args:
            timeout: Override default timeout
            additional_wait: Extra wait after loading completes

        Example:
            with handler.wait_for_ready():
                client.click("Submit")
            # Loading is complete, safe to continue
        """
        yield  # Execute the action

        # Wait for all loading indicators to disappear
        timeout = timeout or self.default_timeout
        start_time = time.time()

        for indicator in self._indicators:
            remaining = timeout - (time.time() - start_time)
            if remaining <= 0:
                break

            if indicator.wait_for_disappear:
                wait_for_element(
                    self.client,
                    indicator.description,
                    timeout=int(remaining),
                    poll_interval=self.poll_interval,
                    should_exist=False,
                )

        # Additional stabilization wait
        if additional_wait > 0:
            time.sleep(additional_wait)

    def is_loading(self) -> bool:
        """Check if any loading indicator is currently visible."""
        for indicator in self._indicators:
            if indicator.wait_for_disappear:
                result = wait_for_element(
                    self.client,
                    indicator.description,
                    timeout=1,
                    poll_interval=0.5,
                    should_exist=True,
                )
                if result.success:
                    return True
        return False

    def wait_until_ready(self, timeout: int | None = None) -> WaitResult:
        """
        Wait until page is ready (no loading indicators visible).

        Same as wait_for_ready() but as a method instead of context manager.
        """
        timeout = timeout or self.default_timeout
        start_time = time.time()

        for indicator in self._indicators:
            remaining = timeout - (time.time() - start_time)
            if remaining <= 0:
                return WaitResult(
                    success=False,
                    elapsed=time.time() - start_time,
                    attempts=0,
                    reason="Timeout waiting for loading to complete",
                )

            if indicator.wait_for_disappear:
                result = wait_for_element(
                    self.client,
                    indicator.description,
                    timeout=int(remaining),
                    poll_interval=self.poll_interval,
                    should_exist=False,
                )
                if not result.success:
                    return result

        return WaitResult(
            success=True,
            elapsed=time.time() - start_time,
            attempts=1,
            reason="All loading indicators cleared",
        )
