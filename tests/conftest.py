from collections.abc import Iterator
from datetime import date

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.remote.webdriver import WebDriver

from api.betting_api import BettingApi
from config import config
from ui_pages.dashboard import Dashboard


@pytest.fixture(scope="session")
def betting_api() -> Iterator[BettingApi]:
    api = BettingApi()
    yield api
    api.close()


@pytest.fixture(scope="session")
def upcoming_match_id(betting_api: BettingApi) -> str:
    response = betting_api.get_matches()
    assert response.status_code == 200, response.text

    matches = response.json()

    def is_upcoming(match: dict) -> bool:
        try:
            return date.fromisoformat(match["kickoffDate"]) >= date.today()
        except (KeyError, TypeError, ValueError):
            return False

    upcoming_match = next(
        (match for match in matches if is_upcoming(match)),
        None,
    )

    assert upcoming_match is not None, "No UPCOMING football match is available"
    assert upcoming_match.get("id"), "The UPCOMING match does not contain an id"
    return upcoming_match["id"]


@pytest.fixture
def reset_balance(betting_api: BettingApi) -> dict:
    response = betting_api.reset_balance()
    assert response.status_code == 200, response.text
    return response.json()


@pytest.fixture
def driver() -> Iterator[WebDriver]:
    options = Options()
    options.add_argument("--window-size=1440,1000")
    if config.headless:
        options.add_argument("--headless=new")

    browser = webdriver.Chrome(options=options)
    yield browser
    browser.quit()


@pytest.fixture
def dashboard(driver) -> Dashboard:
    return Dashboard(driver)
