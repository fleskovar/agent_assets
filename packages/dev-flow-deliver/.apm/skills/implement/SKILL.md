---
name: implement
description: "Implement a piece of work based on a spec or set of tickets."
disable-model-invocation: true
---

Implement the work described by the user in the spec or tickets.

If the user passes a ticket reference, fetch it (and its spec, if any) from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

If the ticket is a bug and the "bug-fix-workflow" skill is installed, call the Skill tool with "bug-fix-workflow" and obey it for the build.

Otherwise, call the Skill tool with "test-driven-development" where possible, at pre-agreed seams.

If the work calls a framework or library in a way that this repo does not do yet, read the official documentation for the installed version first. Your memory can be of a different version. If you cannot find it, say that the call is unverified.

Call the Skill tool with "migrate-safely" if the work changes stored data or removes something that others use. Call it with "add-observability" if the work adds an endpoint, job, queue or external call that runs in production.

If you see a problem that is not part of this work, log it or name it in your report. Do not correct it here.

Run typechecking regularly, single test files regularly, and the full test suite once at the end.

Once done, commit your work to the current branch.

Then call the Skill tool with "code-review" to review all commits made in this session. Commit any fixes on top.

If the "verify-change" skill is installed and the work changes what a user or caller sees, call the Skill tool with "verify-change" after the review fixes. On FAIL, fix the cause, and review and verify again. Report the verdict to the user.

Last, update the ticket: check each criterion that has a passing test, and set the state that the issue tracker uses for finished work. If the ticket stays open, another agent does it again. If a criterion or the verification failed, leave the ticket open and say why on it.
