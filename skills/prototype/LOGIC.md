# Logic prototype

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/prototype/LOGIC.md), MIT.

A single, self-contained HTML file that lets anyone drive a state model by clicking buttons. Use it for business logic, state transitions or data shape: the things that look reasonable on paper but feel wrong when pushed through real cases. Because it is one file with nothing to install, you can hand it to a designer, PM or domain expert.

## When this is the right shape

- "Does this state machine handle X then Y?"
- "Does this data model let me represent..."
- "What should the API look like before I write it?"
- Anything where someone wants to press buttons and watch state change.

If the question is "what should this look like", use [UI.md](UI.md).

## Process

### 1. State the question

Write down the state model and the question at the top of the demo, in a visible intro. A prototype that answers the wrong question is waste.

### 2. Isolate the logic

Put the actual logic in one script block as a small, pure module that could be lifted into the real code. The page around it is throwaway; this module is not.

Choose the shape that fits the question:

- pure reducer: `(state, action) -> state`
- explicit state machine
- a small set of pure functions over a plain data type
- a module with a clear method surface when it owns ongoing state

Keep it pure: no DOM, no document, no button handlers reaching inside. The page calls into it; nothing flows back.

### 3. Build the file

One HTML file with inline CSS and JS. No framework, bundler or server. It should open by double-click and survive being emailed.

Write it for a non-developer. Labels use domain language, not code. Lay it out:

1. Title and one-line explanation of the question.
2. Current state, rendered as a readable panel with labelled fields, re-rendered after every click. Call out what just changed.
3. Free-play buttons, one per action, always available.
4. Guided walkthroughs, one tab per scenario. Each has a short plain-language setup and the ordered buttons to press. Starting a walkthrough resets to a known state.

Pick scenarios that show the awkward cases: the happy path, a tricky edge, an attempt at something that should be illegal.

Keep it restrained: clean typography, generous spacing, one accent colour, no animation.

### 4. Hand it over

Open the file for the user. The interesting feedback is "wait, that should not be possible" or "I assumed X would be different". Those are bugs in the idea, which is the point.

### 5. Capture the answer

Lift the validated reducer, machine or function set into the real module. Move the HTML shell to a throwaway branch or delete it. Record the verdict and the question it settled.

## Anti-patterns

- Do not add tests. A prototype that needs tests is no longer a prototype.
- Do not wire it to the real database.
- Do not generalise.
- Do not blur the logic and the page.
- Do not reach for a framework, bundler or server.
- Do not ship the HTML shell.
