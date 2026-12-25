---
name: assign-tickets
description: Decides which member of an agent squad gets a ticket on a light-plan (lpm) board, from the nature and the risk of the work. Use when you create, plan, split or assign tickets for a squad. Also use when someone asks which agent or model must do a task.
---

# Assign tickets to the squad

The assignee of a ticket selects the model. A wrong assignment costs money, or gives critical work to a model that is too weak.

## The roles

| Role on the board | Model | Work |
| --- | --- | --- |
| A person | - | Decisions, access, and the review of each epic |
| Supervisor | Claude Fable 5.2 | Plans and assigns the work, reviews each feature, and helps the Senior Developer. It writes no code |
| Senior Developer | Claude Opus 5.6, effort `high` | Difficult or critical code, and help for the Developer |
| Developer | DeepSeek V4.1 Flash 1214, effort `max` | All other code |

`lpm team` shows the id of each role. The search in the code is not a role: each agent gives it to its sub-agent `explore` (Muse Ember 1.1, effort `max`). Do not create a ticket for a search.

## Select the role

Read the rows from the top. The first row that is true decides.

| The work | Role |
| --- | --- |
| Needs a decision, an account, a password or money | A person |
| Is a plan, or the review of a feature | Supervisor |
| Is a defect with an unknown cause, or a defect that occurs only sometimes | Senior Developer |
| Has a limit for speed, memory or load | Senior Developer |
| Changes a critical component: sign-in, permissions, payments, encryption, parallel work, or the deletion or migration of data | Senior Developer |
| Changes an interface that other teams or programs use | Senior Developer |
| Is a ticket that the Developer could not complete after help | Senior Developer |
| Is other code, a test, a document or a configuration | Developer |

- **Size is not difficulty.** Split a large and simple ticket. Do not give it to the Senior Developer.
- **A defect with a known cause is simple.** If the ticket names the cause and the correct behaviour, the Developer can do it.
- **In doubt, look at the damage.** If a test shows an error immediately, select the Developer. If an error can stay hidden or cannot be reversed, select the Senior Developer.
- **A decision is its own ticket.** Assign it to a person. The work then depends on it.

## Give a feature to one developer

Each developer works in its own branch. A feature is complete only when all its commits are in one branch. Thus:

1. **Assign all tickets of a feature to the same developer.**
2. If one part of a feature is difficult, make a separate feature for that part. Assign its tickets to the Senior Developer.
3. Connect the two features with `--depends-on`. The second one starts after the merge of the first one.
4. If you cannot separate the difficult part, assign the full feature to the Senior Developer.
5. Connect the next feature of a developer to its present feature in the same way.

| Item | Assignee |
| --- | --- |
| Epic | A person, who reviews it |
| Feature | Supervisor, who reviews it |
| Ticket in a feature | Developer or Senior Developer |

## Create the tickets

Search the board first, so that you do not create a copy. This example has a difficult part and a simple part:

```sh
lpm new feature "Limit the sign-in attempts" --parent APP-2 --assignee "Supervisor"
lpm new user_story "Block an account after 5 wrong passwords" --parent APP-3 --assignee "Senior Developer"
lpm new feature "Show the blocked accounts" --parent APP-2 --assignee "Supervisor" --depends-on APP-3
lpm new user_story "List the blocked accounts" --parent APP-5 --assignee "Developer"
```

For each ticket:

1. Write the body in a temporary file: the goal, acceptance criteria that are true or false, and the tests. The Developer needs exact criteria and the names of the files.
2. `lpm set <id> --body-file <file>`
3. `lpm comment <id> "Assigned to <role>, because <the row of the table>."`
4. `lpm move <id> --status ready`. A ticket with a different status does not start.

## Change the role later

- **The Developer asks for help.** The worker creates a ticket "Help with" for the Senior Developer. You do nothing.
- **The help was not sufficient.** Move the open tickets of the feature to the Senior Developer: `lpm move <id> --assignee "Senior Developer"`. Write in a comment which branch contains the finished commits, because the Senior Developer must merge it first.
- **The Senior Developer finishes a type of work without difficulty each time.** Give the next ticket of that type to the Developer.
