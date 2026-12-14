# Good and bad tests

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/tdd/tests.md), MIT. Changes: language-neutral pseudocode.

## Good tests

Test through a real interface, not mocks of internal parts.

```text
test "user can check out with a valid cart":
  cart = create_cart()
  cart.add(product)
  result = checkout(cart, payment_method)
  assert result.status == "confirmed"
```

Characteristics:

- Tests behavior users or callers care about.
- Uses the public API only.
- Survives internal refactors.
- Describes what, not how.
- One logical assertion per test.

## Bad tests

Implementation-detail tests are coupled to internal structure.

```text
test "checkout calls payment service":
  mock_payment = mock(payment_service)
  checkout(cart, payment)
  assert mock_payment.process.called_with(cart.total)
```

Red flags:

- Mocking internal collaborators.
- Testing private methods.
- Asserting call counts or order.
- Breaks on a refactor with no behavior change.
- Test name describes how, not what.
- Verifies through a side channel instead of the interface.

```text
# bad: bypasses the interface
test "create user saves to database":
  create_user(name)
  row = db.query("select * from users where name = ?", name)
  assert row is not empty

# good: verifies through the interface
test "create user makes the user retrievable":
  user = create_user(name)
  retrieved = get_user(user.id)
  assert retrieved.name == name
```

## Tautological tests

The expected value restates the implementation, so the test passes by construction.

```text
# bad: expected value recomputed the way the code computes it
test "total sums line items":
  items = [{price: 10}, {price: 5}]
  expected = sum(item.price for item in items)
  assert calculate_total(items) == expected

# good: independent known literal
test "total sums line items":
  assert calculate_total([{price: 10}, {price: 5}]) == 15
```
