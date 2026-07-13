from dataclasses import dataclass
from decimal import Decimal

from selenium.webdriver.common.by import By

from ui_pages.components.base_component import BaseComponent
from ui_pages.components.value_parsers import odds_from_text


@dataclass(frozen=True)
class MatchSelection:
    home_team: str
    away_team: str
    odds: Decimal


class MatchList(BaseComponent):
    """Upcoming football match list and outcome selection controls."""

    CARDS = (By.CSS_SELECTOR, "#match-list .matchCard")
    STATUS = (By.CSS_SELECTOR, ".badge")
    TEAM_NAMES = (By.CSS_SELECTOR, ".teamName")
    HOME_ODDS_BUTTON = (By.CSS_SELECTOR, "button.oddsButton[id$='-home']")

    def wait_until_loaded(self) -> None:
        if not self.find_elements(self.CARDS):
            raise AssertionError("The football match list did not load")

    def select_first_upcoming_home_outcome(self) -> MatchSelection:
        for card in self.find_elements(self.CARDS):
            if card.find_element(*self.STATUS).text.strip().upper() != "UPCOMING":
                continue

            teams = card.find_elements(*self.TEAM_NAMES)
            if len(teams) != 2:
                raise AssertionError("An upcoming match must display exactly two teams")

            home_team, away_team = (team.text.strip() for team in teams)
            home_button = card.find_element(*self.HOME_ODDS_BUTTON)
            odds = odds_from_text(home_button.text)
            home_button.click()
            return MatchSelection(home_team, away_team, odds)

        raise AssertionError("No UPCOMING football match is available")
