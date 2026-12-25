# Rules by type of text

Local addition. The upstream skill does not have this file.

| Text | Mode | Pattern |
| --- | --- | --- |
| Error message, CLI output | Strict | What happened, then the cause if you know it, then the command that corrects it |
| Runbook, procedure | Strict | One instruction for each step. Put the condition first, and a warning before its step |
| Incident report | STE-flavored | Simple past, with times and numbers. Write "unknown" for what you do not know |
| Commit, pull request | STE-flavored | Imperative subject. Facts in the body. Delete "this PR aims to" |
| Release note | STE-flavored | One entry for each change. For a breaking change, put the command first |
| Prompt, skill, AGENTS.md | Strict | One instruction for each sentence. Write "must" or delete the rule: a model reads "should" as optional |
| Status page, support reply | STE-flavored | What failed, for how long, and what the reader must do |
| UI text | Strict | "No projects yet. Create a project to start." Labels keep their exact names |

## Examples

**Error message**
- Before: Oops! Something went wrong. Please ensure your credentials are properly configured.
- After: The connection to the database failed. The password for user `app` is not correct. Set
  `DB_PASSWORD` and connect again.

**Incident report**
- Before: We have identified an issue that may have impacted some users.
- After: Between 14:02 and 14:31 UTC, 12% of requests failed. A deployment at 14:00 removed the
  cache warm-up step.

Use numbers only when the source gives them. If the source is not certain, keep its "may".

**Warning**
- Before: Note that data loss may occur if the flag is enabled against production.
- After: CAUTION: Do not use `--force` against production. The flag can delete rows.

## Plain replacements

| Instead of | Write |
| --- | --- |
| leverage, utilize | use |
| in order to, prior to, in the event that | to, before, if |
| due to the fact that | because |
| enables you to, allows you to | you can |
| it is worth noting that, simply, just, easily | (delete) |
| robust, powerful, comprehensive | (delete, or give the measurement) |
| gracefully handles | (say what it does: "tries three times, then stops") |
| under the hood, out of the box | internally, by default |
| e.g., i.e., etc. | for example, that is, (name the items) |
| and/or | X, or Y, or both |
