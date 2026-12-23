// Run with: node --test tests/pagerank.test.mjs
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fillDeadEnds, groupShare, rank, topPages } from "../js/pagerank.js";

const read = (path) => JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const network = read("../data/network.json");
const expected = read("./expected.json");
const S = fillDeadEnds(network.matrix);
const { groups, names } = network;

const close = (actual, wanted, label) =>
  assert.ok(
    Math.abs(actual - wanted) <= expected.tolerance,
    `${label}: got ${actual}, expected ${wanted}`
  );

test("reference file has the 7 cases", () => {
  assert.equal(expected.cases.length, 7);
});

for (const c of expected.cases) {
  test(`damping ${c.damping}: ranks and ${c.iterations} iterations`, () => {
    const { r, iterations } = rank(S, c.damping);
    assert.equal(iterations, c.iterations);
    assert.equal(r.length, c.rank.length);
    r.forEach((value, i) => close(value, c.rank[i], names[i]));
    groups.forEach((g, i) => {
      if (g === "hub") close(r[i], c.hubEach, names[i]);
      if (g === "gate") close(r[i], c.gate, names[i]);
    });
    close(groupShare(r, groups, "sink"), c.sinkTotal, "trap total");
    close(r.reduce((a, b) => a + b, 0), 1, "sum of all ranks");
  });
}

test("every row of S sums to 1 and the source matrix is unchanged", () => {
  const before = JSON.stringify(network.matrix);
  fillDeadEnds(network.matrix).forEach((row, i) =>
    close(row.reduce((a, b) => a + b, 0), 1, `row ${i}`)
  );
  assert.equal(JSON.stringify(network.matrix), before);
});

test("a trap page overtakes the hubs between 0.83 and 0.84", () => {
  const first = (d) => groups[topPages(rank(S, d).r, 1)[0].index];
  assert.equal(first(0.83), "hub");
  assert.equal(first(0.84), "sink");
});

test("pages with equal rank share a place", () => {
  const places = topPages(rank(S, 0.2).r, 3).map((p) => p.place);
  assert.deepEqual(places, [1, 1, 3]);
});
