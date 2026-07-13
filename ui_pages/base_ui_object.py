import logging

from config import config
from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait


class BaseUiObject:
    """Shared Selenium behavior for pages and page components."""

    def __init__(self, driver: WebDriver, timeout: int = config.web_ui_wait_timeout):
        self.logger = logging.getLogger(config.logger_name + f".{self.__class__.__name__}")
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(
            driver,
            timeout,
            ignored_exceptions=[StaleElementReferenceException],
        )

    def find_element(
        self,
        locator,
        clickable: bool = False,
    ) -> WebElement:
        condition = ec.element_to_be_clickable if clickable else ec.presence_of_element_located
        return self.wait.until(condition(locator))

    def find_elements(self, locator) -> list[WebElement]:
        return self.wait.until(ec.presence_of_all_elements_located(locator))

    def is_element_present(self, locator, timeout: int = config.web_ui_wait_timeout) -> bool:
        try:
            wait = WebDriverWait(
                self.driver,
                timeout=timeout,
                ignored_exceptions=[StaleElementReferenceException],
            )
            wait.until(ec.visibility_of_element_located(locator)).is_displayed()
            return True
        except TimeoutException:
            return False
