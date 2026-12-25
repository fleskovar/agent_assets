# BDD in Python

**Recommendation: `pytest-bdd`.** Scenarios become pytest tests. They use the same fixtures,
markers, plugins, coverage and reports as the other tests. One command runs all.

| | `pytest-bdd` | `behave` |
| --- | --- | --- |
| Runner | pytest | Its own |
| Shared state | pytest fixtures | A `context` object |
| Parallel | `pytest-xdist` | `--jobs` |
| `async` steps | **Not run, and the test passes.** See below | Yes |
| Select it when | The project uses pytest | The scenarios are a separate product, for example for a deployed system, or most steps are `async` |

Do not use both in one project. `radish-bdd` and `lettuce` are not recommended.
Checked in December 2026 with pytest-bdd 9.0.1, behave 1.3.3 and pytest 9.2.

## Set up pytest-bdd

```
features/late_fees.feature
tests/acceptance/
  conftest.py            # steps and fixtures that features share
  test_late_fees.py      # binds one feature file
```

```python
from pytest_bdd import given, parsers, scenarios, then, when

scenarios("../../features/late_fees.feature")


@given(parsers.parse("an invoice that is {days:d} days overdue"), target_fixture="invoice")
def overdue_invoice(days):
    return an_invoice(days_overdue=days)


@when("fees are assessed", target_fixture="fee")
def assess(invoice):
    return assess_late_fee(invoice)


@then(parsers.parse("the fee is {expected:d}"))
def fee_is(fee, expected):
    assert fee == expected
```

## Traps that make a red scenario look green

1. **A feature file that no test binds never runs, and nothing tells you.** Bind the folder:
   `scenarios("../../features")`. `trace.py --results` also reports these as `NOT RUN`.
2. **An `async def` step does not run.** The test passes with only a warning. Write a normal
   function that calls `asyncio.run(...)`. Make pytest fail on the warning. It needs both
   lines: `filterwarnings = ["error::RuntimeWarning",
   "error::pytest.PytestUnraisableExceptionWarning"]`.
3. **`pytest -m "FR-001"` selects by exact tag.** It does not include `FR-001.1`, unless the
   feature also has `@FR-001`.

## Requirement IDs

Gherkin tags become pytest markers. `@FR-001.1` works without changes, also in
`pytest -m "FR-001.1"`. For a test that is not Gherkin, use one marker with the ID:

```python
@pytest.mark.req("NFR-001")
def test_assesses_ten_thousand_invoices_in_two_seconds(): ...
```

With `--strict-markers`, each tag must be registered. Do that from the feature files, not by
hand:

```python
# conftest.py at the root of the project
import pathlib, re

def pytest_configure(config):
    config.addinivalue_line("markers", "req(id): the requirement that this test proves")
    for f in pathlib.Path("features").rglob("*.feature"):
        for tag in set(re.findall(r"(?<!\S)@(\S+)", f.read_text(encoding="utf-8"))):
            config.addinivalue_line("markers", f"{tag}: from a feature file")
```

## Commands

```bash
pytest --junitxml=report.xml                       # all tests, and the report for trace.py
pytest -m "FR-001.1"                               # the tests of one requirement
pytest --generate-missing --feature features tests # steps and scenarios that have no code
behave --junit --junit-directory reports           # the report for trace.py, with behave
```

`--generate-missing` can report steps of a `Scenario Outline` as missing when they exist,
because it does not fill in the `<values>`.
