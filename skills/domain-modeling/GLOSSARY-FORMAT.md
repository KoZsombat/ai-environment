# GLOSSARY.md format

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/domain-modeling/GLOSSARY-FORMAT.md), MIT.

```md
# {Context name}

{One or two sentences on what this context is and why it exists.}

## Language

**Order**:
{a one or two sentence description}
_Avoid_: Purchase, transaction

**Invoice**:
A request for payment for an **Order**, sent to its **Customer** after delivery.
_Avoid_: Bill, payment request

**Customer**:
A person or organization that places an **Order**.
_Avoid_: Client, buyer, account
```

## Rules

- **Be opinionated.** When several words exist for one concept, pick one and list the rest under `_Avoid_`.
- **Keep definitions tight.** One or two sentences. Define what it is, not what it does.
- **Bold other terms** inside a definition, and let the sentence say how the two relate.
- **Only terms specific to this context.** General programming concepts do not belong, however often the project uses them.
- **Group under subheadings** when natural clusters appear. A flat list is fine otherwise.

## One context or several

One context, most repos: `.agents/GLOSSARY.md`.

Several: `.agents/GLOSSARY-MAP.md` lists each context, where it lives and how they relate.

```md
# Glossary map

## Contexts

- [Ordering](./ordering/GLOSSARY.md): receives and tracks customer orders
- [Billing](./billing/GLOSSARY.md): generates invoices and processes payments

## Relationships

- **Ordering -> Billing**: Ordering emits `OrderPlaced`; Billing consumes it to invoice.
- **Ordering <-> Billing**: shared `CustomerId` and `Money`.
```

Infer which applies: map present, read it; one glossary, single context; neither, create the root glossary on the first resolved term. When several contexts exist and the current topic is unclear, ask.
