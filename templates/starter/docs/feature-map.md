# Feature map

synced-at: -

The feature map is written from the user's point of view: each feature, the files it lives in, the path a user takes, the command that drives it and the evidence that proves it. Update `synced-at` to `git rev-parse HEAD` when you change the map or a mapped file. A feature with no evidence fails review. Run `sh scripts/check-feature-map.sh` after either changes; drift prints `stale:` and never fails the build.

| Feature | Paths | How a user reaches it | How to drive it | Evidence that proves it |
| --- | --- | --- | --- | --- |
