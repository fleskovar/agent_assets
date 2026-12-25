---
name: add-observability
argument-hint: "[the feature, service or job]"
description: Make a feature explain itself in production with logs, metrics, traces and alerts that answer the questions of the person who is on call. Use when you add a service, endpoint, background job, retry, queue or external call, when you add logging, metrics, tracing, an alert or a runbook, or when a production problem cannot be explained from the data that exists. To find the cause of a problem now, use bug-fix-workflow.
---

# Add observability

A signal is useful only if it answers a question. Start with the questions and not with the tool.

Use the logging and metrics library that the project already has. If there is none, propose one
and ask. OpenTelemetry is the usual choice if the vendor is not decided.

## 1. Write the questions

Write 2 to 4 questions that a person will ask at night, when this feature fails:

```text
Feature: retry of card payments
1. Which part of the payments succeeds at the first attempt, and after a retry?
2. When a payment finally fails, why?
3. Is the payment provider slower than usual?
```

Take them from the requirement (`NFR-001`), past bugs and the failure paths in the code. If you
cannot write a question, do not add the signal.

**Done when:** the user or the ticket agrees with the list.

## 2. Select one signal for each question

| Question | Signal |
| --- | --- |
| How often? How fast? Is it getting worse? | **Metric** |
| What happened in this one case, and why? | **Log event** |
| Where was the time lost, across services? | **Trace** |

## 3. Add them

**Log events**

- One event has a fixed name and fields: `payment_failed`, `provider`, `error_code`, `attempt`. Do
  not build a sentence with the values in it, because nobody can search it.
- Put a **correlation ID** on each line. Create it where the work enters, or accept it from the
  caller. Send it with each call and message.
- If a scheduler, an API and a person can start the same job, record which one did.
- Levels: `error` means that a person must possibly act. `warn` means that the system handled it.
  `info` is a business event. `debug` is off in production.
- **Never log** passwords, tokens, full request bodies or personal data. List the fields that you
  permit. Do not list the ones that you forbid.

**Metrics**

- For each endpoint and each external call: rate, errors and duration. For each queue or pool: how
  full it is and how long work waits.
- Record durations as a histogram. An average hides the slow 1%.
- **A label has a small, fixed set of values:** route template, provider, error class. A user ID, a
  full URL or an error text creates one series for each value, and that can stop the metrics
  system. Put those in the log event.

**Traces**

- Use the automatic instrumentation first. Add a span by hand only for a step that a person
  would name.
- Send the context through each queue and background job. The trace usually ends there.

## 4. Alerts

Alert on what a user feels: failed requests, slow responses, work that waits too long. High CPU
or one restarted instance is for a dashboard.

Each alert has:

- an **action**. If the answer is "wait, it corrects itself", delete the alert;
- a **limit and a duration**, from an `NFR` or from the history, not from a guess;
- one of two levels: **page** (act now) or **ticket** (act this week);
- a **runbook** of three lines, more only if the first check does not decide:

```markdown
# Runbook: payment failures above 2%
**Means:** the provider rejects or does not answer, or the last release is bad.
**First check:** <query for payment_failed by error_code>. Compare with the time of the release.
**Then:** <disable the retry flag>. If it continues, call <team or role>.
```

Correct the runbook as part of each incident in which it was wrong.

## 5. Prove that it works

Telemetry is code, and it can be wrong. In a test environment, not in production:

1. Cause each failure from step 1. For example, stop the fake provider.
2. Answer each question with the signals only. Do not read the source code and do not use the
   debugger. If you cannot, a signal is missing.
3. Read the raw output. Look for `[object Object]`, empty fields, a missing correlation ID and
   secrets.
4. Follow one request through all its parts with its ID.
5. Fire each alert one time with a lower limit, and see that it arrives. Then restore the limit.

If you cannot run one of these, write "not proved" and why.

## Report

| Question | Signal | Proof |
| --- | --- | --- |
| Why does a payment finally fail? | event `payment_failed`, field `error_code` | <the line that you saw> |

**Done when:**

- [ ] Each question has a row, and each new signal belongs to a question.
- [ ] You answered each question from the signals during a failure that you caused.
- [ ] No secret and no personal data is in the output.
- [ ] Each alert has an action, a runbook and a test.
