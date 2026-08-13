"""Shared pytest fixtures: WebDriver lifecycle and screenshot-on-failure."""

from datetime import datetime

import pytest
from selenium import webdriver

from config.settings import Settings


@pytest.fixture(scope="session")
def settings():
    return Settings.from_env()


@pytest.fixture
def driver(settings):
    options = webdriver.ChromeOptions()
    if settings.headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1920,1080")

    # Selenium 4 resolves the driver binary itself — no webdriver-manager needed.
    driver = webdriver.Chrome(options=options)
    # Explicit waits only; mixing in an implicit wait makes timeouts unpredictable.
    driver.implicitly_wait(0)

    yield driver

    driver.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Save a screenshot when a test fails, before the driver is torn down."""
    outcome = yield
    report = outcome.get_result()

    if report.when != "call" or not report.failed:
        return

    driver = item.funcargs.get("driver")
    settings = item.funcargs.get("settings")
    if driver is None or settings is None:
        return

    settings.screenshot_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = settings.screenshot_dir / f"{item.name}_{stamp}.png"

    try:
        driver.save_screenshot(str(path))
        # Screenshots of a filled contract form contain policyholder PII —
        # screenshots/ is gitignored; treat the files as confidential.
        print(f"\nScreenshot saved: {path}")
    except Exception as exc:  # a dead session shouldn't mask the real failure
        print(f"\nCould not save screenshot: {exc}")
