import logging
from urllib.parse import urljoin

import requests
from requests import Response


class BaseSession:
    """HTTP session with shared host, TLS verification, and request timeout."""

    def __init__(self, host: str, verify_tls: bool = True, timeout: int = 10):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.host = host
        self.verify_tls = verify_tls
        self.timeout = timeout
        self._session = requests.Session()

    def _request(self, method: str, endpoint: str, **kwargs) -> Response:
        url = urljoin(self.host, endpoint)
        kwargs.setdefault("verify", self.verify_tls)
        kwargs.setdefault("timeout", self.timeout)
        self.logger.debug("%s url: %s", method, url)
        response = self._session.request(method=method, url=url, **kwargs)
        self.logger.debug("%s result: %s", method, response.status_code)
        return response

    def get(self, endpoint: str, params=None, **kwargs) -> Response:
        return self._request("GET", endpoint, params=params, **kwargs)

    def post(self, endpoint: str, data=None, json=None, **kwargs) -> Response:
        return self._request("POST", endpoint, data=data, json=json, **kwargs)

    def patch(self, endpoint: str, data=None, **kwargs) -> Response:
        return self._request("PATCH", endpoint, data=data, **kwargs)

    def put(self, endpoint: str, data=None, json=None, **kwargs) -> Response:
        return self._request("PUT", endpoint, data=data, json=json, **kwargs)

    def delete(self, endpoint: str, data=None, **kwargs) -> Response:
        return self._request("DELETE", endpoint, data=data, **kwargs)

    def close(self) -> None:
        self._session.close()
