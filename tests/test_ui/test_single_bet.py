from decimal import Decimal

from ui_pages.dashboard import Dashboard


def test_place_single_home_bet(dashboard: Dashboard, reset_balance: dict):
    """Cover the core revenue-generating journey end to end from selection to receipt."""

    stake = Decimal("10.00")
    # BUG-005 (known): reset returns success but does not persist the updated balance.
    initial_balance = Decimal(str(reset_balance["balance"]))

    dashboard.open()

    header_balance, bet_slip_balance = dashboard.wait_for_balances_loaded(initial_balance)
    assert header_balance == initial_balance
    assert bet_slip_balance == initial_balance

    selection = dashboard.match_list.select_first_upcoming_home_outcome()

    assert selection.home_team in dashboard.bet_slip.teams_text()
    assert selection.away_team in dashboard.bet_slip.teams_text()
    assert dashboard.bet_slip.market_text() == "Match Winner: Home"
    assert dashboard.bet_slip.odds() == selection.odds

    dashboard.bet_slip.enter_stake(stake)
    expected_payout = stake * selection.odds
    assert dashboard.bet_slip.wait_for_payout(expected_payout) == expected_payout

    dashboard.bet_slip.start_loading_state_observer()
    dashboard.bet_slip.place_bet()
    dashboard.bet_slip.wait_for_loading_state()
    dashboard.success_modal.wait_until_visible()

    expected_balance = initial_balance - stake
    # BUG-003 (known): the user balance is not deducted after a successful bet.
    assert dashboard.wait_for_balance(expected_balance) == (expected_balance, expected_balance)

    assert dashboard.success_modal.title() == "Bet Placed Successfully!"
    assert dashboard.success_modal.bet_id()
    receipt_match = dashboard.success_modal.match_text()
    assert selection.home_team in receipt_match
    assert selection.away_team in receipt_match
    assert dashboard.success_modal.stake() == stake
    assert dashboard.success_modal.odds() == selection.odds

    # BUG-001 (known): the success receipt shows an incorrect potential payout.
    assert dashboard.success_modal.payout() == expected_payout

    # BUG-002 (known): the mandatory Selection field is missing from the success receipt.
    assert dashboard.success_modal.selection().upper() == "HOME"
    assert dashboard.success_modal.timestamp()

    dashboard.success_modal.close()
    assert dashboard.bet_slip.wait_until_empty() == "Select odds to place a bet"
