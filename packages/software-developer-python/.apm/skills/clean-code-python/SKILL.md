---
name: clean-code-python
description: Idiomatic Python in the Google style for the clean-code-developer standard — frozen dataclasses instead of dicts, Protocol ports, StrEnum constants, injected clocks and config, pure domain functions with effects hoisted into the use case, single-exit functions and match expressions, comprehensions over accumulator loops, numpy/pandas/polars vectorization, pytest, ruff and mypy. Use before writing or refactoring any Python.
type: reference
theme: code-craft
best_for:
  - "Writing new Python modules to the house craft standard"
  - "Refactoring Python that works but reads badly"
  - "Choosing between a dict, a dataclass, a NamedTuple and a TypedDict"
---

## Purpose

The language-specific form of `subagents/clean-code-developer.md` for Python.
That file states the rules; this one states what they look like in Python, which
Python idioms fight them, and which tools enforce them.

Assumes Python 3.11+. Where a 3.12+ feature is materially better it is marked.

Names, imports, docstrings, line length and exceptions follow the Google Python style guide. An
existing project keeps its own style.

---

## Names

A name says what the value **is in the domain**, in full words. The wider its scope, the more
it must say.

```python
# No
def proc(d, lim=30, flag=False):
    res = [x for x in d if x.amt > lim]

# Yes
def find_large_invoices(
    invoices: Sequence[Invoice], minimum_cents: int
) -> list[Invoice]:
    return [
        invoice for invoice in invoices if invoice.amount_cents >= minimum_cents
    ]
```

| Kind | No | Yes |
| --- | --- | --- |
| Variable | `data`, `result`, `item`, `tmp`, `df2` | `overdue_invoices`, `charge_outcome` |
| Function | `process()`, `handle_data()` | `calculate_late_fee()`, `send_reminder()` |
| Boolean | `flag`, `check`, `valid` | `is_overdue`, `has_discount`, `should_retry` |
| Quantity | `timeout`, `price` | `timeout_seconds`, `price_cents`, or a `timedelta` and `Money` |
| Dictionary | `id_to_name_dict`, `lookup` | `names_by_id`, `invoices_by_customer` |
| Exception | `BadThing` | `InvoiceNotFoundError` |

- **No abbreviations, and no words with missing letters**: `cust`, `cfg`, `qty`, `cstmr_id`. The
  exceptions are the ones everybody says aloud (`id`, `url`, `http`), `np` and `pd`.
- **One letter only by convention**: `x`/`y` for coordinates, `T` for a type variable, or the
  notation of a paper or formula, with a link to it.
- **If no honest name comes, the code is wrong, not the name.** Split it.

---

## Typed containers, not dicts

**The rule:** no `dict[str, Any]` crosses a function boundary. Pick the right
container instead.

| Need | Use |
| --- | --- |
| Immutable value object, the default | `@dataclasses.dataclass(frozen=True, slots=True)` |
| Value object with validation / parsing external input | `pydantic.BaseModel` (if the project has pydantic) |
| Tiny fixed tuple with names, hashable, cheap | `NamedTuple` |
| Describing a dict you do **not** control (an external JSON shape) | `TypedDict`, at the adapter only |
| Genuine key→value collection, homogeneous values, unknown keys | `dict` — this is the legitimate case |

```python
# No — every caller guesses the keys; no tool can rename or check them
def price_order(order: dict, opts: dict = {}) -> float: ...

# Yes
@dataclasses.dataclass(frozen=True, slots=True)
class OrderLine:
    sku: str
    quantity: int
    unit_price: decimal.Decimal

@dataclasses.dataclass(frozen=True, slots=True)
class PricingOptions:
    currency: Currency = Currency.USD
    include_tax: bool = True

def price_order(
    lines: Sequence[OrderLine], options: PricingOptions
) -> Money: ...
```

`frozen=True` gives you immutability and hashability; `slots=True` gives you the
memory win and turns a typo'd attribute into an `AttributeError` instead of a
silent new field. Use both by default.

**Never a mutable default argument.** `def add_tags(tags: list[str] = [])` is a shared object
across calls. Use `None` and default inside, or `dataclasses.field(default_factory=list)`.

**Parse at the adapter.** External JSON becomes a typed object at the boundary and
the raw payload goes no further:

```python
def fetch_invoice(self, invoice_id: InvoiceId) -> Invoice:
    payload = self._client.get(f"{INVOICES_PATH}/{invoice_id}").json()
    return _to_invoice(payload)  # the only function that knows the wire shape
```

---

## Docstrings and comments

Names and types say *what*. A docstring tells the caller what the signature cannot. A comment
tells the next developer *why*.

```python
# No — repeats the signature
def cancel_invoice(invoice: Invoice, reason: str) -> CancelledInvoice:
    """Cancel invoice.

    Args:
        invoice: The invoice.
        reason: The reason.
    """

# Yes — says what a caller must know
def cancel_invoice(invoice: Invoice, reason: str) -> CancelledInvoice:
    """Cancels the invoice and refunds what was paid.

    Args:
        reason: Printed on the credit note, so the customer reads it.

    Raises:
        InvoiceLockedError: The accounting period of the invoice is closed.
    """
```

- **A docstring is mandatory for each module and class, and for each function that is public, long
  or not obvious.** Say what the signature cannot: side effects, units, limits, exceptions. One line
  is often enough. A test needs one only if its name does not say everything.
- **The first line is one sentence that ends with a period**, at most 80 characters. Then the
  sections that have something to say: `Args:`, `Returns:` (`Yields:`), `Raises:`. Use one form in a
  file, "Cancels the invoice" or "Cancel the invoice". The examples in this guide leave docstrings
  out to stay short.
- **A comment that names a block of code is the name of a function.** Extract it.
- **Never describe the code**: `# loop over the invoices`. Explain the surprise:
  `# The bank rejects more than 50 payments in one request.`

---

## Constants and enums

```python
# No
if user.role == "admin" and attempts > 3:
    lock_for(30)

# Yes
class Role(enum.StrEnum):
    ADMIN = "admin"
    VIEWER = "viewer"

MAX_LOGIN_ATTEMPTS: Final = 3
LOCKOUT: Final = datetime.timedelta(seconds=30)

if user.role is Role.ADMIN and attempts > MAX_LOGIN_ATTEMPTS:
    lock_for(LOCKOUT)
```

- `StrEnum` / `IntEnum` when the value must serialise; plain `Enum` otherwise.
- Compare enum members with `is`, not `==`.
- `Final` on module constants — mypy then rejects reassignment.
- Constants live in the module that owns them, or a `constants.py` **inside that
  package**, never one project-wide constants module.
- DataFrame column names are magic strings too: `COL_QUANTITY: Final = "quantity"`.

---

## Ports with Protocol, not ABC

`typing.Protocol` gives you dependency inversion with no inheritance and no import
from the implementation side — the adapter does not even know the port exists.

```python
# ports/clock.py
class Clock(Protocol):
    def now(self) -> datetime.datetime: ...

# ports/invoice_repo.py
class InvoiceRepository(Protocol):
    def get(self, invoice_id: InvoiceId) -> Invoice | None: ...
    def save(self, invoice: Invoice) -> None: ...
```

Use `ABC` only when you need shared implementation in the base, which is rare.
Mark protocols `@runtime_checkable` only if you actually `isinstance` them.

Keep protocols narrow — one per consumer's need. A repository with `get`, `save`,
`search`, `archive`, `count` where the use case calls `get` is four methods of
coupling.

---

## Explicit dependencies

**Collaborators in `__init__`, data in the parameters.**

```python
# No — build() has five hidden inputs and no testable step
class ReportBuilder:
    def build(self) -> Report:
        rows = self._load()              # uses self._source, self._filters
        return self._render(rows)        # uses self._template, self._locale

# Yes
class ReportBuilder:
    def __init__(self, source: RowSource, renderer: Renderer) -> None:
        self._source = source
        self._renderer = renderer

    def build(self, request: ReportRequest) -> Report:
        rows = self._source.fetch(request.filters)
        return self._renderer.render(rows, request.style)


def select_overdue(
    rows: Sequence[Row], today: datetime.date, grace: datetime.timedelta
) -> list[Row]:
    ...   # nothing hidden: the easiest thing in the codebase to test
```

If a private method never touches `self`, it is a module-level function. Move it
and test it directly.

**Ambient globals get one reference each.**

```python
# No — an untestable function; you cannot make "now" be anything
def is_expired(token: Token) -> bool:
    return token.expires_at < datetime.datetime.now(datetime.UTC)

# Yes
def is_expired(token: Token, now: datetime.datetime) -> bool:
    return token.expires_at < now
```

- `datetime.now`, `uuid4`, `random` → passed in, or behind a `Clock` / `IdSource`
  port.
- `os.environ` → read once at startup into a frozen settings dataclass, passed
  down. It appears in exactly one module.
- Loggers, sessions, HTTP clients → built in the composition root, injected.

**`functools.partial` is dependency injection for functions.** When a function
needs a collaborator but does not need a class, bind it at the composition root:

```python
charge = functools.partial(
    charge_invoice, gateway=StripeGateway(api_key), clock=SystemClock()
)
```

**Composition root**: `main.py` / `app.py` / `wiring.py`. The only module that
constructs concrete adapters and knows the whole graph. Skip DI frameworks unless
the project already has one.

---

## Functional Python

```python
# No — declare, loop, append, mutate
summaries = []
for ticket in tickets:
    if ticket.status is Status.OPEN:
        summaries.append(to_summary(ticket))

# Yes
summaries = [
    to_summary(ticket) for ticket in tickets if ticket.status is Status.OPEN
]
```

- Comprehensions and generator expressions over accumulator loops, while they stay easy to
  read. See *One line, or several?* below. Generators
  (`(...)`) when the result is consumed once or is large.
- `itertools` (`chain`, `groupby` on sorted input, `batched` in 3.12+, `islice`)
  and `functools` (`reduce` sparingly, `cache`, `partial`, `singledispatch` when
  it beats a chain of `isinstance`).
- `Sequence` / `Mapping` / `Iterable` in parameters, concrete `list` / `dict` in
  returns. A `Sequence` parameter is a compile-time promise you will not mutate it.
- Return a new object: `dataclasses.replace(invoice, status=Status.PAID)`,
  not `invoice.status = ...`.
- Structural pattern matching (`match`) is excellent for closed unions of
  dataclasses — an idiomatic Strategy dispatch with exhaustiveness you can see.
- `T | None` for "not found", and an exception for "failed". See *Exceptions*. Never `-1`, `""`
  or `{}` as a sentinel, and no result object with an `error` field.

**Where to stop.** No custom `pipe()`, no `toolz` unless already present, no
currying chains, no `reduce` where a loop reads better, no monad emulation. A
local mutable accumulator inside an otherwise pure function is fine.

### One line, or several?

"Make it one line" means "make it simple". Write one line when a reader understands it on
the first read, from left to right, and it fits the line length of the project.

```python
# One line is right: each of these says one thing. A loop would only hide it.
overdue_invoices = [invoice for invoice in invoices if invoice.is_overdue]
invoices_by_id = {invoice.id: invoice for invoice in invoices}
total_cents = sum(line.price_cents * line.quantity for line in order.lines)
has_overdue_invoice = any(invoice.due_date < today for invoice in invoices)
newest_invoice = max(invoices, key=lambda invoice: invoice.issued_on)
delivery_cents = EXPRESS_CENTS if order.is_express else STANDARD_CENTS
```

**Too dense: comprehensions in comprehensions.** It is legal and correct, and nobody can
review it. Give the inner steps names. The outer comprehension is then simple again.

```python
# No — four loops, two filters, a sort and a slice in one expression.
# It also scans all orders again for each customer.
top = {c.id: sorted([o for o in orders if o.customer_id == c.id and not o.is_cancelled], key=lambda o: sum(l.price_cents * l.quantity for l in o.lines), reverse=True)[:3] for c in customers}

# Yes
def find_largest_orders_by_customer(
    customers: Sequence[Customer], orders: Sequence[Order]
) -> dict[CustomerId, list[Order]]:
    orders_by_customer = group_by_customer(orders)
    return {
        customer.id: select_largest(orders_by_customer.get(customer.id, []))
        for customer in customers
    }


def group_by_customer(orders: Sequence[Order]) -> dict[CustomerId, list[Order]]:
    orders_by_customer: dict[CustomerId, list[Order]] = {}
    for order in orders:
        orders_by_customer.setdefault(order.customer_id, []).append(order)
    return orders_by_customer


def select_largest(orders: Sequence[Order]) -> list[Order]:
    active_orders = [order for order in orders if not order.is_cancelled]
    largest_first = sorted(
        active_orders, key=calculate_total_cents, reverse=True
    )
    return largest_first[:LARGEST_ORDER_COUNT]


def calculate_total_cents(order: Order) -> int:
    return sum(line.price_cents * line.quantity for line in order.lines)
```

**Too long: simple, but past the line length.** One statement on several lines is fine when
each line is one simple part, like the `return` of the first function above. If it is a
condition, name its parts.

```python
# No — it runs off the screen
if customer.is_active and not customer.is_blocked and invoice.status is InvoiceStatus.OPEN and invoice.due_date < today:

# Yes — short, and the names say why
can_be_contacted = customer.is_active and not customer.is_blocked
is_overdue = invoice.status is InvoiceStatus.OPEN and invoice.due_date < today

if can_be_contacted and is_overdue:
```

- **A comprehension has one `for`, at most one short `if`, and a simple expression in front.**
  Never two `for`s. To flatten, use a loop with `extend`, or
  `itertools.chain.from_iterable(order.lines for order in orders)`.
- **No comprehension for its side effects**: `[send(invoice) for invoice in invoices]` is a
  `for` loop.
- **Names stay full words in a comprehension and in a lambda**: `invoice`, not `i` or `x`. If a
  `lambda` needs more than an attribute or one simple operation, write a `def`.
- **No nested conditional expressions**, and no `:=` in a line that already does something else.
- **Split the line when** it makes more than one decision, it must be read from the inside
  out, it needs a comment to say what it does, or you would want to see a value in the middle
  of it in the debugger. **Do not split it** only because it is short.

### Simple features first

- **No function inside a function only to hide it.** Put it at module level with a `_` in front.
  Then a test can reach it. A nested function is right when it must keep a local value, for
  example in a decorator.
- **No `@staticmethod`**: write a module-level function. `@classmethod` is for a named
  constructor, such as `Money.from_cents(...)`.
- **A property is cheap and has no surprise.** If it only reads and writes one attribute, make
  the attribute public. If it does real work, make it a method with a verb.
- **No metaclasses, `__getattr__` tricks, monkey patching or `exec`** in application code. They
  save lines and cost hours. `dataclass`, `Enum` and `Protocol` use such features for you.

### Exceptions

```python
# No — which line can fail? A parsing mistake also looks like "no settings"
try:
    settings = parse_settings(settings_path.read_text())
    apply_settings(settings)
except Exception:
    pass

# Yes — only the call that can fail, and only the expected failure
try:
    settings_text = settings_path.read_text()
except FileNotFoundError:
    settings_text = DEFAULT_SETTINGS_TEXT  # Normal on the first start.

apply_settings(parse_settings(settings_text))
```

- **An operation that cannot do its job raises.** Use a built-in exception if it fits
  (`ValueError` for a wrong argument). Otherwise write your own: it inherits from an existing one,
  its name ends in `Error`, and the docstring names it under `Raises:`.
- **Catch the narrowest exception, around the smallest block.** `except Exception` is only for
  the outermost loop of a worker or a request, and it logs what it caught.
- **`raise SettingsError(settings_path) from error`** keeps the first cause.
- **`assert` is not validation.** `python -O` removes it. Raise `ValueError` for a wrong argument,
  and keep `assert` for tests.

### Effects rise, logic sinks

```python
# No — the discount rule is welded to a session, a clock and a logger
def apply_discount(session: Session, order_id: str) -> None:
    order = session.get(Order, order_id)
    if order.placed_at > datetime.datetime.now(datetime.UTC) - PROMO_WINDOW:
        order.discount = order.subtotal * PROMO_RATE
        session.commit()
        logger.info("discounted %s", order_id)

# Yes — the rule is a pure function of values; the use case does the I/O
def assess_discount(
    order: Order, now: datetime.datetime, promo: PromoPolicy
) -> Discount:
    ...                                  # pure, total, hand-checkable


class ApplyDiscount:                     # the shell: no rules, only effects
    def __init__(self, orders: OrderRepository, clock: Clock) -> None:
        self._orders = orders
        self._clock = clock

    def execute(self, order_id: OrderId) -> Discount:
        order = self._orders.get(order_id)
        discount = assess_discount(order, self._clock.now(), PROMO_POLICY)

        if discount.is_applied:
            discounted = dataclasses.replace(order, discount=discount.amount)
            self._orders.save(discounted)
        return discount
```

- **A module-level function taking only values is the pure layer.** Domain
  modules import from `dataclasses`, `datetime`, `enum`, `decimal` and each other
  — never from `requests`, `sqlalchemy`, `boto3`, `open()`, `print` or `logging`.
- **`print` and `logger` calls are effects.** A domain function that logs has an
  output its signature does not declare; return the fact instead and let the
  caller log it.
- **Return a decision, not `None`.** A function whose only observable output is a
  mutation or a write is at the wrong altitude. Return a frozen dataclass — a
  `Discount`, a `Decision`, a list of events — and commit it above.
- **`dataclasses.replace()` instead of attribute assignment**, so the rule produces a new
  value rather than reaching into its argument.
- **Generators keep purity honest for large data**: a parser that yields records
  from an iterable is pure even over a file, because the caller opened the file.
- **Where it stops.** A local list you build and return, `functools.cache` on a
  deterministic function, and a `logger.debug` inside an adapter are not the side
  effects this rule is about.

### One way out

**Prefer a single `return`.** Python's expression forms make this cheap most of
the time.

```python
# No — four exits, and the state write hides between two of them
def should_tick(self) -> bool:
    if self._factory is None or self._world is None:
        return False
    if not self._is_paused:
        return True
    if not self._pending_step:
        return False
    self._pending_step = False
    return True

# Yes — one exit; the branches enumerate the cases
def should_tick(self) -> bool:
    should_tick = True

    if self._factory is None or self._world is None:
        should_tick = False
    elif self._is_paused:
        if not self._pending_step:
            should_tick = False
        else:
            self._pending_step = False

    return should_tick
```

- **`match` is the best single-exit tool Python has.** Over a closed union of
  dataclasses it assigns one result, is exhaustive to a reader, and replaces a
  ladder of `isinstance` early returns.
- **Comprehensions, `any()`/`all()`, `next(..., default)` and a conditional
  expression are single-exit by construction** — reach for them before writing an
  `if` that assigns. `return token.expires_at < now` is already one exit; do not
  wrap a boolean expression in a branch.
- **A dispatch `dict[Enum, Callable]` or a `match` whose arms each return a
  constant is one conceptual exit.** That is fine.
- **In a search loop, assign and `break`** rather than returning from the body —
  and remember `for ... else` exists for the not-found case.
- **`raise` is not a return.** Precondition failures and genuine errors raise
  where they are detected; that does not count against this rule.
- **Do not fight `with` or `try`/`finally`.** Context managers are the cleanup
  mechanism; a single exit does not mean a manual teardown block at the bottom.
- **If avoiding early returns nests you past three levels, split the function.**
  The nesting is the finding.
- **Generators are exempt in the obvious way**: `yield` is not an exit point, and
  a `return` that ends a generator is one.

---

## Vectorization

The Python case where "vectorize when it's free" is most often free.

```python
# Row-at-a-time
total = 0.0
for row in rows:
    if row.status == OrderStatus.SETTLED:
        total += row.quantity * row.unit_price

# Vectorised
settled = orders[orders[COL_STATUS] == OrderStatus.SETTLED.value]
total = float((settled[COL_QUANTITY] * settled[COL_UNIT_PRICE]).sum())
```

- **numpy**: elementwise math, boolean masks, `np.where`, `np.select` for a chain
  of conditions, aggregations along an axis.
- **pandas**: never `iterrows()` — it is the slowest thing in the library and it
  loses dtypes. Use vectorised column ops, `assign` for pipelines, `groupby`,
  `merge`. `apply` with a Python lambda is a loop wearing a costume; use it only
  when there is genuinely no vectorised form, and say so in a comment.
- **polars**: prefer the expression API (`pl.col(...)`) and lazy frames; it is
  vectorised and readable at the same time, which is the ideal case.
- **Beyond arrays**: one `IN (...)` query instead of a query per id, one batched
  API call instead of N, `executemany` instead of a loop of `execute`.

**Do not** build a DataFrame to vectorise twelve objects, do not vectorise
sequential logic (running state, early exit, recursion), and do not write
broadcasting that needs a paragraph of comment. If it costs readability or adds a
dependency, keep the loop.

---

## Imports

**Import modules, not the things in them.** The reader then sees at each use where a name comes
from.

```python
# No — where does `resolve` come from? And `.` depends on how the program starts
from billing.domain.pricing_policy import resolve, DEFAULT_POLICY
from . import money
from billing.adapters import *

# Yes
import dataclasses
from collections.abc import Sequence
from typing import Protocol

import numpy as np

from billing.domain import money
from billing.domain import pricing_policy

price = pricing_policy.resolve(lines, pricing_policy.DEFAULT_POLICY)
```

- **Names from `typing`, `collections.abc` and `typing_extensions` are the exception**: import
  them directly.
- **The full package name, always.** No relative imports.
- **`as` only against a conflict or a very long name**, and for the standard short forms
  (`import numpy as np`).
- One import on each line, in three groups: standard library, other packages, this project.
- The examples in the Python guides name the classes of the project without their module
  (`Money`, not `money.Money`), because they do not show the files.

---

## Layout

```
src/billing/
  __init__.py
  domain/            invoice.py  money.py  pricing_policy.py    # dataclasses + pure rules
  ports/             payment_gateway.py  invoice_repo.py  clock.py
  adapters/          stripe_gateway.py  sqlite_invoice_repo.py  system_clock.py
  application/       charge_invoice.py  issue_refund.py         # use cases
  constants.py
tests/billing/
  domain/            test_pricing_policy.py
  application/       test_charge_invoice.py
```

- `domain/` imports only the stdlib and its siblings. If `domain` imports
  `requests`, `boto3` or `sqlalchemy`, the design is wrong.
- One concept per module. No `utils.py`, `helpers.py`, `common.py`, `misc.py`.
- Keep `__init__.py` thin — re-exports at most. Logic in `__init__.py` is invisible.
- Avoid circular imports by respecting the arrows, not by importing inside
  functions. A local import to break a cycle is a design smell with a bandage.

---

## Tests

pytest. **Additive only** — never edit an existing test to make your change pass
(see the agent file for the two cases when one fails).

```python
def test_refund_over_original_amount_is_rejected() -> None:
    invoice = Invoice(id=InvoiceId("inv_1"), total=Money(100, Currency.USD))

    with pytest.raises(RefundTooLargeError, match="150"):
        issue_refund(invoice, amount=Money(150, Currency.USD))
```

- Name the behaviour, not the method. Arrange / act / assert with blank lines.
- `@pytest.mark.parametrize` for the same behaviour across inputs — one test per
  *behaviour*, parametrised over *data*, not one test per data point.
- Fixtures for construction, not for assertions. A fixture that asserts is a test
  hiding from the reporter.
- Mock at your ports only (a fake class implementing the Protocol beats
  `MagicMock` — it type-checks). Never `mock.patch` a library you do not own;
  never patch `datetime.now` when you could pass `now`.
- `pytest.raises` with `match=` so you assert the actual failure, not any failure.
- Property-based tests (`hypothesis`) where invariants are easy to state — round
  trips, ordering, idempotence.
- Bug fix = failing reproduction test first.

---

## Tooling

Run before reporting done, and fix rather than suppress:

```bash
ruff format .
ruff check --fix .
mypy src            # or: pyright
pytest -q
```

- **ruff** as formatter and linter. Enable at least
  the rules below in `pyproject.toml`. `D` checks the docstrings, `TID` relative imports, `BLE`
  `except Exception`, `C90` functions with too many branches, and `SIM`/`RET`/`C4` most loops that
  should be a comprehension. No rule checks that you import modules only: look for it in the diff.

  ```toml
  [tool.ruff]
  line-length = 80

  [tool.ruff.lint]
  select = [
    "A", "ARG", "B", "BLE", "C4", "C90", "D", "E", "F", "I", "N", "PTH", "RET", "RUF",
    "SIM", "TID", "UP", "W",
  ]

  [tool.ruff.lint.flake8-tidy-imports]
  ban-relative-imports = "all"

  [tool.ruff.lint.isort]
  force-single-line = true
  single-line-exclusions = ["collections.abc", "typing"]

  [tool.ruff.lint.pydocstyle]
  convention = "google"

  [tool.ruff.lint.per-file-ignores]
  "tests/**" = ["D"]
  ```

- **mypy strict** (`strict = true`) or pyright strict. `disallow_untyped_defs` is
  what makes the "type everything" rule enforceable rather than aspirational.
- Suppressions are narrow and reasoned: `# type: ignore[arg-type]  # <why>`, never a
  bare `# type: ignore`, never `# noqa` without a code.

---

## Python-specific traps

- **Mutable default arguments** — the classic; ruff `B006` catches it.
- **Late-binding closures in loops** — `lambda: i` captures the variable, not the
  value. Bind with a default argument or `partial`.
- **`==` on floats and `Decimal`/`float` mixing for money.** Money is `Decimal` or
  integer minor units, never `float`.
- **Truthiness on collections and `0`** — `if not invoices` is the good way to ask "is
  the list empty?", but it is also true for `None`. Say `if invoices is None` when that is what
  you mean, and `if count == 0` for a number.
- **Shadowing stdlib names** (`id`, `type`, `list`, `filter`) — ruff `A` catches it.
- **`Any` creeping in through `json.loads`, `**kwargs` and untyped third-party
  libraries.** Parse it into a type at the boundary; add a stub or a narrow
  `cast()` with a comment.
- **Doing work at import time.** Module-level I/O, config reads and client
  construction make everything downstream untestable and slow to import.
