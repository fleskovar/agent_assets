# When apm refuses the installed files

Read this only if projects commit the installed content, or if your install command must work
in copied projects. Without the recovery below, users must move the files themselves. `apm`
prints the list of files.

## Cause

`apm` keeps a record of the files that it wrote, for one project folder on one machine. The
record is not in git. In a fresh clone, or in a project that someone copied or renamed, `apm`
has no record. It then accepts only files that are equal to the content of the package. A file
is different in these cases:

- The committed file is from an older version of the package.
- Git changed the line endings to CRLF at the checkout.
- The user edited the file.

| Command | Message | Exit code |
| --- | --- | --- |
| `apm install` | `no trustworthy local deployment baseline` | 1 |
| `apm uninstall <path>` | `Uninstall refused` | 1 |

`apm` changes nothing in these cases. `--trust-lockfile` lets `apm uninstall` delete the files
that match the hash in `apm.lock.yaml`. It does not delete the other files.

## Prevention

Use one of these:

- Do not commit the installed content.
- If you commit it, set `eol=lf` for it in `.gitattributes`. This prevents only the CRLF case.

## Recovery in the install command

Do this only after `apm` refused, and only one time. Use the same steps for the uninstall.

1. Read `deployed_file_hashes` from the entry in `dependencies` of `apm.lock.yaml` whose
   `local_path` is your path.
2. Ignore each file that a different package also lists. Ignore each path that points out of
   the project: the lockfile is a committed file, so do not trust it.
3. Compare each file with its hash, `sha256:<hex>`. If it is different, compare again with CRLF
   changed to LF. A file that matches is clean. A file that does not match has edits of the
   user.
4. Keep the content of all these files in memory, and delete the files.
5. Run the same `apm` command again.
6. If it fails, write all files back. If it succeeds, write only the edited files back, and
   print their names.

If you replace a different variant in the same command, write the edited files back at the end
of the full command. If not, the next `apm` step refuses them again.

If the package folder is gone, run the uninstall steps with `--trust-lockfile` immediately. Do
not wait for a refusal: `apm` can return 0 and leave files in the project.

Do not use `--force` as a replacement for these steps. It removes the edits without a message.

The lockfile is an internal format of `apm`. Test the recovery again with each new version of
`apm` that you support.

## Tests

1. Commit the installed content with an older version of the package. Clone with
   `git -c core.autocrlf=true clone`. The install command returns 0, and the files are current.
2. Copy the project folder, change the package and edit one installed file. The install command
   returns 0, and the edit is still there.
3. Do the same with the uninstall command. Only the edited file stays.
