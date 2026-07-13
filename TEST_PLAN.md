# Single Bet Placement Test Plan

## Critical Priority Scenarios

### SBP-01: Successful Single Bet Placement (Happy Path)

**Priority:** Critical

**Risk Rationale:** Core revenue-generating path. If the primary transaction engine fails to execute a valid bet, deduct funds, and render a receipt, the system fails its core business purpose.

**Steps:**

1. Log into the desktop web application (ensuring a valid session and balance, e.g., €50.00).
2. Navigate to the upcoming Football match list.
3. Click on the HOME (1) odds button for a specific match.
4. Verify the right-side fixed bet slip displays the correct match, selection, and static odds.
5. Enter a valid stake of €10.00 into the stake input field.
6. Verify the potential payout calculates accurately based on the formula: $\text{Stake} \times \text{Odds}$.
7. Click the Place Bet button.

**Expected Result:**

- The Place Bet button immediately transitions into a loading state displaying "Placing...".
- The API returns a 200 OK response.
- The user's available balance is decremented exactly by €10.00.
- A success receipt modal appears displaying: Unique Bet ID, Match Details, Selection (HOME), Stake (€10.00), Odds at placement, computed Potential Payout, and a Placement Timestamp.
- Closing the receipt returns the user to the main flow with an empty bet slip.

## High Priority Scenarios

### SBP-02: Stake Limit Boundaries - BVA (Boundary Condition)

**Priority:** High

**Risk Rationale:** Financial and regulatory risk. Financial limits must be strictly enforced at both the UI and API levels to prevent massive liabilities (exceeding max stake) or unprofitable transactions (below min stake).

**Steps:**

1. Select an outcome (e.g., DRAW (X)) to populate the bet slip.
2. Input a stake of €0.99 (Below Minimum Boundary) and attempt to place the bet.
3. Input a stake of €1.00 (Minimum Boundary) and attempt to place the bet.
4. Input a stake of €100.00 (Maximum Boundary) and attempt to place the bet.
5. Input a stake of €100.01 (Above Maximum Boundary) and attempt to place the bet.

**Expected Result:**

- €0.99: UI blocks placement and displays the minimum copy error: "Minimum stake is €1.00". API rejects with 422 if bypassed.
- €1.00: Bet is successfully placed; receipt is generated.
- €100.00: Bet is successfully placed; receipt is generated.
- €100.01: UI blocks placement and displays the maximum copy error: "Maximum stake is €100.00". API rejects with 422 if bypassed.

### SBP-03: Insufficient Balance Enforcement (Negative / Validation Case)

**Priority:** High

**Risk Rationale:** Credit risk. Allowing users to wager money they do not possess results in immediate financial deficits and compliance failures for the bookmaker.

**Steps:**

1. Check the user's available balance via the system (e.g., balance reads €20.00).
2. Select an outcome to populate the bet slip.
3. Input a stake of €20.01 (Balance + €0.01).
4. Attempt to submit the bet.

**Expected Result:**

- The system blocks the bet placement transaction.
- The UI displays the exact error message: "Insufficient balance".
- The API returns an error status class of 422 (Semantic validation failure) if forced manually.

### SBP-04: API Security and User Context Verification (Negative Case)

**Priority:** High

**Risk Rationale:** Security and authentication risk. If the backend accepts payloads without validated identity tags, malicious actors could forge transactions or place bets on behalf of other accounts.

**Steps:**

1. Using an API testing tool, craft a valid `POST /api/place-bet` JSON payload (correct `matchId`, selection, and stake).
2. Omit the `x-user-id` header entirely from the request.
3. Send the request.
4. Repeat the request using an invalid/empty string format for `x-user-id`.

**Expected Result:**

- The API immediately rejects the request with a 401 Unauthorized status code.
- No bet state is altered, and no balance deductions occur.

## Medium Priority Scenarios

### SBP-05: Single Selection State Replacement (Validation / UX Case)

**Priority:** Medium

**Risk Rationale:** Customer dispute and UX integrity risk. Since multi-bets are explicitly out of scope, the application must perfectly enforce a single-item stack to prevent unexpected financial outcomes for the user.

**Steps:**

1. Click on HOME (1) for Match A. Confirm Match A details populate the right-side bet slip.
2. Click on AWAY (2) for the same Match A.
3. Click on DRAW (X) for a completely different match (Match B).

**Expected Result:**

- Step 2: The bet slip instantly clears the HOME selection and replaces it entirely with the AWAY selection for Match A.
- Step 3: The bet slip clears Match A entirely, leaving only the Match B DRAW selection active. The bet slip never allows more than one active selection at a time.

### SBP-06: Error Modal Recovery & "Rebet" Interaction (Negative / Recovery Path)

**Priority:** Medium

**Risk Rationale:** Resilience and recovery path risk. If an unexpected server event occurs, a broken recovery loop can result in user frustration or duplicate submissions if the state doesn't clear properly.

**Steps:**

1. Setup a valid selection and stake, then simulate a backend disruption (e.g., inject a 500 Unexpected Server Failure response).
2. Click Place Bet.
3. Verify the "Something went wrong" modal appears.
4. Click the primary Rebet action button inside the modal.

**Expected Result:**

- The error modal displays the title "Something went wrong" and offers Rebet, Close, and 'X' options.
- Clicking Rebet must close the modal and instantly retry the execution payload to `POST /api/place-bet` using the same stake and selections.

### SBP-07: Stake Decimal Precision Constraints (Boundary Condition)

**Priority:** Medium

**Risk Rationale:** Financial fragmentation risk. Rejecting improper formats prevents micro-rounding errors on the server side that could lead to systemic balance discrepancies over millions of processed transactions.

**Steps:**

1. Select an outcome on the bet slip.
2. Enter a stake with three decimal places: €10.123.
3. Attempt to submit the bet.

**Expected Result:**

- The UI input field blocks the entry of the third decimal digit, or the placement button is disabled.
- If forced to the backend API, the request returns a 422 error status signifying invalid numeric precision.
