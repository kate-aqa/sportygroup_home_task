from decimal import Decimal
from urllib.parse import urlencode

from config import config
from ui_pages.base_page import BasePage
from ui_pages.components.bet_slip import BetSlip
from ui_pages.components.header import Header
from ui_pages.components.match_list import MatchList
from ui_pages.components.success_modal import SuccessModal


class Dashboard(BasePage):
    """Page object for the application dashboard."""

    def __init__(self, driver):
        super().__init__(driver)
        if not config.user_id:
            raise ValueError("USER_ID is not set in the .env file")
        query = urlencode({"user-id": config.user_id})
        self.url = f"{config.hosts.GUI_FRONTEND}?{query}"
        self.header = Header(driver, self.timeout)
        self.match_list = MatchList(driver, self.timeout)
        self.bet_slip = BetSlip(driver, self.timeout)
        self.success_modal = SuccessModal(driver, self.timeout)

    def open(self) -> None:
        self.driver.get(self.url)
        self.match_list.wait_until_loaded()

    def balances(self) -> tuple[Decimal, Decimal]:
        return self.header.balance(), self.bet_slip.balance()

    def wait_for_balances_loaded(self, expected: Decimal) -> tuple[Decimal, Decimal]:
        def balances_are_loaded(_driver):
            balances = self.balances()
            return balances if balances == (expected, expected) else False

        return self.wait.until(
            balances_are_loaded,
            message=f"Header and bet slip balances did not become {expected}",
        )

    def wait_for_balance(self, expected: Decimal) -> tuple[Decimal, Decimal]:
        def balances_are_updated(_driver):
            balances = self.balances()
            return balances if balances == (expected, expected) else False

        return self.wait.until(
            balances_are_updated,
            message=f"Balances did not become {expected}",
        )
