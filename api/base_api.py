
import logging

from api.base_session import BaseSession
from config import config


class BaseApi:
    """Base class for API clients that creates and configures an HTTP session."""

    def __init__(self, base_url: str):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.base_url = base_url
        self.s = BaseSession(
            host=self.base_url,
            verify_tls=True,
            timeout=config.api_request_timeout,
        )

    def close(self) -> None:
        self.s.close()
