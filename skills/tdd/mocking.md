# When to mock

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/tdd/mocking.md), MIT. Changes: language-neutral pseudocode.

Mock at **system boundaries** only:

- external APIs (payment, email, third-party services)
- databases, sometimes; prefer a test database
- time and randomness
- the file system, sometimes

Do not mock:

- your own classes or modules
- internal collaborators
- anything you control

## Design for mockability

At a boundary, make the interface easy to substitute.

**1. Inject the dependency.**

```text
# easy to mock
process_payment(order, payment_client):
  return payment_client.charge(order.total)

# hard to mock: creates its own client and reads the environment
process_payment(order):
  client = new PaymentClient(env.STRIPE_KEY)
  return client.charge(order.total)
```

**2. Prefer specific operations over one generic fetcher.**

```text
# good: each operation is independently mockable
api = {
  get_user: (id) => fetch("/users/" + id),
  get_orders: (user_id) => fetch("/users/" + user_id + "/orders"),
  create_order: (data) => post("/orders", data),
}

# bad: mocking requires conditional logic inside the mock
api = { fetch: (path, options) => fetch(path, options) }
```

Each mock returns one shape. There is no conditional setup, and it is obvious which endpoint a test exercises.

## Mock drift

A mock that returns, raises or writes something the real dependency never would lets the test pass against behavior that does not exist. Take the mock's behavior from an independent source: a recorded response, the dependency's docs or types, or a contract test.
