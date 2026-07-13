import pytest

from api.betting_api import BettingApi


def test_place_home_bet_returns_200(
    betting_api: BettingApi,
    upcoming_match_id: str,
    reset_balance: dict,
):
    """Validate the success API contract separately for fast feedback and clear fault isolation."""

    response = betting_api.place_bet(
        match_id=upcoming_match_id,
        selection="HOME",
        stake=10.00,
    )

    assert response.status_code == 200, response.text
    receipt = response.json()
    assert receipt["matchId"] == upcoming_match_id
    assert receipt["selection"] == "HOME"
    assert receipt["stake"] == pytest.approx(10.00)
    assert receipt["currency"] == "EUR"
    assert receipt["message"]
    assert receipt["odds"] > 0
    assert receipt["payout"] == pytest.approx(receipt["stake"] * receipt["odds"])
    assert receipt["balance"] == pytest.approx(reset_balance["balance"] - 10.00)
