from os import environ
from pathlib import Path
from threading import Thread
from http.server import ThreadingHTTPServer

import pytest
from playwright.sync_api import sync_playwright
from pytest_html.extras import url

from portal import PortalHandler


@pytest.fixture(scope="session")
def portal_url():
    with ThreadingHTTPServer(("127.0.0.1", 0), PortalHandler) as server:
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, executable_path=environ.get("PORTAL_CHROMIUM")
        )
        try:
            yield browser
        finally:
            browser.close()


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    report = yield
    page = item.funcargs.get("page")
    if report.when == "call" and report.failed and page is not None:
        trace = Path("artifacts/traces") / f"{item.name}.zip"
        trace.parent.mkdir(parents=True, exist_ok=True)
        page.context.tracing.stop(path=trace)
        report.extras = [
            *getattr(report, "extras", []),
            url(trace.relative_to("artifacts").as_posix(), name="Playwright trace"),
        ]
    return report


@pytest.fixture
def page(browser):
    with browser.new_context() as context:
        context.tracing.start(screenshots=True, snapshots=True, sources=True)
        yield context.new_page()
