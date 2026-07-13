# SportyGroup QA Automation Home Task

Automated API and desktop web UI tests for the single-bet placement flow.

The project covers:

- football pre-match selection and single-bet placement;
- stake boundary validation;
- available balance and potential payout checks;
- successful bet receipt validation;
- API and UI behavior for the same user context.

## Technology stack

- Python 3.12
- pytest
- Requests
- Selenium WebDriver
- Google Chrome
- python-dotenv

## Prerequisites

Install the following software before running the tests:

- Python 3.12
- Google Chrome
- Git

Selenium Manager resolves the compatible ChromeDriver automatically.

## Project setup

Create and activate a virtual environment from the project root:

```bash
python3.12 -m venv venv
source venv/bin/activate
```

Upgrade the packaging tools and install the project dependencies:

```bash
python -m ensurepip --upgrade
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Verify that the virtual environment is active:

```bash
python -c "import sys; print(sys.executable)"
```

The printed path should end with:

```text
sportygroup_home_task/venv/bin/python
```

## Environment configuration

Create a local `.env` file based on `.env.example`:

```bash
cp .env.example .env
```

Configure it with your assigned user ID:

```dotenv
USER_ID=<your-user-id>
HEADLESS=false
```

Environment variables:

| Variable | Required | Default | Description |
|---|---:|---:|---|
| `USER_ID` | Yes | — | User context used by both the API and UI tests. |
| `HEADLESS` | No | `true` | Runs Chrome without a visible browser window. Set it to `false` for local debugging. |

The UI receives the user context through the `user-id` query parameter. API requests use
the `x-user-id` header. Both are configured automatically from `USER_ID`.

The local `.env` file is ignored by Git and must never be committed.

## Running the tests

Run the complete test suite:

```bash
python -m pytest -v
```

Run only API tests:

```bash
python -m pytest tests/test_api -v
```

Run only UI tests:

```bash
python -m pytest tests/test_ui -v
```

Run the stake boundary test:

```bash
python -m pytest tests/test_api/test_stake_boundaries.py -v
```

Run the single-bet UI test with a visible browser:

```bash
HEADLESS=false python -m pytest tests/test_ui/test_single_bet.py -v
```

Run one parameterized boundary case:

```bash
python -m pytest \
  "tests/test_api/test_stake_boundaries.py::test_place_bet_stake_boundaries[below-minimum]" \
  -v
```

## Test coverage

### API

- `POST /api/place-bet` successful HOME selection with a valid stake.
- Stake below the minimum: `€0.99` → `422`.
- Minimum stake: `€1.00` → `200`.
- Maximum stake: `€100.00` → `200`.
- Stake above the maximum: `€100.01` → `422`.
- Receipt fields, odds, payout, currency, and resulting balance.

### UI

- Loading the upcoming football match list.
- Selecting the HOME outcome from the first upcoming match.
- Match, market, and static odds displayed in the bet slip.
- Entering a valid `€10.00` stake.
- Potential payout calculation.
- `Placing...` loading state.
- Balance update after placement.
- Success receipt details.
- Closing the receipt and returning to an empty bet slip.

## Project structure

```text
sportygroup_home_task/
├── api/
│   ├── base_api.py
│   ├── base_session.py
│   └── betting_api.py
├── config/
│   └── config.py
├── tests/
│   ├── conftest.py
│   ├── test_api/
│   │   ├── test_place_bet.py
│   │   └── test_stake_boundaries.py
│   └── test_ui/
│       └── test_single_bet.py
├── ui_pages/
│   ├── base_ui_object.py
│   ├── base_page.py
│   ├── dashboard.py
│   └── components/
│       ├── base_component.py
│       ├── bet_slip.py
│       ├── header.py
│       ├── match_list.py
│       ├── success_modal.py
│       └── value_parsers.py
├── .env.example
├── pytest.ini
├── requirements.txt
└── Feature_Specification.pdf
```

## Architecture

API tests use `BettingApi`, which is built on top of a shared `BaseSession`. The session
provides a base URL, TLS verification, a default request timeout, and consistent HTTP
method handling.

The UI layer follows the Page Object and Page Component patterns:

```text
BaseUiObject
├── BasePage
│   └── Dashboard
└── BaseComponent
    ├── Header
    ├── MatchList
    ├── BetSlip
    └── SuccessModal
```

`Dashboard` composes reusable components while `BaseUiObject` provides the shared
Selenium waits and element lookup methods.

Pytest fixtures manage the API client, browser lifecycle, dashboard page object, and
balance reset setup.

## Important test behavior

These are integration tests against a shared remote environment. Successful placement
tests create real test bets and can change the balance associated with `USER_ID`.

The suite contains assertions linked to known product defects using comments such as
`BUG-001`. These assertions are intentionally kept active as regression checks and may
cause tests to fail until the corresponding product defects are fixed.

Do not run state-changing tests in parallel with the same `USER_ID`.

## PyCharm

Select the project virtual environment as the Python interpreter:

```text
<project-root>/venv/bin/python
```

For pytest Run/Debug configurations, use the project root as the working directory and
enable both options:

- Add content roots to `PYTHONPATH`
- Add source roots to `PYTHONPATH`
