# Give a coding agent access to Unity

| Way | What the agent can do | Use it |
| --- | --- | --- |
| **Files and `dotnet test`** | Rules, config, scripts | Always first. Fast and safe |
| **Unity from the command line** | Compile, Edit Mode tests, builds | To check scripts. The editor must be closed |
| **Unity CLI with the Pipeline package** | Control the open editor: scenes, prefabs, own commands | For work that needs the editor |
| **MCP through the Unity CLI** | The same, for agents that can't run commands | Only if the agent has no command line |

The MCP server inside Unity's package `com.unity.ai.assistant`, which the video shows, is **deprecated**. Unity
[replaces it with the CLI](https://docs.unity.com/en-us/unity-cli/replace-mcp-server-unity-cli). MCP packages from other makers are not affected.

## Set it up

1. Commit your work. Only then can you undo what the agent does.
2. Install the Unity CLI, then run `unity pipeline install` in the project (Unity 6.0 or newer).
3. **Use Pipeline 0.8.0 or newer.** Older versions listen on all network interfaces, so other computers in the network can reach the editor.
4. `unity command` lists what is possible. `unity skill install <agent>` gives the agent Unity's own instructions.
5. For an agent without a command line: `unity mcp configure <client>`.

Read the [security page](https://docs.unity.com/en-us/unity-cli/unity-cli-security) before that. A connected agent can run any C# code in the editor, **with all rights of your user account**.
Don't connect an agent that reads text from strangers, such as public issues, at the same time.

## Your own commands

The general command "run this code" works, but the agent then easily does more than you asked. For a job that repeats, write a specific command:

- **One job, clear name:** "convert materials", not "edit assets".
- **Few choices:** `all` or `selected`, not free text.
- **Errors that help:** what failed, and what to try next.
- **Refuse in bad moments:** in play mode, during compilation, with unsaved scenes.
- **Show before changing:** a list of what would change, and only then the change.
- **Report the result:** how many changed, how many were skipped, and why.

## Rules for the agent

- Edit code and config as files. Use the editor only for scenes, prefabs and import settings.
- After a change in scripts, wait for the compiler, and read the console.
- Never edit scene or prefab files as text if the editor is available, because broken IDs are hard to see.
- Look at the difference in Git at the end. Scenes often contain changes that nobody wanted.

**Seen in:** [Build Custom Unity MCP Tools](https://www.youtube.com/watch?v=VPjo-M6mPkE)
