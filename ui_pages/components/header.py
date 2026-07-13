from selenium.webdriver.common.by import By

from ui_pages.components.base_component import BaseComponent
from ui_pages.components.value_parsers import amount_from_text


class Header(BaseComponent):
    """Top application header with the user's available balance."""

    BALANCE = (By.XPATH, '//*[@id="header-balance"]/span[2]')

    def balance(self):
        return amount_from_text(self.find_element(self.BALANCE).text)
