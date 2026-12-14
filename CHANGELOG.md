# Changelog

User-visible changes to this repo. Format follows Keep a Changelog; entries
land under Unreleased until a release is cut.

## [Unreleased]

### Added

- `docs/QUICKSTART.md`: a five-minute path through install, one skill alone on
  a toy repo (`tdd`) and the full loop on a toy task.
- CI job `install-smoke`: installs with `install.sh` into a throwaway `HOME`,
  prints time to first success, and fails when the installed skill count does
  not match `--list`.
- `CHANGELOG.md`.

### Changed

- `install.sh --list` prints the skill count first, then every skill name, then
  every registered hook (omp pre-tool, Claude Code `PreToolUse`, git
  pre-commit).
- README install section leads with the shortest supported path, one command
  without flags. The `npx skills add` note now cites the CLI's documented
  discovery of `skills/<name>/SKILL.md`.
- `tests/install-test.sh` checks that every source skill lands, that `--list`
  reports the same count, and that a fresh `HOME` is empty after uninstall.

### Fixed

- `install.sh --uninstall` removes the directories it created once they are
  empty, stopping at `HOME`, so a clean install leaves nothing behind.
