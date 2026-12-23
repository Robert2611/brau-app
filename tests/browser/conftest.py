import os
import threading
import time

import pytest
import uvicorn
from playwright.sync_api import expect

from app.main import create_app

from ..conftest import PASSWORD, USER

# The devices of ui-concept.md
SCREENS = {
    "pc": {"viewport": {"width": 1600, "height": 900}},
    "surface-go": {"viewport": {"width": 1200, "height": 800}, "has_touch": True},
    "tablet-portrait": {"viewport": {"width": 800, "height": 1280}, "has_touch": True},
}


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """PLAYWRIGHT_CHROMIUM_EXECUTABLE: use a Chromium that is already there."""
    path = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
    return browser_type_launch_args | ({"executable_path": path} if path else {})


@pytest.fixture
def base_url(settings):
    """The app on a free port."""
    server = uvicorn.Server(uvicorn.Config(create_app(settings), host="127.0.0.1", port=0, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.monotonic() + 10
    while not server.started:
        assert thread.is_alive() and time.monotonic() < deadline, "the app didn't start"
        time.sleep(0.01)
    yield f"http://127.0.0.1:{server.servers[0].sockets[0].getsockname()[1]}"
    server.should_exit = True
    thread.join(timeout=10)


@pytest.fixture(params=SCREENS)
def screen(request):
    return SCREENS[request.param]


@pytest.fixture
def page_errors():
    """Errors in the page. A test that causes some on purpose clears the list."""
    return []


@pytest.fixture
def app_page(browser, base_url, screen, page_errors):
    """A logged-in page on each screen. Errors in the page fail the test."""
    context = browser.new_context(
        base_url=base_url,
        locale="de-DE",
        timezone_id="Europe/Berlin",
        http_credentials={"username": USER, "password": PASSWORD},
        **screen,
    )
    page = context.new_page()
    page.on("pageerror", lambda error: page_errors.append(str(error)))
    page.on("console", lambda message: page_errors.append(message.text) if message.type == "error" else None)
    yield page
    context.close()
    assert page_errors == []


@pytest.fixture
def api(app_page, base_url):
    """Sends a request like another device would, and returns the answer."""
    def send(method, path, **body):
        response = app_page.request.fetch(f"/api/{path}", method=method, data=None if method in ("GET", "DELETE") else body, headers={"Origin": base_url})
        assert response.ok, response.text()
        return response.json()
    return send


@pytest.fixture
def brew(app_page, api):
    """A new batch, opened."""
    brew = api("POST", "brews", name="Helles")
    app_page.goto(f"/#/brews/{brew['id']}")
    expect(app_page.get_by_role("heading", name="Helles")).to_be_visible()
    return brew
