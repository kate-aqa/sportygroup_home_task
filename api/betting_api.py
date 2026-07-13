from typing import Literal

from requests import Response

from api.base_api import BaseApi
from config import config


class BettingApi(BaseApi):
    """API client for matches, balance, and single-bet placement."""

    def __init__(self) -> None:
        if not config.user_id:
            raise ValueError("USER_ID is not set in the .env file")
        super().__init__(base_url=config.hosts.API)
        self.headers = {"x-user-id": config.user_id}

    def get_matches(self) -> Response:
        return self.s.get("/api/matches", headers=self.headers)

    def get_balance(self) -> Response:
        return self.s.get("/api/balance", headers=self.headers)

    def place_bet(
        self,
        match_id: str,
        selection: Literal["HOME", "DRAW", "AWAY"],
        stake: float,
    ) -> Response:
        payload = {
            "matchId": match_id,
            "selection": selection,
            "stake": stake,
        }
        return self.s.post("/api/place-bet", json=payload, headers=self.headers)

    def reset_balance(self) -> Response:
        return self.s.post("/api/reset-balance", headers=self.headers)
