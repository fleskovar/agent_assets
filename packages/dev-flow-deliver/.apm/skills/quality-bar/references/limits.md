# Start values and typical mistakes

Use these only if the user has no number. Give the reason together with the number.

| Limit | Start value | Reason |
| --- | --- | --- |
| Coverage of changed lines | >= 80% | The author can influence it. A few configuration lines can stay open |
| Coverage of the project | Today's value, no decrease | Nobody can object to it, and it only goes up |
| Mutation score of changed files | >= 60% | Shows if the tests detect a defect. Start low |
| Known defects in dependencies | None that is high or critical and that the product can reach | Lower levels are mostly noise |
| Page load (LCP), layout shift (CLS), response to input (INP) | <= 2.5 s, <= 0.1, <= 200 ms | "Good" in the Core Web Vitals |
| Automated accessibility scan | 0 critical, 0 serious | See `accessibility-audit` |
| Exception | 90 days | Long enough to plan the correction |

## Where each check runs

| Moment | Time | Content |
| --- | --- | --- |
| After an edit | 5 s | Types and lint of the changed file |
| End of a task | 90 s | Affected tests, floor guard |
| CI | Minutes | All, with the full suite and the scanners |

A slow check in the edit loop gets switched off. Then the bar appears to exist and does not.

## Typical mistakes

- **A limit that fails today.** People learn to ignore red. Use today's value and improve it.
- **Coverage as the goal.** A test without an assertion also covers lines. Add a mutation check of the
  changed files.
- **An own checker for a problem that a known tool solves.** Look first.
- **A page scan of the wrong page.** A login page or an error page has few problems. Check the address
  in the report.
- **A secret scanner that prints the secret.** Use its option to redact. If not, the secret is now
  also in the log.
- **A clean result from an empty scan.** Check that the number of scanned files is not 0.
