import base64
import time
from pathlib import Path

import allure
import pytest
import pytest_html
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


def pytest_addoption(parser):
    parser.addoption("--headless", action="store_true", help="Run Chrome without a window")
    parser.addoption("--slow", action="store_true", help="Highlight each inspected element")


class Highlighter:
    def mark(self, driver, element):
        previous = driver.execute_script("""
            const el = arguments[0];
            el.scrollIntoView({block: 'center'});
            const old = el.style.outline;
            el.style.outline = '4px solid red';
            return old;
        """, element)
        time.sleep(0.7)
        driver.execute_script("arguments[0].style.outline = arguments[1]", element, previous)


@pytest.fixture
def browser(request):
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1440,1000")
    options.page_load_strategy = "eager"
    if request.config.getoption("--headless"):
        options.add_argument("--headless=new")
    driver = webdriver.Chrome(options=options)
    try:
        driver.set_page_load_timeout(60)
        yield driver
    finally:
        driver.quit()


@pytest.fixture
def wait(browser):
    return WebDriverWait(browser, 20)


@pytest.fixture
def visible(browser, wait, request):
    highlighter = Highlighter() if request.config.getoption("--slow") else None

    def find(selector):
        element = wait.until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, selector)),
            message=f"Expected visible element: {selector}",
        )
        if highlighter:
            highlighter.mark(browser, element)
        return element

    return find


@pytest.fixture
def home(browser):
    browser.get("http://localhost:8090/")
    return browser


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    report = (yield).get_result()
    if not report.failed:
        return

    path = Path("test-results/failures")
    path.mkdir(parents=True, exist_ok=True)
    name = f"{item.originalname or item.name}-{report.when}-{time.time_ns()}"
    message = report.longreprtext
    (path / f"{name}.txt").write_text(message, encoding="utf-8")
    allure.attach(message, "Failure", allure.attachment_type.TEXT)
    extras = getattr(report, "extras", [])
    extras.append(pytest_html.extras.text(message, name="Failure"))
    driver = item.funcargs.get("browser")
    if driver and report.when != "teardown":
        try:
            image = driver.get_screenshot_as_png()
            (path / f"{name}.png").write_bytes(image)
            allure.attach(image, "Browser", allure.attachment_type.PNG)
            extras.append(pytest_html.extras.png(base64.b64encode(image).decode("ascii")))
        except WebDriverException:
            report.sections.append(("Screenshot", "Browser unavailable"))
    report.extras = extras
