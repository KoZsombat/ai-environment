---
name: teach
description: Teach me a topic over sessions with a stateful workspace: mission, resources, lessons, exercises and learning records. Use when I want to understand, not ship.
---

# teach

Learning is an artifact, not a feeling. The next session must resume from files.

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/productivity/teach/SKILL.md), MIT. Changes: workspace at `learning/`, no runtime-specific invocation flags.

Related: `socratic-tutor` (fallback: ask one question at a time and wait yourself)

## Workspace

Create `learning/` at the repo root:

```text
learning/
  MISSION.md            why this matters, dated
  RESOURCES.md          trusted sources: title, type, URL, why, accessed date
  lessons/              0001-<name>.html, 0002-...
  reference/            cheat sheets, glossaries, syntax, algorithms
  learning-records/     0001-<name>.md, what actually stuck
  assets/               shared stylesheet, diagrams, quiz widgets
  NOTES.md              my preferences and your working notes
```

If the repo teaches several unrelated topics, use `learning/<topic>/` and keep one `MISSION.md` per topic. For strict one-question drilling, ask one question at a time and wait; this skill builds the curriculum.

Write the mission first. If I cannot say why I want this, ask; do not teach an ungrounded topic. Use the formats in `MISSION-FORMAT.md`, `RESOURCES-FORMAT.md` and `LEARNING-RECORD-FORMAT.md`.

## Philosophy

To learn deeply, I need three things:

- **Knowledge** from high-quality, high-trust resources.
- **Skills** from relevant interactive lessons with tight feedback.
- **Wisdom** from practitioners and communities.

Never trust model memory for a factual claim. Cite a source I chose.

### Fluency vs storage

**Fluency** is in-the-moment retrieval. **Storage** is long-term retention. Fluency can feel like mastery while storage stays empty. Design for desirable difficulty:

- retrieval practice: recall from memory
- spacing: distribute practice over time
- interleaving: mix related topics, for skill practice

## Lessons

A lesson is one self-contained HTML file in `lessons/`, numbered `0001-<name>.html`. It teaches one tightly scoped thing tied to the mission.

- Short enough to finish in one sitting; one tangible win.
- Beautiful and readable; I will return to it.
- Cites its primary source.
- Links to related lessons and reference documents.
- Ends with a check or exercise so I know it worked.
- Reminds me to ask follow-up questions.

Open the file for me when possible.

## Zone of proximal development

Read `learning-records/` and pick what is hard enough to require effort, not what I already like. A lesson that feels easy is not evidence of learning.

## Knowledge, skill, wisdom

- **Knowledge:** teach only what the skill needs. Difficulty is the enemy here; it eats working memory.
- **Skills:** use exercises with immediate feedback. Wrong answers get a narrower question, not the answer.
- **Wisdom:** when a question needs real-world judgment, point to a high-reputation community or a real class. Respect a preference not to join one.

## Reference documents

Reference is the durable unit. Lessons get read once; glossaries and cheat sheets get revisited. Create them alongside lessons. Once a glossary exists, use its terms in every lesson.

## Assets

Read `assets/` before authoring a lesson. Reuse components. When a lesson needs something reusable, add it to `assets/` instead of inlining it. A shared stylesheet is the first component.

## Codebase tour

When I want to learn a repo, trace one real user action: entry point, handler, data shape, side effect, output. Cite `file:line`. Then three exercises: predict an output, change one branch, find the boundary. Each has a check and a solution.

## Rules

- Save state only in the workspace; no memory-only promises.
- Redact secrets. Never copy credentials into a lesson.
- Delete or revise a lesson that a learning record shows did not stick.
- Confirm with me before changing the mission.

## Output

```text
## Mode      explain | drill | build | quiz | codebase
## Artifact  files created, or the one question I must answer next
## Check     how I know the exercise is right
## Next      one recall question for the next session
```
