# Contributing

This world is built a month at a time, and most months still wait for their rows. A pull request that
fills one in, or fixes one, is welcome.

## Making a change

- Read `FORMAT.md` first: the folders, the rows and the rules for them. A month is a patch under
  `patches/<yyyy-mm>-<name>/`; its notes are linked from its `NOTES.md`.
- Keep a change to what one month changed, or one fix, and say in each row where it came from
  (`prov`), as the rows around it do: the patch notes it follows, quoted short, with their link.
- Rows you write are the world's own: give them `prov = { from = "authored", by = "Dereth Network", ... }`.
  You are credited in the commit that lands them (below).
- Nothing from the game's own files or installs goes in a row, a note or a commit: only what the
  public patch notes and the world database releases already say.

## What the pull request runs

Every pull request is checked here, with nothing secret and nothing written back
(`.github/workflows/pull-request.yml`):

- the world check over every layer;
- the release your change would make, built as a dry run, when it moves a version;
- `world diff`: each layer whose files your change touches, and what its world gains, loses and
  changes. It is the run's summary, for you and the reviewers.

## How it lands

This repository on GitHub is a mirror, so a pull request is never merged here.

1. A maintainer reviews it. Say in the pull request that you may contribute the change under this
   world's license, the GNU Affero General Public License version 3 (`LICENSE`).
2. The checks that need the game's data files run before it lands.
3. It lands upstream as one commit, authored by `Dereth Network Contributions`, with your name in a
   `Co-authored-by` line, and reaches this mirror from there.
4. The pull request is closed with a link to that commit. It shows as closed rather than merged.
