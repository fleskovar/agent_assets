# Constraints

Last review: <date>, <owner>. To make a limit weaker, ask <owner>, in a separate change.

## Floor

- No new comment or setting that silences a checker
- No skipped, deleted or weakened test without an approved reason
- No stub, and no empty `catch` or `except`
- No secret in the source
- This file does not change to make a check pass

## Limits

| ID | Rule | Checked by | Runs |
| --- | --- | --- | --- |
| C1 | 0 type errors | `<command>` | each task, CI |
| C2 | Coverage of changed lines >= 80% | `<command>` | CI |

## Must not get worse

| ID | Value today | Checked by | Runs |
| --- | --- | --- | --- |
| R1 | Coverage of the project >= 62.4% | `<command>` | CI |
| R2 | Main bundle <= 184 kB | `<command>` | CI |

## Exceptions

IDs start with `E`: E1, E2.

| ID | Rule | Path | Reason | Owner | Ends |
| --- | --- | --- | --- | --- | --- |
