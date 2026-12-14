import { test } from 'node:test';
import assert from 'node:assert/strict';
import { dollarsToCents, formatCents } from '../src/lib/money';

test('converts dollar input with up to two decimals into integer cents', () => {
  assert.equal(dollarsToCents('12.34'), 1234);
  assert.equal(dollarsToCents('5'), 500);
  assert.equal(dollarsToCents('0.01'), 1);
  assert.equal(dollarsToCents('7.5'), 750);
  assert.equal(dollarsToCents(' 10.00 '), 1000);
});

test('rejects malformed, zero, negative and sub-cent amounts', () => {
  const invalid = ['', '0', '0.00', '-1', '1.234', 'abc', '1e3', '.5', '12.'];

  for (const value of invalid) {
    assert.equal(dollarsToCents(value), null, `accepted ${JSON.stringify(value)}`);
  }
});

test('formats cents as dollars with two decimals', () => {
  assert.equal(formatCents(1234), '$12.34');
  assert.equal(formatCents(0), '$0.00');
  assert.equal(formatCents(5), '$0.05');
  assert.equal(formatCents(100000), '$1000.00');
});
