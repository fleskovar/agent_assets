# Unity from the command line and in CI

## Two ways

| | Unity CLI (`unity`) | The editor program (`Unity -batchmode …`) |
| --- | --- | --- |
| What it is | A separate tool from Unity that installs editors, runs tests and makes builds | A setting of the editor itself |
| Good | Finds and installs the right editor, readable results | Works everywhere, changes rarely |
| Bad | New, and still changing | Long commands, results in log files |

Install the CLI with `winget install Unity.CLI` on Windows. For macOS and Linux see the [documentation](https://docs.unity.com/en-us/unity-cli). Useful commands:

```bash
unity editors -i                                        # installed editors
unity install lts                                       # install the newest LTS version
unity test . --mode EditMode --output results.xml       # run tests
unity doctor                                            # check the installation
```

The tool is young, so check the [reference](https://docs.unity.com/en-us/unity-cli/reference) or `unity <command> --help` before you write commands into a script.

## The licence

- A build machine needs an activated licence. Store `UNITY_EMAIL`, `UNITY_PASSWORD` and `UNITY_SERIAL` as *secrets*, never in a file of the project.
- **Return the licence at the end, also after a failure.** A serial has a limited number of activations. If they are not returned, the next run is refused.
- A serial comes with a paid licence. For a free Personal licence, read the [GameCI instructions](https://game.ci/docs/github/getting-started/) and Unity's current terms.
- Pull requests from other people's copies of the project don't get secrets. The Unity job can't run there, but the .NET job can.
- Use an account only for the build, not your own.

## Choices

| Situation | Choice |
| --- | --- |
| Rules in plain C#, small team | Only the .NET job |
| Shaders, prefabs and packages change often | Add the Unity job |
| Builds for several platforms | [GameCI](https://game.ci/docs/github/getting-started/) has ready-made steps, or use Unity's own build service |
| Large project, slow import | A machine of your own that keeps the `Library` folder |

## Make it fast

- Keep the `Library` folder between runs, in a cache with a key made of the editor version and `Packages/packages-lock.json`.
- Use the exact editor version of `ProjectSettings/ProjectVersion.txt`.
- Run Unity only when `Assets`, `Packages` or `ProjectSettings` changed.
- If you use NuGetForUnity, restore its packages with its command-line tool **before** Unity opens the project. Otherwise nothing compiles.

The demo of the video took about 8 minutes for each run, most of it for the installation of the editor.
