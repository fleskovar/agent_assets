# Example: BIL-241 from report to close

The report: *"Two customers were charged late fees this month on invoices dated for April."*
The module is the one in the case folder `overdue-invoice-fees` of the `human-readable-tests`
skill.

## 1. Log

The project has an lpm board. A search in `.lpm/INDEX.md` finds no issue for this symptom.
BIL-118 is the feature that owns late fees.

```bash
lpm new bug -t "Late fee is charged on invoices that are not yet due" -p BIL-118 --set severity=major
lpm task start BIL-241
```

The body has the report, "Environment: unknown", and no guess about the cause.

## 2. Reproduce

The policy comes from staging: grace 5 days, 25 bps for each day, minimum 500, cap 1000 bps.

```text
$ python repro_bil_241.py
INV-1006  due 2026-04-10  as_of 2026-03-31  total 8000
expected: skipped, not_yet_due
actual:   AssessedFee(days_overdue=-10, chargeable_days=-15, fee_minor_units=500, rule=minimum)
FAIL
```

**Minimal scenario:** one open invoice, due more than 5 days in the future, and a minimum fee
that is not zero. With a due date 3 days in the future, the script is green. That is a clue.

## 3. Root cause

| Hypothesis | Prediction | Result |
| --- | --- | --- |
| The repository returns wrong due dates | The date in memory differs from the database | Ruled out: equal |
| The minimum fee applies to invoices that must be skipped | With a minimum of 0, the invoice is skipped | Ruled out: it is assessed, with a fee of 0 |
| The grace check accepts a negative day count | 3 days early is skipped, 10 days early is assessed | Confirmed |

```markdown
## Root cause analysis: BIL-241

**Root cause:** the grace check uses the absolute day count, so an invoice that is not yet due
looks overdue, at `src/billing/domain/late_fees.py:112`
**Status:** confirmed by experiment

**Causal chain:** fee of 500 <- the minimum raises a fee of -300 (debugger, line 130)
<- the invoice passes the grace check, because abs(-10) > 5 (line 112)
<- abs() was added to hide negative day counts (commit a1b2c3d)
<- a date with a time zone was compared with one without (corrected in v2.5)
**Proof:** abs() removed: INV-1006 is skipped. abs() restored: the fee of 500 returns.
**Origin:** a1b2c3d, "fix timezone drift". It corrected a symptom.
**Ruled out:** repository dates, minimum fee (see the table)

**Test gap:** insufficient test: `test_invoice_not_yet_due_is_skipped` passed because its
policy has a minimum of 0, and it asserts `fee == 0`. It cannot tell "skipped" from
"assessed at zero".
**Affected siblings:** `dunning.py:44` has the same abs() from the same commit

**Correct the cause:** in `_assess_one`, before the grace check. The rule belongs there.
**Not sufficient:** clamp `chargeable_days` at zero. The fee disappears, but the invoice is
then in neither output.
**Prevention:** a property: assessed + skipped = number of input invoices
```

## 4. Design the test

```bash
lpm new test -t "Test gap - BIL-241: not yet due is skipped, with its reason" -p BIL-118
lpm link BIL-241 --depends-on BIL-242
```

The first design was a unit test:

```python
def test_invoice_due_in_future_is_not_assessed() -> None:
    assert assess_late_fees((INV_1006,), POLICY, AS_OF).assessed == ()
```

The `test-design-reviewer` agent answers:

```markdown
## Test design review: BIL-242
**Verdict:** changes requested
**Wrong implementation tried:** `max(0, days_overdue - grace)` and drop zero fees. `assessed` is
empty, so this test passes. The invoice is in no output, and the reconciliation report is wrong.
**Findings:**
1. The test asserts an absence -> assert that INV-1006 is in `skipped` with `not_yet_due`.
2. The boundary has one side -> add an invoice that is due today. It must be skipped with
   `within_grace_period`.
```

The second design adds two rows to the case folder. The source of the expected values is PRD
§4.2: "a fee accrues only once an invoice is past due". Verdict: approved.

## 5. Red

`INV-1006` (due 2026-04-10) and `INV-1008` (due 2026-03-31) go into `inputs/invoices.json` and
`outputs/skipped.json`. No existing row changes.

```text
$ make test-case CASE=overdue-invoice-fees
E   assessed_fees.json: extra   {'invoice_id': 'INV-1006', 'days_overdue': -10, 'fee_minor_units': 500}
E   skipped.json:       missing {'invoice_id': 'INV-1006', 'reason': 'not_yet_due'}
1 failed in 0.13s
```

The output goes on BIL-242. INV-1008 is already correct. It pins the boundary for the fix.

## 6. Fix

```diff
     days_overdue = (as_of - invoice.due_date).days
-    if abs(days_overdue) <= policy.grace_period_days:
+    if days_overdue < 0:
+        return SkippedInvoice(invoice.invoice_id, SkipReason.NOT_YET_DUE)
+    if days_overdue <= policy.grace_period_days:
         return SkippedInvoice(invoice.invoice_id, SkipReason.WITHIN_GRACE_PERIOD)
```

## 7. Verify, sweep and close

```text
$ python repro_bil_241.py   -> PASS
$ make test                 -> 44 passed in 18.4s
```

- **Sweep:** `dunning.py:44` counts invoices that are not yet due. This is a second live bug
  that nobody reported. It is logged as BIL-243, with its own test, and is not part of this fix.
- **Prevention:** the property test is logged as BIL-244.
- **Trail:** the history table of the case folder names BIL-241 beside the new rows.
- The handover comment is on BIL-241. BIL-242 and BIL-241 are closed.
