---
name: apm-marketplace
description: Keep an APM (Agent Package Manager, `apm`) marketplace up to date. Use when the task is to add, rename or remove a package in the marketplace, update `marketplace.json`, change package versions, release or tag the marketplace, turn a repository into a marketplace, or repair a failed `apm pack --check-versions` or `--check-clean`. To write the content of a package, use apm-package-authoring.
---

# Maintain an APM marketplace

This procedure is for one repository that contains the marketplace and its packages.

| File | Function |
| --- | --- |
| Root `apm.yml` | The source. Its `marketplace:` block lists the packages |
| `.claude-plugin/marketplace.json` | The catalog that users read. `apm pack` generates it |
| `packages/<name>/apm.yml` | The version and description of one package |

Never edit `marketplace.json` manually. Commit it together with the change that caused it:
users read the committed file, so a change without it does not reach them.

## The root manifest

```yaml
name: my-marketplace
version: 1.0.0
description: What this marketplace contains.
marketplace:
  owner:
    name: your-name
  outputs:
    claude: {}
  packages:
    - name: my-package
      source: ./packages/my-package
      category: development
      tags: [python, testing]
```

Leave `version` and `description` out of the entries. `apm pack` reads them from the
`apm.yml` of each package.

## After each change

| Change | Do this |
| --- | --- |
| Skill, agent or instruction text | Nothing in the catalog. Do the checks |
| Description or version of a package | `apm pack` |
| New package | Add an entry to `marketplace.packages`, then `apm pack` |
| Renamed package | Change the folder, the `name` in its `apm.yml`, the entry, and all dependencies on it. Then `apm pack` |
| Removed package | Remove the entry and all dependencies on it. Then `apm pack` |

Also update the package list in the README.

The checks do not find a package folder that has no entry. `apm marketplace check` also
passes when an entry points to a folder that does not exist. Compare the folders in
`packages/` with the entries yourself.

## Checks

Run these commands in the root of the repository:

```bash
apm marketplace check
apm pack --check-versions --check-clean
```

| Exit code of `apm pack` | Cause | Correction |
| --- | --- | --- |
| 3 | The versions do not agree | Set the same `version` in the root and in all packages |
| 4 | `marketplace.json` is not current | Run `apm pack` and commit the result |

These commands do not install anything. Test the changed packages in a scratch folder, as
the `apm-package-authoring` skill describes.

## Versions

With the default strategy, `lockstep`, the root `apm.yml` and all packages have the same
version. Change all of them together, also when only one package changed. To use a different
strategy, set `marketplace.versioning.strategy`.

| Part | When |
| --- | --- |
| Major | You removed or renamed a package, skill or agent, or moved a skill to a different package |
| Minor | You added a package, skill or agent |
| Patch | You corrected text and did not change the behavior |

## Release

1. Set the new `version` in the root `apm.yml` and in each `packages/*/apm.yml`.
2. Run `apm pack`.
3. Run the two check commands.
4. Commit all changes, including `marketplace.json`.
5. Tag that commit with the same version, and push the commit and the tag. Ask the user
   before you push or tag.

   ```bash
   git tag -a v1.1.0 -m "v1.1.0"
   git push origin HEAD v1.1.0
   ```

Never move or delete a published tag. Release a new patch version instead.

## Test the marketplace before you push

Register the root `apm.yml` with a temporary name:

```bash
apm marketplace add ./apm.yml --name my-marketplace-dev
apm marketplace browse my-marketplace-dev
```

Then, in a scratch folder:

```bash
apm install my-package@my-marketplace-dev --target claude
```

Remove the registration after the test: `apm marketplace remove my-marketplace-dev --yes`.

Use the path of the `apm.yml` file, not the path of the folder. For a folder that is a git
repository, APM reads the committed files and does not see your changes.

## What users do

```bash
apm marketplace add <owner>/<repo> --name <marketplace> --ref v1.1.0
apm install <package>@<marketplace>
```

Without `--ref`, the marketplace follows the default branch, and each push reaches new
installations immediately. With `--ref`, tell users in the release notes to register the
new tag.

For more, see the
[marketplace guide](https://microsoft.github.io/apm/producer/publish-to-a-marketplace/).
