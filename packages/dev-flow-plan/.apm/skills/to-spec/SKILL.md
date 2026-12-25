---
name: to-spec
description: "Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've already discussed."
disable-model-invocation: true
---

This skill takes the current conversation context and codebase understanding and produces a spec. Do NOT interview the user; just synthesize what you already know.

The issue tracker and triage label vocabulary should have been provided to you. If not, tell the user to run `/setup-matt-pocock-skills`.

## Process

1. Explore the repo to understand the current state of the codebase, if you haven't already. Use the project's domain glossary vocabulary throughout the spec, and respect any ADRs in the area you're touching.

2. Sketch out the seams at which you're going to test the feature. Existing seams should be preferred to new ones. Select public interfaces that are close to the rule they prove, and never private functions. The fewer seams across the codebase, the better.

Check with the user that these seams match their expectations.

If this changes a feature that already has a spec, write a **change spec** and do not edit the original. It has the same template with only what changes, and it starts with: the link to the original, what occurs today, and what must stay the same. Keep the IDs of the original. Take the next free ID for a new requirement. If the meaning of a requirement changes, give it a new ID, and list the old one in the change spec with `(retired in <version>)` after its text. When the change is released, move the result into the original and mark the change spec as done. The original always describes what exists.

3. Write the spec using the template below, then publish it to the project issue tracker. Apply the `ready-for-agent` triage label - no need for additional triage.

<spec-template>

## Problem Statement

The problem that the user is facing, from the user's perspective.

## Solution

The solution to the problem, from the user's perspective.

## User Stories

A LONG list of user stories, each with a permanent requirement ID. If the PRD already gives IDs, use them. If not, number from `FR-001`. Never renumber an ID or use it again. Each user story should be in the format of:

- FR-001: As an <actor>, I want a <feature>, so that <benefit>

<user-story-example>
- FR-001: As a mobile bank customer, I want to see balance on my accounts, so that I can make better informed decisions about my spending
</user-story-example>

This list of user stories should be extremely extensive and cover all aspects of the feature.

## Technical Requirements

What the system must do so that the user stories are possible. Omit this section if there is nothing that a user story does not already say. Each line has an ID and names the requirement that it serves:

- TR-001: <requirement> (for FR-001)
- NFR-001: <a quality with a number, such as a time or a limit>

## Implementation Decisions

A list of implementation decisions that were made. This can include:

- The modules that will be built/modified
- The interfaces of those modules that will be modified
- Technical clarifications from the developer
- Architectural decisions
- Schema changes
- API contracts
- Specific interactions

Do NOT include specific file paths or code snippets. They may end up being outdated very quickly.

Exception: if a prototype produced a snippet that encodes a decision more precisely than prose can (state machine, reducer, schema, type shape), inline it within the relevant decision and note briefly that it came from a prototype. Trim to the decision-rich parts, not a working demo, just the important bits.

## Testing Decisions

A list of testing decisions that were made. Include:

- A description of what makes a good test (only test external behavior, not implementation details)
- Which modules will be tested
- Prior art for the tests (i.e. similar types of tests in the codebase)

## Out of Scope

A description of the things that are out of scope for this spec. Also put here each good idea that came up and must wait, with the reason. If an idea comes up during the build, add it here and do not build it.

## Further Notes

Any further notes about the feature.

</spec-template>
