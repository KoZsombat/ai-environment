# Browser scenarios

Run the cases the change can break. Each case asserts behavior, never implementation detail; wait on conditions, never sleeps.

| Scenario | What it proves | Evidence |
| --- | --- | --- |
| Navigation | The route loads, the page title and URL are right, and the path reaches the feature | screenshot, final URL |
| Console and network | No unexpected console errors and no failed requests for the user path | console log, network log |
| CSS and layout | The element is visible, not clipped or overlapped, at 1440 and 390 | screenshots at both widths |
| Emulation | The flow holds at the chosen viewport, color scheme, locale or reduced motion | screenshot, emulation settings |
| Cookies and storage | Session persists across reload and logout clears it | request/response log, before/after state |
| Input | Typing, clicking, keyboard and form submit drive the real handler | short video, resulting state |

For each case record the action, the expected observable result, the actual result and the artifact path. A skipped case says why and is never counted as passed.
