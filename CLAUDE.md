# Brau-App

Documents home-brewed batches ("Sude"): plan a batch, record the brew day, copy an old
batch to brew it again. FastAPI and SQLite, plain JavaScript modules without a build
step, one Docker container managed by [app-host](https://github.com/Robert2611/app-host).

- `specification.md`: requirements (German). What the app must do.
- `ui-concept.md`: screens and how they are used (German).
- `architecture.md`: how it does it (German). Data model, rules, saving, API.
- `plan.md`: how version 1 was built, step by step (German). Finished.
- `BACKLOG.md`: open work (German), see "Backlog".

Change these files in the same pull request when the code departs from them.

## Development

```bash
python3.13 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python -m playwright install chromium   # for the browser tests
python -m pytest -q                     # all tests
python -m pytest -q --ignore tests/browser   # without the browser

# run it on http://localhost:8000, without login
DB_PATH=data/brau.sqlite3 APP_HOST_STATUS_DIR=data/status uvicorn app.main:app --reload

app-host-validate app-host/app.yaml     # check the description file
docker build -t brau-app:test . && ci/test_image.sh brau-app:test   # the image, like app-host runs it
```

Set `PLAYWRIGHT_CHROMIUM_EXECUTABLE` to use a Chromium that is already installed (the
headless shell: the full Chrome handles the login differently).

## Rules

- Code, comments, file, field and command names are English. German text for the user is
  only in `app/static/` (and the labels in `app-host/app.yaml`). The API reports errors
  as `{code, params}`; the frontend translates them.
- Everything works by touch alone, in landscape and portrait: nothing needs a keyboard,
  hover or a right click. Tap targets are at least `--touch` (48px) high.
- Values are shown as text, never as HTML.
- **Saving:** every input saves itself through `saver.js` when it is left; there is no save
  button. Build pages from the fields in `fields.js`, and send other changes with
  `saver.save()`, never with `request()` directly.
- **Migrations** (`app/db/migrations.py`): append only. Never change a released one, never
  delete data in one.
- **Writes** go through `db.write()`, one at a time in one process. Don't add uvicorn workers.
- **Batches and master data are archived, never deleted.**
- **app-host's job stays there:** no backup, update or installation code in this app. It
  writes only to `/data` and runs under any uid. Settings in `app.yaml` must not start with
  `APP_`.
- Every change of behaviour comes with a test. Browser tests run on the three screens in
  `tests/browser/conftest.py`.

## Backlog

- `BACKLOG.md` holds only open items. Read it when picking up work.
- `BACKLOG_DONE.md` is the archive of closed items. Don't read it unless you need the
  history of an item.
- When you finish an item, move it in the same pull request from `BACKLOG.md` to the top of
  `BACKLOG_DONE.md`, add `**Erledigt:** <date> in <PR or commit>` and say in a
  `**Lösung:**` paragraph what was changed.
- Add new findings to `BACKLOG.md` with the next free ID (`B-xxx`), a "Bereich", a
  "Priorität" and a "Fertig, wenn" line, and update the next free ID at its top. IDs are
  never reused.
- When you work on a GitHub issue, give it a backlog item too, with the issue number in its
  title (`## B-xxx: <title> (Issue #<n>)`). The PR that resolves it says `Closes #<n>`.

## Commit messages and versions

PRs are squash-merged: the PR title becomes the one commit on `main`. release-please
computes the version and `CHANGELOG.md` from it, so **the PR title** is a Conventional
Commit in English. The CI job "Commit messages" checks its form, the review its meaning.

- `fix:` a bug fix → patch
- `feat:` new or changed behaviour the user notices → minor
- `!` after the type (`feat!:`): something stops working without action, e.g. a new
  required setting → major, before 1.0 only minor
- `perf:` and `revert:` appear in the changelog; `docs:`, `refactor:`, `test:`, `ci:`,
  `build:`, `chore:` and `style:` don't, and alone they make no release
- one PR, one type; a PR that adds a feature and fixes a bug is a `feat:`

A wrong title is fixed by editing it, no push needed.

## Releases

- `release-please.yml` keeps a release pull request open with the next version and the
  changelog. **The owner merges it** when a release is wanted; agents never do.
- Merging it creates the tag `v<x.y.z>` and the GitHub release. The tag starts
  `release.yml`: tests, then the image is built, tested and published as
  `ghcr.io/robert2611/brau-app:v<x.y.z>`. app-host on the VM finds it there.
- The first release is v0.1.0 (`initial-version`). For v1.0.0, set `"release-as": "1.0.0"`
  in `release-please-config.json` once and remove it after the release.
- The secret `RELEASE_PLEASE_TOKEN` is a fine-grained token of the owner for this
  repository with "Contents" and "Pull requests" read and write. GitHub starts no
  workflows for what the default token does: no CI on the release PR, no image for the tag.

## Automatic review and merge

Same as in app-host. Never push to `main`.

1. **Branch:** push to a `claude/<topic>` branch and open the PR from there.
2. **Review:** `claude-review.yml` runs an independent Claude on every push. It follows
   `.github/REVIEW.md` and posts **Blocking:** and **Nit:** comments. The check
   "Claude review" fails if anything blocks.
3. **Fixing:** the agent that opened the PR handles every comment: fix it or reply why
   not, then resolve the thread, nits too. Never skip or weaken a test to get green.
4. **Merging:** `auto-merge.yml` turns on GitHub auto-merge. GitHub merges once every
   required check is green and every conversation is resolved. Agents never merge or approve.
5. **Round limit:** after 3 rounds without passing the PR gets the label `needs-human`.
6. A PR that changes `claude-review.yml` can't be reviewed automatically and is merged by
   hand. So are PRs from other branches and the release PR.

Repository settings (owner): secrets `RELEASE_PLEASE_TOKEN` and `CLAUDE_CODE_OAUTH_TOKEN`
(from `claude setup-token`); auto-merge allowed; squash merge with the PR title as the
message; a ruleset for `main` that requires resolved conversations and the checks
"Commit messages", "Python tests", "Image test" and "Claude review", without approvals.
Until it requires them, `auto-merge.yml` fails on purpose.
