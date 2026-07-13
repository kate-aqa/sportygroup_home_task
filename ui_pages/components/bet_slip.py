from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from ui_pages.components.base_component import BaseComponent
from ui_pages.components.value_parsers import amount_from_text, odds_from_text


class BetSlip(BaseComponent):
    """Bet slip with selection details, stake, payout, and placement controls."""

    BALANCE = (By.ID, "bet-slip-balance")
    CONTENT = (By.CSS_SELECTOR, ".betSlipContent")
    EMPTY_STATE = (By.CSS_SELECTOR, ".betSlipBodyEmpty")
    TEAMS = (By.CSS_SELECTOR, ".betSlipContent .betSelectionTeams")
    MARKET = (By.CSS_SELECTOR, ".betSlipContent .betSelectionMarket")
    ODDS = (By.CSS_SELECTOR, ".betSlipContent .betSelectionOdds")
    STAKE_INPUT = (By.ID, "bet-slip-stake-input")
    POTENTIAL_PAYOUT = (By.ID, "bet-slip-potential-payout")
    PLACE_BET_BUTTON = (By.ID, "bet-slip-place-bet")

    def balance(self) -> Decimal:
        return amount_from_text(self.find_element(self.BALANCE).text)

    def teams_text(self) -> str:
        return self.find_element(self.TEAMS).text

    def market_text(self) -> str:
        return self.find_element(self.MARKET).text

    def odds(self) -> Decimal:
        return odds_from_text(self.find_element(self.ODDS).text)

    def potential_payout(self) -> Decimal:
        return amount_from_text(self.find_element(self.POTENTIAL_PAYOUT).text)

    def wait_until_empty(self) -> str:
        return self.find_element(self.EMPTY_STATE).text.strip()

    def enter_stake(self, stake: Decimal) -> None:
        stake_input = self.find_element(self.STAKE_INPUT, clickable=True)
        stake_input.clear()
        stake_input.send_keys(f"{stake:.2f}")

    def wait_for_payout(self, expected: Decimal) -> Decimal:
        def payout_is_updated(_driver):
            actual = self.potential_payout()
            return actual if actual == expected else False

        return self.wait.until(payout_is_updated)

    def start_loading_state_observer(self) -> None:
        button = self.find_element(self.PLACE_BET_BUTTON)
        self.driver.execute_script(
            """
            const button = arguments[0];
            window.__placeBetLoadingObserved = false;
            const check = () => {
                if (button.classList.contains('PlaceBetButtonPlacing') ||
                    button.textContent.includes('Placing')) {
                    window.__placeBetLoadingObserved = true;
                }
            };
            check();
            window.__placeBetObserver = new MutationObserver(check);
            window.__placeBetObserver.observe(button, {
                attributes: true,
                childList: true,
                subtree: true
            });
            """,
            button,
        )

    def place_bet(self) -> None:
        self.find_element(self.PLACE_BET_BUTTON, clickable=True).click()

    def wait_for_loading_state(self) -> None:
        WebDriverWait(self.driver, self.timeout, poll_frequency=0.05).until(
            lambda driver: driver.execute_script("return window.__placeBetLoadingObserved === true;")
        )
        self.driver.execute_script(
            "window.__placeBetObserver?.disconnect(); delete window.__placeBetObserver;"
        )
