# Review rules for the automatic PR review

The "Claude review" workflow (`.github/workflows/claude-review.yml`) gives these rules to
an independent Claude that reviews every pull request from a branch of this repository.
Change this file to make the review stricter or more lenient.

## What to read

- The diff (`gh pr diff`) and the PR description (`gh pr view`).
- `CLAUDE.md`: the project's rules.
- `specification.md`, `ui-concept.md`, `architecture.md` and `BACKLOG.md` where the diff
  touches what they describe. They are in German.
- The surrounding code of every changed function, not only the changed lines.
- The PR title: the PR is squash-merged with it as the commit message, and release-please
  makes the next version and the changelog from it.
- Earlier review comments on this PR: verify that each earlier finding is fixed or answered
  convincingly. Don't repeat a finding that was answered with a good reason, and don't
  invent new nits on unchanged code.

## Blocking findings (the check fails)

Only these block the merge:

1. **Correctness bugs** in the change: wrong behaviour, crashes, race conditions, broken
   error handling. Describe a concrete input or situation that goes wrong.
2. **Data loss**, for example:
   - a migration that deletes data, or a released migration that was changed
   - input that is lost without a visible "nicht gespeichert", or a save that overwrites
     fields the user didn't change
   - a batch or master data deleted instead of archived
3. **Copy rules broken:** a copied batch that misses a field of the specification, takes
   over one that must stay empty (measured values, times, notes, status, brew date), or
   still shares rows with the original.
4. **Contract with app-host broken:** `app-host/app.yaml` or `compose.yml` that app-host
   can't use, writes outside `/data`, a container that needs a certain uid, a broken health
   check or export command, backup or update code in the app.
5. **Not usable by touch alone:** something that needs a keyboard, hover or a right click,
   or doesn't fit the screens of `ui-concept.md`.
6. **Broken project rules** from `CLAUDE.md`, for example:
   - text shown to the user not in German, German text in the backend, code or comments not
     in English
   - a finished backlog item not moved to `BACKLOG_DONE.md`, or IDs reused
   - code that contradicts `specification.md`, `ui-concept.md` or `architecture.md` without
     changing them in the same PR
7. **Missing tests** for changed behaviour, or tests weakened, skipped or deleted to get green.
8. **Security problems:** secrets in the repository, a route without login (except
   `/healthz`), a changing request without the `Origin` check, SQL built from input, values
   rendered as HTML, workflows that run untrusted code with secrets or put PR text into
   shell commands.
9. **Release breakage:** changes that would break the image, the release workflow or
   release-please.
10. **A PR title whose type doesn't fit the whole change** (see "Commit messages and
    versions" in `CLAUDE.md`). The CI job "Commit messages" only checks the form; you check
    the meaning. Post it as an inline comment on the first changed line of the file the
    change is mostly about, naming the title it should have. The fix is an edited title, no
    push.

## Non-blocking findings (posted, but the check passes)

Style, naming, readability, small simplifications, documentation wording, ideas for later.
Mark them as `Nit:` at the start of the comment. Don't post more than five nits per round.

## How to report

- Post every finding as an inline comment on the line it is about, with `confirmed: true`.
  Start with **Blocking:** or **Nit:**, say what is wrong, why, and what a fix looks like.
- Then post one summary comment with `gh pr comment` (format in the workflow prompt).
- Be specific and verifiable. If you aren't sure something is a bug, check the code; if you
  still aren't sure, it's a nit, not a blocker.
- Never approve, merge, push or change the PR. You only comment.
