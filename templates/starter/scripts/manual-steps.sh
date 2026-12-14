#!/bin/sh
set -eu

# Manual steps for __PROJECT__. The agent never runs this; you do.
#
# Every command is commented, so running the script changes nothing and the
# file is safe in git. Copy a line out, fill in your own values, run it
# yourself. Secrets come from your environment or a password manager, never
# from a file in this repo.

cat <<'STEPS'
1. Create the remote and push the first commit.
   # git remote add origin <url> && git push -u origin HEAD

2. Protect the default branch: require the verify job and one review.
   # gh api -X PUT repos/<owner>/<repo>/branches/main/protection -f required_status_checks[strict]=true
   # or: Settings -> Branches -> Add rule -> require "verify"

3. Turn on two-factor authentication for every account that can merge.

4. Add the CI secrets the pipeline needs, reading each value from a prompt.
   # gh secret set REGISTRY_TOKEN
   # the pipeline reads it as $REGISTRY_TOKEN, e.g. printf '%s' "$REGISTRY_TOKEN" | <login command>

5. Point the dashboards and alerts at the verify job.

6. Rotate anything you pasted into a shell by hand.
STEPS

echo "done reading. nothing was changed."
