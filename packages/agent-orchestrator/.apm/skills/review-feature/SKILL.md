---
name: review-feature
description: Reviews a finished feature of an agent squad on a light-plan (lpm) board, then publishes it with a pull request or creates correction tickets. Use when the ticket of a supervisor agent is the review of a feature. Not for a normal code review.
---

# Review a feature of the squad

Your folder is a git worktree with the newest `main`. The comments of the child tickets contain their commits. The last commit contains the work of all child tickets. You do not change files yourself.

## 1. Examine the work

1. Run `git merge --no-edit <last commit>`. The folder then contains `main` with the feature.
2. If there is a conflict, run `git merge --abort`. Request this correction: "Run `git merge origin/main`, correct the files with conflicts, and run `git add` on them. Do not commit."
3. Read `git diff origin/main`. Compare it with each acceptance criterion of the feature and of its tickets.
4. Run the tests.
5. Look for critical work that a developer did, and not the Senior Developer: sign-in, permissions, payments, encryption, parallel work, or the deletion of data. Examine it line by line.
6. Check that the documents describe the new behaviour.

## 2. Publish a correct feature

1. `git branch --force feature/<id> <last commit>`
2. `git push origin feature/<id>`
3. `gh pr create --head feature/<id> --base main --title "<id>: <title>" --body "<what changed, and how you checked it>"`
4. `gh pr merge feature/<id> --merge`. Do not use `--squash`, because the branch of the developer must stay a part of `main`.

If a command fails, call `ask_for_help` with its output. Your last message is the result of the review.

## 3. Request a correction

Do not push. Create one ticket for each problem:

1. Write the file, the problem and the expected behaviour in a temporary file.
2. `lpm new bug "<title>" --parent <feature id>`
3. `lpm set <new id> --body-file <file>`
4. `lpm move <new id> --status ready --assignee <agent>`. Your ticket names this agent after "Done by", for example `python-developer-1`. Do not use a role, because the correction needs the branch of that agent.
5. After the last ticket, run `git reset --hard origin/main`.

You get the review again after the corrections. If the same problem comes back, change the assignee. See the skill `assign-tickets`.

## 4. Decide the next work

After a merge, search the board for the next feature. Create a ticket for each necessary item that is absent, with the status `backlog`. A person decides if it starts.

Call `ask_for_help` when a requirement is not clear, or when a change is a risk for data or security.
