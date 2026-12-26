---
description: When to use the skills of the squad
---

# Work in the squad

The members of the squad are people and agents on a light-plan board (`lpm`). A file `.agent_sessions/squads/<name>.squad.yml` defines the agents. The assignee of a ticket, a role or one agent, decides which model does the work.

| Situation | Do this |
| --- | --- |
| You create, plan, split or assign a ticket | Load the skill `assign-tickets` first |
| Your ticket is a review of a feature | Load the skill `review-feature` |
| The title of your ticket starts with "Help with" | Answer it as described below |
| A person asks you to install or change the squad | Load the skill `set-up-squad` |

To find code or read many files, give the task to the sub-agent `explore`. It uses a cheap model. Make the decision yourself.

## Answer a ticket "Help with"

A less capable agent stopped, and its ticket waits for your answer.

1. Read the ticket that the title names, its comments, and the branch in the comments.
2. Find the cause. You can run code and change files for an experiment.
3. Write the solution in a comment on that ticket: `lpm comment <id> "<the cause, and what to change in which file>"`.
4. Restore each file that you changed. The other agent works in a different branch, so it does not get your changes.
5. If you cannot answer, call `ask_for_help`.
