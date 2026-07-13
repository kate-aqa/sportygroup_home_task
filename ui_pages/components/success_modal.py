from decimal import Decimal

from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as ec

from ui_pages.components.base_component import BaseComponent
from ui_pages.components.value_parsers import amount_from_text, odds_from_text


class SuccessModal(BaseComponent):
    """Successful bet receipt modal with the placement details."""

    MODAL = (By.CSS_SELECTOR, ".modalPanel")
    TITLE = (By.CSS_SELECTOR, ".modalPanel .modalTitle")
    BET_ID = (By.ID, "modal-success-bet-id")
    MATCH = (By.ID, "modal-success-match")
    STAKE = (By.ID, "modal-success-stake")
    ODDS = (By.ID, "modal-success-odds")
    SELECTION = (By.ID, "modal-success-selection")
    PAYOUT = (By.ID, "modal-success-payout")
    TIMESTAMP = (By.ID, "modal-success-placed-at")
    CLOSE_BUTTON = (By.ID, "modal-success-close")
    CLOSE_X = (By.ID, "modal-success-close-x")

    def wait_until_visible(self) -> None:
        self.wait.until(ec.visibility_of_element_located(self.MODAL))

    def title(self) -> str:
        return self.find_element(self.TITLE).text

    def bet_id(self) -> str:
        return self.find_element(self.BET_ID).text.strip()

    def match_text(self) -> str:
        return self.find_element(self.MATCH).text

    def stake(self) -> Decimal:
        return amount_from_text(self.find_element(self.STAKE).text)

    def odds(self) -> Decimal:
        return odds_from_text(self.find_element(self.ODDS).text)

    def selection(self) -> str:
        return self.find_element(self.SELECTION).text.strip()

    def payout(self) -> Decimal:
        return amount_from_text(self.find_element(self.PAYOUT).text)

    def timestamp(self) -> str:
        return self.find_element(self.TIMESTAMP).text.strip()

    def text(self) -> str:
        return self.find_element(self.MODAL).text

    def close(self) -> None:
        self.find_element(self.CLOSE_BUTTON, clickable=True).click()
        self.wait.until(ec.invisibility_of_element_located(self.MODAL))
