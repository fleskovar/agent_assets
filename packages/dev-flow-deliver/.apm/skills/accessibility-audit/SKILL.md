---
name: accessibility-audit
argument-hint: "[the page, component or URL]"
description: Audit an existing web interface against WCAG 2.2 AA and correct what fails. Combines an automated scan with keyboard, screen reader, zoom and contrast checks, and reports what was not tested. Use when the user mentions accessibility, a11y, WCAG, screen readers, keyboard navigation, focus or contrast, when somebody reports that they cannot use a page, or before a release of a changed web interface. Not for applications without a web interface.
---

# Accessibility audit

An automated scan finds only part of the problems. It cannot tell you if a person can complete the
task. So **a green scan is a start, not a result.**

## 1. Set the scope

List the journeys that a user must complete, not only the pages: "find an invoice and pay it".
Take them from the feature map (`verify-<app>`) if there is one. Include each state: empty, error,
loading, open dialog. Test the running application and not the source.

## 2. Scan

Use the scanner that the project has. If there is none, axe-core is the usual choice:
`npx @axe-core/cli <url> --exit`, or the axe package for the browser test framework of the project.
Use a fixed version in CI.

- Scan each state. A scan of the first page does not see a dialog that is closed.
- Make sure that it scanned the correct page. A login or error page gives a false clean result.
- Examine each finding in the browser before you report it.

## 3. Test by hand

| Check | How | Passes when |
| --- | --- | --- |
| Keyboard | Complete each journey without a mouse | You reach and operate all controls. The focus is always visible, in a logical order, and never trapped |
| Dialogs and menus | Open and close with the keyboard | Focus goes in, Escape closes, focus returns to the control that opened it |
| Names | Read the accessibility tree of the browser | Each control has a name that says its purpose. Headings and regions show the structure |
| Changes | Cause an error and a status message | They are announced, and an error is connected to its field |
| Contrast | Measure text, icons, borders, focus, hover | 4.5:1 for text. 3:1 for large text and for controls |
| Zoom | 200%, then a width of 320 CSS pixels | Nothing is lost, and there is no scroll in two directions |
| Motion and colour | Reduced motion on. Look without colour | Movement stops. Colour is never the only sign |
| Touch | Measure the targets | 24 by 24 CSS pixels, or sufficient space (AA) |
| Screen reader | A real one, with a real browser | The journey can be completed |

An agent can do most of these with a browser tool. It usually **cannot** use a real screen reader. The
accessibility tree is not the same test. Report the screen reader as **not tested**, and ask a
person for it.

## 4. Correct

In this order:

1. **Use the native element:** `button`, `a`, `label`, `dialog`, `fieldset`. It has the keyboard and
   the name already.
2. **Correct the shared component,** not each use of it.
3. **Add ARIA only if no native element exists.** Then you must also write the keyboard behaviour. Wrong
   ARIA is worse than none.

For each correction, add a test at the lowest layer that can show it: a query by role and name, or
a scan of that state. See it fail first.

## 5. Report

```markdown
## Accessibility: <journeys>, <date>, <commit>

| Problem | Who is stopped, and where | WCAG | Severity | Status |
| --- | --- | --- | --- | --- |
| The date field has no name | Screen reader users cannot pay | 4.1.2 | Blocks the journey | Corrected, test <name> |

**Checked:** <scanner and version, checks by hand, browser>
**Not tested:** <screen reader, high contrast, and why>
```

Severity comes from the journey: does it stop the person, make it difficult, or only annoy? Never
write "WCAG conformant". Write what you tested.

**Done when:**

- [ ] Each journey and state was scanned and done with the keyboard.
- [ ] Nothing that stops a journey is open, or it is an issue on the board.
- [ ] Each check of step 3 has a result or is in "Not tested".
