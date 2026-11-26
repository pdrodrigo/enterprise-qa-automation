
from unittest.mock import Mock, patch

import pytest
from playwright.sync_api import Page

from core.browser import BrowserManager


def test_browser_should_initialize_successfully():
    manager = BrowserManager()

    try:
        page = manager.start()

        assert isinstance(page, Page)
        assert manager.browser is not None
        assert manager.context is not None

    finally:
        manager.stop()


def test_browser_should_initialize_with_mocked_playwright():
    manager = BrowserManager()

    playwright_instance = Mock()
    browser_type = Mock()
    browser_instance = Mock()
    context_instance = Mock()
    page_instance = Mock()

    playwright_instance.chromium = browser_type
    browser_type.launch.return_value = browser_instance
    browser_instance.new_context.return_value = context_instance
    context_instance.new_page.return_value = page_instance

    with (
        patch("core.browser.sync_playwright") as mock_playwright,
        patch("core.browser.settings.BROWSER", "chromium"),
        patch("core.browser.settings.HEADLESS", True),
        patch("core.browser.settings.DEFAULT_TIMEOUT", 10000),
    ):
        mock_playwright.return_value.start.return_value = playwright_instance

        page = manager.start()

        assert page is page_instance
        assert manager.playwright is playwright_instance
        assert manager.browser is browser_instance
        assert manager.context is context_instance
        assert manager.page is page_instance

        page_instance.set_default_timeout.assert_called_once_with(10000)
        browser_type.launch.assert_called_once_with(headless=True)

        manager.stop()


def test_browser_should_open_page():
    manager = BrowserManager()

    try:
        page = manager.start()

        page.goto("https://demo.playwright.dev/todomvc/")

        assert page.url.startswith(
            "https://demo.playwright.dev/todomvc/"
        )

    finally:
        manager.stop()


def test_browser_should_close_resources():
    manager = BrowserManager()

    manager.start()
    manager.stop()

    assert manager.page is None
    assert manager.context is None
    assert manager.browser is None
    assert manager.playwright is None

def test_browser_should_reject_unsupported_browser():
    manager = BrowserManager()

    playwright_instance = Mock(spec=["stop"])

    with (
        patch("core.browser.sync_playwright") as mock_playwright,
        patch("core.browser.settings.BROWSER", "unsupported"),
    ):
        mock_playwright.return_value.start.return_value = playwright_instance

        with pytest.raises(
            ValueError,
            match="Navegador não suportado: unsupported",
        ):
            manager.start()

        playwright_instance.stop.assert_called_once()

    assert manager.playwright is None
    assert manager.browser is None
    assert manager.context is None
    assert manager.page is None

def test_browser_should_cleanup_when_launch_fails():
    manager = BrowserManager()

    playwright_instance = Mock()
    browser_type = Mock()

    playwright_instance.chromium = browser_type
    browser_type.launch.side_effect = RuntimeError("Browser launch failed")

    with (
        patch("core.browser.sync_playwright") as mock_playwright,
        patch("core.browser.settings.BROWSER", "chromium"),
    ):
        mock_playwright.return_value.start.return_value = playwright_instance

        with pytest.raises(RuntimeError, match="Browser launch failed"):
            manager.start()

        playwright_instance.stop.assert_called_once()

    assert manager.browser is None
    assert manager.context is None
    assert manager.page is None

def test_browser_should_cleanup_when_context_creation_fails():
    manager = BrowserManager()

    playwright_instance = Mock()
    browser_instance = Mock()
    browser_type = Mock()

    playwright_instance.chromium = browser_type
    browser_type.launch.return_value = browser_instance

    browser_instance.new_context.side_effect = RuntimeError(
        "Context creation failed"
    )

    with (
        patch("core.browser.sync_playwright") as mock_playwright,
        patch("core.browser.settings.BROWSER", "chromium"),
    ):
        mock_playwright.return_value.start.return_value = playwright_instance

        with pytest.raises(
            RuntimeError,
            match="Context creation failed",
        ):
            manager.start()

        browser_instance.close.assert_called_once()
        playwright_instance.stop.assert_called_once()

    assert manager.browser is None
    assert manager.context is None
    assert manager.page is None
    assert manager.playwright is None

def test_browser_should_cleanup_when_page_creation_fails():
    manager = BrowserManager()

    playwright_instance = Mock()
    browser_instance = Mock()
    context_instance = Mock()
    browser_type = Mock()

    playwright_instance.chromium = browser_type
    browser_type.launch.return_value = browser_instance
    browser_instance.new_context.return_value = context_instance

    context_instance.new_page.side_effect = RuntimeError(
        "Page creation failed"
    )

    with (
        patch("core.browser.sync_playwright") as mock_playwright,
        patch("core.browser.settings.BROWSER", "chromium"),
    ):
        mock_playwright.return_value.start.return_value = playwright_instance

        with pytest.raises(
            RuntimeError,
            match="Page creation failed",
        ):
            manager.start()

        context_instance.close.assert_called_once()
        browser_instance.close.assert_called_once()
        playwright_instance.stop.assert_called_once()

    assert manager.page is None
    assert manager.context is None
    assert manager.browser is None
    assert manager.playwright is None
