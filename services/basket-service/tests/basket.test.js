const test = require("node:test");
const assert = require("node:assert/strict");

const basket = require("../src/index.js");

test("getClaims falls back to empty object", () => {
  assert.deepEqual(basket._private.getClaims({}), {});
});

test("response helper sets correlation id header", () => {
  const result = basket._private.response(200, { ok: true }, "corr-123");
  assert.equal(result.statusCode, 200);
  assert.equal(result.headers["x-correlation-id"], "corr-123");
  assert.equal(JSON.parse(result.body).ok, true);
});
