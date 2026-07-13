# Single Bet Placement Bug Reports

## BUG-001: Incorrect Potential Payout Calculation on Success Receipt

**Severity:** Critical

### Reproduction Steps

1. Log into the system and navigate to the upcoming football match list.
2. Select an outcome for a match (e.g., Tottenham vs Chelsea).
3. Enter a Stake of €10.00 for Odds of 2.15 in the Bet Slip.
4. Click the "Place Bet" button and wait for the successful processing state.
5. Review the "Potential Payout" value on the success receipt modal.

### Expected Result

The Potential Payout should be mathematically accurate and equal €21.50, calculated as Stake × Odds.

### Actual Result

The Potential Payout displays an incorrect amount of €20.00.

### Business Impact

Users are presented with false information regarding their potential winnings, which will lead to a high volume of customer complaints, immediate loss of trust in the platform, and severe reputational risk for the business.

### Evidence

![BUG-001: Incorrect payout on the success receipt](docs/evidence/bug-001-002-success-receipt.png)

## BUG-002: Missing Mandatory "Selection" Field on Success Receipt

**Severity:** Medium

### Reproduction Steps

1. Log into the system and navigate to the upcoming football match list.
2. Select a specific outcome (HOME, DRAW, or AWAY) for any match.
3. Enter a valid stake amount and click "Place Bet".
4. Verify the presence of all required data fields on the success receipt modal once it renders.

### Expected Result

According to the functional requirements (Section 2.4), the receipt must display the "Selection" field to confirm the user's chosen outcome.

### Actual Result

The "Selection" field is completely missing from the receipt UI.

### Business Impact

The user lacks visual confirmation of their specific bet choice on the final screen, which creates UX confusion and significantly complicates dispute resolution for the customer support team.

### Evidence

![BUG-002: Selection is missing from the success receipt](docs/evidence/bug-001-002-success-receipt.png)

## BUG-003: User Balance Is Not Deducted After Successfully Placing a Bet

**Severity:** Critical

### Reproduction Steps

1. Log into the system and note the current available user balance (e.g., €150.00).
2. Open the upcoming football match list and select any outcome.
3. In the Bet Slip, enter a Stake of €100.00 (the maximum allowed stake according to the business rules).
4. Click the "Place Bet" button and wait for the Success Receipt modal to appear.
5. Close the receipt and check the updated available balance in the UI, or verify it through the `GET /api/balance` endpoint.

### Expected Result

Upon successful bet placement, the stake amount (€100.00) must be immediately deducted from the user's available balance.

### Actual Result

The user's balance remains entirely unchanged after the system successfully accepts the bet and generates the receipt.

### Business Impact

This is a critical financial vulnerability. Users are able to place bets without actually spending their own funds (an infinite money exploit), which would lead to colossal direct financial losses for the company if released to production.

### Evidence

Bet slip and balance before placement:

![BUG-003: Balance and stake before placement](docs/evidence/bug-003-before-bet.png)

Successful receipt:

![BUG-003: Successful receipt](docs/evidence/bug-003-success-receipt.png)

Balance after placement:

![BUG-003: Balance remains unchanged](docs/evidence/bug-003-balance-after.png)

## BUG-004: API Returns Incorrect Currency ("USD" Instead of "EUR") in Successful Bet Response

**Severity:** Medium

### Reproduction Steps

1. Send a valid `POST /api/place-bet` request (e.g., with stake `1.0` or `100.0`).
2. Observe the `currency` field in the `200 OK` JSON response.
3. Verify the behavior in the UI after a successful bet.

### Expected Result

According to the backend API documentation (Section 5.3), the response must strictly contain:

```json
{
  "currency": "EUR"
}
```

### Actual Result

The API returns `"currency": "USD"` in the successful response payload.

### Business Impact

There is no direct impact on the end user, as the UI currently displays the correct currency (EUR) regardless of the API response. However, returning the wrong currency code violates the API contract and poses a risk to system integrity if downstream services, accounting databases, or analytics pipelines consume this response payload.

### Evidence

Request 1:

```json
{
  "matchId": "premier-league-manutd-chelsea",
  "selection": "DRAW",
  "stake": 1.0
}
```

Response 1:

```json
{
  "message": "Bet placed successfully",
  "matchId": "premier-league-manutd-chelsea",
  "selection": "DRAW",
  "stake": 1,
  "odds": 3.1,
  "payout": 3.1,
  "balance": 119,
  "currency": "USD"
}
```

Request 2:

```json
{
  "matchId": "premier-league-manutd-chelsea",
  "selection": "DRAW",
  "stake": 100.0
}
```

Response 2:

```json
{
  "message": "Bet placed successfully",
  "matchId": "premier-league-manutd-chelsea",
  "selection": "DRAW",
  "stake": 100,
  "odds": 3.1,
  "payout": 310,
  "balance": 20,
  "currency": "USD"
}
```

## BUG-005: POST /api/reset-balance Returns Successful Response but Does Not Persist the Updated Balance

**Severity:** High

**Environment:** QA — `https://qae-assignment-tau.vercel.app/`

### Reproduction Steps

1. Ensure the user has a current balance of €120.00 (precondition).
2. Execute `GET /api/balance` with the `x-user-id: <valid-user-id>` header and verify the balance is €120.00.
3. Execute `POST /api/reset-balance` using the exact same `x-user-id`.
4. Observe the `200 OK` response payload.
5. Re-execute `GET /api/balance` with the same `x-user-id`.
6. Open the UI at `https://qae-assignment-tau.vercel.app/?user-id=<same-valid-user-id>` and check the balance in the header and bet slip.

### Expected Result

According to the specification for `POST /api/reset-balance`, the response body and persisted state must be consistent after the reset. The subsequent `GET /api/balance` and the UI should both return and display the new reset balance (e.g., €125.50).

### Actual Result

The reset endpoint returns a false-positive success response:

```json
{
  "message": "Balance reset successfully",
  "balance": 125.5,
  "currency": "EUR"
}
```

However, the subsequent GET request and the UI still return the old un-reset balance of €120.00.

### Business Impact

The reset endpoint returns a false-positive success state, breaking test isolation entirely. Automated UI and API test pipelines cannot rely on the reset fixture, leading to cascading false-negative test failures, such as boundary cases failing due to insufficient funds from previous test runs.

### Additional Investigation Notes

- Both the API client and browser send the exact same `x-user-id`.
- Delayed verification 10 seconds later still returns €120.00.
- Response headers show `X-Vercel-Cache: MISS`, ruling out stale cache issues.
- Likely cause: the endpoint successfully fetches the configured initial balance (€125.50) to return in the response but fails to commit it to persistent storage, or writes it to an incorrect user key/data source.

## BUG-006: System Allows Placing Bets on "PAST" Matches

**Severity:** Critical

### Reproduction Steps

1. Log into the application and navigate to the match list.
2. Locate matches that are explicitly labeled as "PAST" (e.g., Ajax vs PSV from Mon 02 Mar).
3. Click an odds button for one of these past matches.
4. In the Bet Slip, enter a valid stake amount (e.g., €10.00).
5. Click the "Place Bet" button.

### Expected Result

According to the Feature Overview and Business Rules, the platform must support upcoming/pre-match events only. Past matches should either not be rendered in the UI, or their odds buttons must be strictly disabled. The backend API must reject any bet placement attempt for a match ID that has already started or finished.

### Actual Result

The UI allows the selection of odds for past matches, and the system successfully processes the transaction, displaying a "Bet Placed Successfully!" receipt modal.

### Business Impact

This is a catastrophic financial and security vulnerability (past posting fraud). Allowing users to wager on matches where the outcome is already known results in guaranteed, unbounded financial losses for the bookmaker.

### Evidence

Past match selected in the bet slip:

![BUG-006: PAST match can be selected](docs/evidence/bug-006-past-match-selection.png)

Successful placement receipt:

![BUG-006: Bet on a PAST match is accepted](docs/evidence/bug-006-past-match-receipt.png)

## BUG-007: API Allows Bet Placement Exceeding Available Balance, Resulting in a Negative Persisted Balance

**Severity:** Critical

### Reproduction Steps

1. Execute `GET /api/balance` to verify the user's current available balance (e.g., €80.00).
2. Send a `POST /api/place-bet` request using the same user context.
3. In the request body, provide a valid `matchId`, selection, and stake strictly higher than the available balance (e.g., €80.01). Ensure the stake is within the global €1.00–€100.00 limits.
4. Observe the HTTP response status and payload.
5. Execute another `GET /api/balance` request to verify the persisted state.

### Expected Result

According to the Validation Rules (Section 4.1), the API must reject the transaction as insufficient balance. The expected response is a `422` semantic validation failure, and the persisted user balance must remain unchanged at €80.00.

### Actual Result

The API returns a `200 OK` response and processes the bet. The user's account drops to a negative value of -€0.01, which is persisted in the system and confirmed through the subsequent GET request.

The place-bet response also incorrectly returns `"currency": "USD"`, which is tracked separately in BUG-004.

### Business Impact

This is a catastrophic financial vulnerability. The absence of server-side balance validation allows users to wager funds they do not possess, effectively betting on credit. This creates an immediate negative liability for the bookmaker and opens the platform to severe financial exploitation.

### Evidence

Initial state — `GET /api/balance`:

```json
{
  "balance": 80,
  "currency": "EUR"
}
```

Request body — `POST /api/place-bet`:

```json
{
  "matchId": "premier-league-manutd-chelsea",
  "selection": "HOME",
  "stake": 80.01
}
```

Response payload — `200 OK`:

```json
{
  "message": "Bet placed successfully",
  "matchId": "premier-league-manutd-chelsea",
  "selection": "HOME",
  "stake": 80.01,
  "odds": 2.45,
  "payout": 196.02,
  "balance": -0.01,
  "currency": "USD"
}
```

Persisted state — `GET /api/balance`:

```json
{
  "balance": -0.01,
  "currency": "EUR"
}
```
