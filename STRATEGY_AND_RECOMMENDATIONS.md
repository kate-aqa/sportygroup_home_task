# Strategy & Recommendations

## Why These Two Tests Were Selected for Automation

The automation scope prioritizes two scenarios that provide the highest combined value in terms of business risk coverage, functional confidence, execution speed, and fault isolation:

1. **TS-01 — Successful Single Bet Placement (E2E UI Happy Path)**
2. **TS-02 — Stake Limit Boundaries (API Boundary Validation)**

Together, these tests cover both the platform's primary revenue-generating customer journey and its most important server-side financial controls. They also follow the Testing Pyramid by keeping one essential end-to-end browser test while moving detailed business-rule validation to the faster and more stable API layer.

### TS-01 — Successful Single Bet Placement

#### Why It Was Selected

This scenario represents the core business journey of the product. The platform fails its primary purpose if a customer cannot select a football outcome, enter a valid stake, place a bet, and receive confirmation.

Automating this scenario provides confidence that the main frontend and backend components work together from the user's perspective, including:

- loading the upcoming football match list;
- selecting an outcome;
- updating the bet slip state;
- displaying the selected match, market, and static odds;
- accepting a valid stake;
- calculating the potential payout;
- displaying the placement loading state;
- processing the bet;
- updating the available balance;
- rendering the success receipt;
- clearing the bet slip after the receipt is closed.

This is the most valuable UI automation candidate because it verifies integration across the complete customer-facing flow rather than testing an isolated visual element.

#### Why Explicit API Validation Was Separated

Strict backend response and payload validation was extracted into a dedicated API test instead of being embedded in the UI scenario. Combining detailed API assertions with browser automation would mix test responsibilities and work against the Testing Pyramid.

The separation provides:

- **Faster feedback:** backend contract failures are detected by a lightweight API test without waiting for browser startup and rendering.
- **Clearer fault isolation:** if the API test passes but the UI test fails, the problem is more likely related to frontend rendering, browser interaction, or client-side state management.
- **Lower flakiness:** API assertions are not affected by animations, loading delays, responsive layout, or browser-specific behavior.
- **Simpler maintenance:** API contract changes and UI layout changes can be handled independently.

The successful `POST /api/place-bet` API check therefore supports TS-01 but does not replace the E2E test. The API test proves that the backend contract works, while the UI test proves that a customer can complete the journey.

### TS-02 — Stake Limit Boundaries

#### Why It Was Selected

Minimum and maximum stakes are critical financial business rules. Incorrect enforcement can either block valid revenue or expose the bookmaker to unacceptable financial liability.

The selected boundary values cover both sides of each limit:

| Stake | Boundary Role | Expected API Result |
|---:|---|---:|
| €0.99 | Below minimum | 422 |
| €1.00 | Exact minimum | 200 |
| €100.00 | Exact maximum | 200 |
| €100.01 | Above maximum | 422 |

This provides high defect-detection value with a small number of parameterized cases. It verifies that the API rejects invalid values without accidentally rejecting the exact valid boundaries.

#### Why It Was Automated at the API Layer

UI input restrictions are not a security or financial control because they can be bypassed through direct HTTP requests, browser developer tools, proxies, or modified clients. The backend must independently enforce every stake rule.

API-level automation is the appropriate choice because it:

- validates the authoritative server-side rule;
- cannot be bypassed by changing the frontend;
- executes considerably faster than four equivalent browser scenarios;
- produces deterministic status-code and response validation;
- allows all boundary values to be covered through one parameterized test;
- clearly distinguishes backend validation defects from UI input behavior.

### Why the Other Candidates Were Not Selected First

The remaining scenarios are still valuable and should be considered for future automation, but they provide a lower initial return or require additional testability support:

- **Insufficient Balance Enforcement:** high business risk, but reliable automation requires deterministic balance setup and cleanup. The current reset behavior does not provide stable test isolation.
- **API Security and User Context Verification:** important negative coverage, but narrower than the financial boundary set and the primary customer journey.
- **Single Selection State Replacement:** useful UX and state-management coverage, but lower financial and operational risk than successful placement.
- **Error Modal Recovery and Rebet:** requires a reliable mechanism to inject or stub a controlled backend failure such as HTTP 500.
- **Stake Decimal Precision:** valuable validation coverage, but lower priority after the main minimum and maximum financial boundaries.

The chosen pair therefore creates a balanced first automation layer: one broad E2E confidence test and one fast, data-driven API validation test focused on critical financial rules.

## What Was Intentionally Left Manual and Why

Not every scenario outside the initial automation scope should remain permanently manual. Some areas are best covered by a combination of automation and manual testing, while others require test hooks or environment control that the current project does not provide.

The decision is based on practical factors: implementation time, required setup, stability, maintenance effort, and whether automation can provide a reliable result without duplicating what a tester can verify more effectively.

### TS-05 — Single Selection State Replacement

**Current approach:** Partially manual, with functional automation recommended as a future addition.

The functional rule is deterministic: selecting HOME, then AWAY, then an outcome from another match must always leave exactly one active selection in the bet slip. This state replacement is suitable for automation because it can be verified through stable DOM values:

- the previous match and outcome are removed;
- the new match and outcome are displayed;
- the bet slip contains one active selection only;
- the selected odds correspond to the latest action.

The visual and usability aspects are intentionally left manual:

- whether the transition flickers;
- whether buttons briefly display an incorrect state;
- whether layout elements jump or overlap;
- whether the replacement feels smooth and understandable to a user.

A tester can assess these visual qualities quickly, while a reliable visual-regression solution would require additional tooling, baseline images, and ongoing maintenance. Therefore, the business-state behavior should eventually be automated, but visual transition quality remains manual.

### TS-06 — Error Modal Recovery and Rebet

**Current approach:** Manual in the current scope; automation is recommended when controlled failure injection becomes available.

The scenario requires the test to produce a predictable backend failure and then a predictable recovery. The current environment does not provide a dedicated test endpoint, feature flag, or stub that can force the first `POST /api/place-bet` request to return `500` and allow the retry to succeed.

Automating this directly in the current Selenium E2E flow would require extra network interception or proxy infrastructure. That setup would take more time to implement and maintain than the rest of this small assignment and could make the test dependent on browser-specific behavior.

For the current scope, manual testing with browser developer tools is simpler:

1. Block or override the place-bet request.
2. Verify the "Something went wrong" modal.
3. Restore the request.
4. Verify Rebet retries with the same match, selection, and stake.
5. Verify Close and X clear the state according to the specification.

The recovery behavior itself is not inherently unsuitable for automation. Once a controlled failure mechanism exists, the following deterministic checks should be automated:

- error title and message;
- Rebet, Close, and X availability;
- retry payload preservation;
- exactly one retry request;
- successful recovery after Rebet;
- correct state cleanup after Close or X.

### TS-07 — Decimal Precision and Input Behavior

**Current approach:** Hybrid coverage.

The backend rule must be automated at the API layer. A direct request containing a stake such as `10.123` must return `422`, regardless of what the frontend allows the user to type. This is the authoritative financial validation and protects the system from modified clients or direct requests.

Stable UI rules can also be automated with normal WebDriver keyboard input, for example:

- entering `10.12` is accepted;
- attempting to enter `10.123` does not result in a valid three-decimal stake;
- the Place Bet button is disabled or a validation message is displayed;
- letters and unsupported characters are rejected.

Manual testing remains useful for broader input exploration that would be time-consuming to enumerate in the initial automation scope:

- rapid typing and deletion;
- pasting malformed values;
- multiple decimal separators;
- leading zeros;
- locale-specific comma input;
- keyboard shortcuts and mobile/alternative keyboards;
- cursor movement and editing in the middle of a value;
- the clarity and timing of validation feedback.

The reason for keeping this exploratory part manual is not that Selenium bypasses input restrictions by default. Standard `send_keys` interactions can reproduce normal keyboard input. The manual portion is retained because a person can explore many unusual input combinations and assess the quality of the feedback faster than maintaining a large browser matrix for the initial project scope.

### Exploratory and Unspecified Negative Behavior

**Current approach:** Manual by design.

Automated tests verify predefined conditions and expected outcomes. They are effective regression checks, but they do not independently question assumptions or investigate behavior outside their programmed path.

Manual exploratory testing is intentionally used to:

- investigate inconsistent or surprising states;
- combine actions in an unplanned order;
- inspect data outside the expected date or status range;
- compare UI behavior with API and specification details;
- discover missing validation rules;
- assess usability and visual clarity.

`BUG-006`, which allows betting on PAST matches, demonstrates this value. A happy-path automated test intentionally selects an upcoming match and would not discover that past events remain interactive. A tester noticed the PAST status, challenged the assumption that such matches were blocked, and attempted the transaction.

Exploratory testing should therefore remain part of every release cycle even as regression automation grows.

### Current Manual-versus-Automated Scope

| Area | Current Decision | Reason |
|---|---|---|
| Core single-bet happy path | Automated UI | Essential customer journey and broad integration coverage. |
| Stake min/max boundaries | Automated API | Critical server-side financial rules with fast parameterized coverage. |
| Single-selection replacement state | Future automation | Deterministic state rule that is suitable for reliable DOM assertions. |
| Selection transition appearance | Manual | Requires human assessment of flicker, layout, and usability. |
| Error recovery and Rebet | Manual for current scope | Controlled backend failure injection is not currently available. |
| Decimal precision API rule | Future API automation | Authoritative backend validation must reject invalid precision. |
| Input masking and unusual keyboard behavior | Manual exploratory coverage | Many combinations and qualitative feedback are faster to explore manually. |
| Exploratory negative testing | Manual | Requires investigation beyond predefined expected paths. |

This split keeps automation focused on repeatable checks where it saves execution time and prevents regressions, while manual testing covers visual quality, open-ended exploration, and scenarios that currently need disproportionate setup and maintenance effort.

## Recommendations for Scaling

### 1. Use an Exclusively Leased Test User per Parallel Session or Worker

Creating a new user for every test would add unnecessary setup and data-management overhead. A more practical approach is to assign one dedicated test user to each parallel pytest session or worker and prevent any other local or CI session from using that user at the same time.

For example:

```text
CI run
├── Worker 1 → User A
├── Worker 2 → User B
├── Worker 3 → User C
└── Worker 4 → User D
```

Tests within one worker run sequentially and may reuse the same user. Before each state-changing test, the required user state should be prepared explicitly. This includes more than setting the balance: existing bets, in-progress transactions, idempotency state, and other data that could influence the next test should also be cleared or configured.

Example state requirements:

| Scenario | Required State |
|---|---|
| Successful placement | Balance set to €50.00; previous bets cleared. |
| Stake boundaries | Balance high enough for the €100.00 valid boundary. |
| Insufficient balance | Balance set to €20.00. |
| Read-only match checks | No balance preparation required. |

#### User Leasing

At the beginning of a test session, each worker should atomically reserve an available user from a test-user pool. The lease should contain:

- CI run ID;
- worker ID;
- lease token;
- lease creation time;
- expiration time.

The combination of CI run ID and worker ID is important because different CI pipelines may execute at the same time and use identical worker names such as `gw0` or `gw1`.

The user must be released during session teardown. The lease should also have a time-to-live so that the user becomes available automatically if the test process crashes or the pipeline is cancelled before teardown runs.

A possible test-support API could provide:

```http
POST /api/test/users/lease
POST /api/test/users/{userId}/state
POST /api/test/users/release
```

Example state setup request:

```json
{
  "balance": 20.00,
  "clearBets": true,
  "clearInProgressBet": true
}
```

The lease token should be required for state changes and release operations so that one session cannot modify or release a user owned by another session.

#### Separation from Product Functionality

Test setup should not depend on the product-level `POST /api/reset-balance` endpoint. That endpoint is part of the functionality under test and can contain defects of its own, as demonstrated by BUG-005. Using it as the only setup mechanism causes one product defect to invalidate unrelated scenarios.

A dedicated test-support endpoint should prepare the state directly and return the persisted result. Tests can then use the public reset endpoint only when they specifically verify reset behavior.

This approach provides deterministic test preconditions, supports safe parallel execution, and avoids the cost and complexity of creating and deleting a separate user for every individual test.

### 2. Introduce Risk-Based CI/CD Test Execution

The automated test suite should be divided by execution purpose and business risk. This provides fast feedback for every code change while preserving deeper coverage in scheduled runs.

#### Pull Request and Deployment Validation

Every pull request and deployment candidate should run:

- fast API validation for critical business rules;
- a UI smoke test covering the most critical end-to-end flow required to confirm that the build is operational;
- the **Core Business Flows Suite**, containing stable tests for the platform's essential user journeys.

The current successful single-bet placement test is a suitable UI smoke test because it verifies that the match list loads, a selection can be added to the bet slip, the stake and payout are processed, and a receipt is displayed.

These checks should remain focused enough to provide quick feedback and should block deployment when a critical business flow fails.

#### Nightly Run: Deep Validation

The nightly pipeline should execute the **Full Regression Suite**, including:

- all API and UI functional tests;
- extended negative and recovery scenarios, including request timeouts and HTTP 500 responses;
- longer state-changing scenarios, such as placing a sequence of bets and validating balance changes after every transaction;
- stake, balance, precision, and other financial validation scenarios;
- cross-browser testing against the officially supported browser matrix.

This allows slower or more complex tests to provide comprehensive regression coverage without delaying every pull request.

#### Failure Diagnostics

When a UI test fails, the framework should automatically save:

- a screenshot showing the visible browser state;
- the page source for investigating missing, stale, or overlapping elements;
- browser console logs for identifying frontend JavaScript errors;
- network logs containing relevant HTTP requests, response statuses, and response bodies;
- a pytest HTML report or Allure report consolidating test results and diagnostic artifacts.

Diagnostic files should be attached to the CI job and retained for an agreed period. Secrets, authentication values, and personal data must be removed from network logs before publishing them as CI artifacts. This is particularly important because the current application passes `user-id` in the URL, where it may otherwise be captured in logs.

### 3. Formalize Product Contracts and Testability Requirements

The product specification should define business rules and API contracts precisely enough that developers, QA engineers, and automated tests share the same expected behavior. Ambiguous requirements currently make it harder to distinguish a product defect from an undocumented implementation decision.

The specification should clarify:

- which service is the source of truth for the user's balance and when the UI must refresh it;
- whether balance changes must be visible immediately after a successful bet and after a reset operation;
- the exact payout formula, decimal precision, and rounding rule;
- the required fields in a successful bet receipt, including selection, currency, and timestamp format;
- whether PAST matches must be disabled in the UI and rejected by the API;
- validation precedence when a stake violates more than one rule, such as both the maximum stake and available balance;
- the expected HTTP status, error code, and response schema for each validation and recovery case;
- the supported browser matrix and the acceptance criteria for loading, retry, Rebet, Close, and X interactions.

Versioned API schemas should document required request and response fields, data types, supported currencies, and reusable error codes. Contract tests can then verify these schemas independently of the UI and provide an early warning when a backend change breaks an agreed interface.

Controlled testability hooks should also be defined for scenarios that cannot be created reliably through the public product flow, such as forcing a timeout or an HTTP 500 response. These hooks must be restricted to test environments and must not change production behavior.

This recommendation complements the leased-user strategy from Recommendation 1 rather than replacing it. User leasing remains responsible for isolation between parallel sessions. Any test-support operation that prepares balance or account state must act only on the user leased to the current worker and require that worker's lease token. Product-contract tests should continue to use public endpoints when the endpoint itself is the subject under test.
