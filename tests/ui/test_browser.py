
import pytest
from playwright.sync_api import Page

from core.browser import BrowserManager


@pytest.mark.ui
@pytest.mark.smoke
def test_browser_should_initialize_successfully():
    manager = BrowserManager()

    try:
        page = manager.start()

        assert isinstance(page, Page)
        assert manager.browser is not None
        assert manager.context is not None

    finally:
        manager.stop()



@pytest.mark.ui
@pytest.mark.smoke
def test_browser_should_open_page(browser_page: Page):
    browser_page.goto("https://demo.playwright.dev/todomvc/")

    assert browser_page.url.startswith(
        "https://demo.playwright.dev/todomvc/"
    )



@pytest.mark.ui
def test_browser_should_close_resources():
    manager = BrowserManager()

    manager.start()
    manager.stop()

    assert manager.page is None
    assert manager.context is None
    assert manager.browser is None
    assert manager.playwright is None
