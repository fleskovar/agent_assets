---
name: product-refinement
description: Refine a product spec by interview, and write each answer into the spec, the glossary and the ADRs. Use when the user wants a PRD, spec or product idea reviewed for gaps, sharpened or made ready to build, or when a written spec that you are about to plan or build from leaves product decisions open.
---

# Product refinement

Refine a product spec until someone can build it without inventing a product decision. You lead: find the gaps, ask about them, and improve the document as the answers come in.

Call the Skill tool twice, for "grilling" and "domain-modeling". They own how to interview, and how to write the glossary and the ADRs. This skill adds what to grill and where the answers go.

## 1. Find the spec

Look for it in what the user named, then in the repository, then in the issue tracker (`docs/agents/issue-tracker.md` says where that is). Read it together with `GLOSSARY.md`, the ADRs and the code that it touches.

If there is only an idea, write down what the user said, and nothing more, as a first draft where the repository keeps its specs. With no such place, use `docs/prd.md`.

Done when you can name the one document that receives the answers.

## 2. Find the gaps

A **gap** is a place where two good engineers would build different things, or where the spec contradicts itself, the glossary, an ADR or the code. Read the spec through each lens:

| Lens | What must be clear |
| --- | --- |
| Problem | Who has it, what they do today, and the evidence that it matters |
| Outcome | The number that shows success, its value today and its target |
| Users | Each kind of user, and what each one may see and do |
| Scope | The smallest version that solves the problem, and what waits, with the reason |
| Behaviour | Each requirement has an observable result that a test can prove |
| Edges | Empty, first use, limits, duplicates, simultaneous changes, failure, undo, deletion |
| Qualities | Speed, volume, privacy, security and accessibility, with numbers |
| Change | Existing users and data, dependencies, and how the feature reaches users |

Done when each lens has its gaps listed, or a reason why it has none.

## 3. Grill the gaps

The gaps are the design tree. Settle problem, outcome and scope first: a smaller scope removes questions from the other lenses.

In each question, quote the line or the requirement ID, and say what goes wrong if it stays open. Ask about the product. Leave a choice that no user can notice to the person who builds it.

Challenge what is written too, not only what is absent: a requirement that serves no stated problem is a candidate to cut.

## 4. Write each round into the spec

Update the document after each round, before you ask the next one. This records answers. The confirmation that "grilling" waits for is for work that starts from the spec.

- Rewrite the sentence that was unclear, so that the spec reads as one decision and not as a log of the interview.
- Keep the structure and the requirement IDs of the document. Give a new requirement the next free ID. Never renumber an ID or use it again.
- Put what waits under Out of Scope, with the reason. Put what the user cannot answer under Open Questions, with the person who can.
- If the feature is already released, leave the original as it is and write a change spec, as [to-spec](../to-spec/SKILL.md) describes.
- If the spec is in a place that other people read, such as an issue tracker, show the change and get a yes before the first write.

## 5. Close

Read the edited spec again through each lens, because answers create new gaps. Done when each gap is settled or is in Open Questions.

Then tell the user what changed, which decisions they made, and what is still open, and ask them to confirm. Suggest `/to-spec` if the result is not yet a spec that can be built, or `/to-tickets` if it is.

## If you came here in the middle of a task

Grill only the gaps that block that task. When they are settled and written down, continue the task.

## If nobody can answer

This applies when the user says that they will not answer, or when you run without a user. Do not wait, and do not present a guess as a decision of the user:

- If a gap is cheap to change later, use your recommended answer. Write it into the spec and mark it `(assumption)`.
- If it is expensive to change, or sets the problem, the outcome or the scope, put it in Open Questions with your recommendation.
- Put a change to a place that other people read in your answer, and leave that place as it is.

Finish with the list of assumptions, the riskiest one first.
