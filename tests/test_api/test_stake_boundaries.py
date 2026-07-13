import pytest

from api.betting_api import BettingApi


@pytest.mark.parametrize(
    ("stake", "expected_status"),
    [
        pytest.param(0.99, 422, id="below-minimum"),
        pytest.param(1.00, 200, id="minimum"),
        pytest.param(100.00, 200, id="maximum"),
        pytest.param(100.01, 422, id="above-maximum"),
    ],
)
def test_place_bet_stake_boundaries(
    betting_api: BettingApi,
    upcoming_match_id: str,
    stake: float,
    expected_status: int,
    reset_balance: dict,
):
    """Enforce critical min/max stake rules at the API layer where UI limits cannot be bypassed."""

    response = betting_api.place_bet(
        match_id=upcoming_match_id,
        selection="DRAW",
        stake=stake,
    )

    assert response.status_code == expected_status, response.text

    if expected_status == 200:
        receipt = response.json()
        assert receipt["matchId"] == upcoming_match_id
        assert receipt["selection"] == "DRAW"
        assert receipt["stake"] == pytest.approx(stake)
        assert receipt["currency"] == "EUR"
        assert receipt["message"]
        assert receipt["odds"] > 0
        assert receipt["payout"] == pytest.approx(stake * receipt["odds"])
        assert receipt["balance"] >= 0
