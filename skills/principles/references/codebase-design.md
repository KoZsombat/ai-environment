# Codebase design: deep modules

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/codebase-design/SKILL.md), MIT. Changes: examples are language-neutral.

A **deep module** puts a lot of behavior behind a small interface at a clean seam, and is testable through that interface. The aim is leverage for callers, locality for maintainers, and testability for everyone.

## Glossary

Use these terms exactly. Do not substitute "component", "service", "API" or "boundary"; the consistent language is the point.

- **Module:** anything with an interface and an implementation. Scale-agnostic: a function, class, package, or a tier-spanning slice. Avoid: unit, component, service.
- **Interface:** everything a caller must know to use the module correctly: the type signature, plus invariants, ordering, error modes, required configuration and performance. Avoid: API or signature, which are only the type-level surface.
- **Implementation:** the body of code inside a module. Distinct from an **adapter**: a small adapter can have a large implementation and the reverse. Use "adapter" when the seam is the topic.
- **Depth:** leverage at the interface. How much behavior a caller or test can exercise per unit of interface they must learn. Deep: a lot of behavior behind a small interface. Shallow: the interface is nearly as complex as the implementation.
- **Seam:** a place where behavior can change without editing in that place; the location of a module's interface. Where the seam goes is its own decision. Avoid: boundary, which is overloaded with bounded context.
- **Adapter:** a concrete thing that satisfies an interface at a seam. A role, not a substance.
- **Leverage:** what callers get from depth: more capability per unit of interface learned.
- **Locality:** what maintainers get from depth: change, bugs and verification concentrate in one place.

## Deep vs shallow

```text
Deep module                     Shallow module
+---------------------+         +---------------------------------+
|   Small interface   |         |        Large interface          |
+---------------------+         +---------------------------------+
|                     |         |     Thin implementation         |
| Deep implementation |         |     (mostly passes through)     |
|                     |         +---------------------------------+
+---------------------+
```

When designing an interface, ask:

- Can I reduce the number of methods?
- Can I simplify the parameters?
- Can I hide more complexity inside?

## Principles

- **Depth is a property of the interface**, not the implementation. A deep module can be internally composed of small, swappable parts; they are not part of the interface. A module can have internal seams used by its own tests, plus the external seam at its interface.
- **The deletion test.** Imagine deleting the module. If complexity vanishes, it was a pass-through. If complexity reappears across N callers, it earned its keep.
- **The interface is the test surface.** Callers and tests cross the same seam. If a test has to reach past the interface, the module shape is probably wrong.
- **One adapter is a hypothetical seam; two adapters make it real.** Do not introduce a seam unless something actually varies across it.

## Designing for testability

1. **Accept dependencies, do not create them.** Pass the payment client in; do not construct it inside.
2. **Return results, do not produce side effects.** A function that calculates a discount is easier to test than one that mutates a cart.
3. **Keep the surface small.** Fewer methods and parameters mean less setup and fewer tests.

## Deepening

- Find the shallow modules: big interface, little behavior, or a wrapper with one caller.
- Move behavior behind the interface until callers need to know less.
- Put the seam where the dependency varies: external service, filesystem, clock, randomness.
- Keep the old path until every caller is migrated, then delete it.
- If a test only works with a mock of an internal collaborator, the seam is probably in the wrong place.
