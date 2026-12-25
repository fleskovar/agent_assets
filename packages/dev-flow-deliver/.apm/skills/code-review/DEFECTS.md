# What the Defects reviewer looks for

Use the lines that apply to this diff. Skip the others without a comment.

**Wrong result**
- Boundaries: first, last, empty, one, zero, negative, maximum, null. Off by one in ranges and pages.
- Units, time zones, rounding, text encoding, sort order that is not stable.
- A condition that is inverted, or that does not include a new case of an enum or type.
- A caller of the changed function that expects the old behaviour.

**Failure**
- What occurs if this call fails, is slow, or answers with half of the data? Is a failure swallowed?
- Is work left half done? Look for two writes that are not in one transaction.
- Does a retry do the effect two times?
- Are files, connections and locks closed on the error path?

**At the same time**
- Two requests that read, then both write. A check followed by an action.
- Shared state that is changed without a lock. An `async` call that nobody awaits.

**Data**
- A schema change that the version in production cannot use, or a drop in the same release.
- An update or delete that can hit more rows or files than intended.

**Input from outside**, including webhooks, files, other services and model output
- It becomes part of a query, a command, a path, a URL that the server calls, or HTML.
- The code checks who the user is, but not if this record belongs to that user.
- The caller can set fields that it must not set.
- A secret or personal data goes to a log, an error text or a response.

**Speed**
- A query or call for each item of a list. A read without a limit. Work that grows with the square of
  the data.

**Tests that no longer protect**
- A test is skipped, deleted or weakened. A checker is silenced. A stub or an empty `catch` is left.
  A limit in `CONSTRAINTS.md` moved. Each one needs a reason that the user approved.
- **Try it:** in a scratch copy, invert one condition that this change adds, and run the affected tests.
  If they stay green, that is a finding: name the missing test. Do this for the one or two conditions
  with the most serious effect.
