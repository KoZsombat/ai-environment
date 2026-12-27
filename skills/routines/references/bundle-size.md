# Bundle size

## Trigger

- Shipped output size crosses the budget in the repo's config or a scheduled size review.
- A build report shows growth after a change.

## Run command

Discover the project's build and size-report entry points from its manifest scripts, build config or CI workflow. Build the shipped artifact as the project defines and run its size report, or list emitted files with their sizes. If no build or size command exists, stop and name the missing script.

## Deterministic check

- Compare emitted sizes against the budget or baseline recorded in the repo.
- The check returns exit 0 once the build passes and every emitted asset is within budget; it exits nonzero with the delta and the largest contributor.
- Run the same build command and configuration before and after the change.

## Next step

- Over budget: name the largest contributor and remove, split or defer it, then rerun.
- No budget recorded: propose recording the current size as the baseline in the repo's config, not a prose note; stop if the user must choose.
- Build fails: fix or revert before measuring.
