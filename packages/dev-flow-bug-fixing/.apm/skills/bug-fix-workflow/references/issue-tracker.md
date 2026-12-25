# Find and use the project board

Log the bug where the team tracks its work. Use the first that applies:

1. **An `.lpm` board.** The project has an `.lpm` folder, or `lpm check` succeeds here.
2. **A documented tracker.** Read `docs/agents/issue-tracker.md`, then `AGENTS.md`,
   `CLAUDE.md` and `CONTRIBUTING.md`. Use the commands and labels that they give.
3. **The git host.** `git remote -v` points at GitHub (`gh`) or GitLab (`glab`), and issues
   are enabled.
4. **None of these.** Ask the user one time where to log bugs. If no user is available, write
   `.scratch/bugs/<slug>.md` and say so in your report.

For Jira, Linear or another tool, use its connected MCP server or CLI. Never create a board
without permission.

**If the board is not reachable,** for example because of a login error, save the text in
`.scratch/bugs/<slug>.md`. Tell the user that the bug is not on the board yet. Continue the
work, and log it as soon as you can.

**If the bug is a security vulnerability,** do not write it to a public tracker. Tell the
user, and use the private channel of the project.

## The operations

| Operation | lpm | GitHub | GitLab |
| --- | --- | --- | --- |
| Search | Read `.lpm/INDEX.md`, or MCP `list_documents` | `gh issue list --state all --search "<words>"` | `glab issue list --all --search "<words>"` |
| Create | `lpm new bug -t "<title>" -p <parent>` | `gh issue create --label bug --title … --body-file …` | `glab issue create --label bug --title … --description …` |
| Claim | `lpm task start <id>` | `gh issue edit <n> --add-assignee @me` | `glab issue update <n> --assignee @me` |
| Comment | `lpm comment <id> --file <path>` | `gh issue comment <n> --body-file <path>` | `glab issue note <n> --message …` |
| Bug waits for test gap | `lpm link <bug> --depends-on <gap>` | `gh issue edit <n> --add-blocked-by <gap>` | "Blocked by #<gap>" in the description |
| Ask for help | `lpm flag <id> --reason help --comment "…"` | Comment, and the label for "needs info" | The same as GitHub |
| Close | `lpm task done <id>` | `gh issue close <n>` | `glab issue close <n>` |

If a label does not exist on the tracker, leave it out. Do not create labels without
permission.

## lpm

If the `lpm` skills are installed, load `lpm`, `lpm-delivery` and `lpm-writing-items`. They
decide how the board works. This section is for projects without them.

- **Read the board first:** `.lpm/config.yml`, or MCP `board_overview`. Each board defines its
  own types, hierarchy, attributes and statuses. If the file has only a `store:` key, the
  board is in the folder that `lpm store` prints.
- **A bug usually needs a parent.** On the scrum template, the parent is a feature. Select the
  feature that owns the broken behaviour. If none fits, ask the user. Do not invent a feature.
- **If the board has no `bug` type,** use the type for one unit of work, for example `story`.
  Start its title with "Bug: ".
- **Set the attributes that the type declares,** for example
  `--set severity=major --set priority=high`.
- **Write the body** with `lpm set <id> --body-file <path>`. Keep the headings of the type.
- **The test-gap issue** has the type `test`, if the board has it, and the same parent as the
  bug.
- **Work order:** the bug depends on the test gap, so claim and finish the test gap first. It
  is finished when the approved test is written and was seen red. Then claim the bug.
- **"No current user set":** ask the user who they are on this board, then run `lpm me <id>`.
  Until then, comments and links still work.
- Never edit files in `.lpm/` by hand.
