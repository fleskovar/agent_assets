# dev-flow-plan

From an idea to tickets that an agent can build: interviews, research, prototypes, specs, tickets and issue triage. It also installs `dev-flow`.

## Install

```bash
apm install dev-flow-plan@agent-assets --target claude
```

## Skills

| Name | What it does |
| --- | --- |
| `/grill-me` | An interview that makes a plan clear |
| `/grill-with-docs` | The same interview, which also writes the glossary and the decisions |
| `product-refinement` | Find the gaps in a product spec, interview you about them, and write the answers into the spec, the glossary and the decisions |
| `/wayfinder` | Split work that is too large for one session into a map of decisions, and resolve them one at a time |
| `research` | Examine a question in reliable sources, and save the result in the repository |
| `prototype` | Build something small and temporary to answer a design question |
| `/to-questionnaire` | Write questions for a person who knows what you do not know |
| `/to-spec` | Write a spec from the conversation, with a permanent ID for each requirement |
| `/to-tickets` | Split the spec into small tickets that name what blocks them |
| `/triage` | Classify, check and prepare incoming issues and pull requests |

A name with `/` starts only when you type it. The agent starts the others itself when they fit the task.

## Good to know

- The usual order is `/grill-with-docs`, `/to-spec`, `/to-tickets`. Then build with `dev-flow-deliver`.
- `product-refinement` is the version of `/grill-with-docs` for product specs that the agent can start itself.
- Run `/setup-matt-pocock-skills` first. It records where specs and tickets go.

The [main README](../../README.md) has the setup, the other packages and the known issues.
