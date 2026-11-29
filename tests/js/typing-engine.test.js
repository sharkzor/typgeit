import assert from "node:assert/strict";
import { test } from "node:test";

import { createEngine, encouragement, formatSeconds, ratingForAccuracy } from "../../static/js/typing-engine.js";

function clock() {
  let t = 0;
  return { now: () => t, advance: (ms) => (t += ms) };
}

test("correcte toetsen schuiven op en eindigen met done", () => {
  const c = clock();
  const e = createEngine("ab", c.now);
  assert.equal(e.press("a"), "correct");
  assert.equal(e.press("b"), "done");
  const s = e.state();
  assert.equal(s.done, true);
  assert.equal(s.correct, 2);
  assert.equal(s.accuracy, 100);
});

test("foute toets telt als fout, blijft op dezelfde plek en kan hersteld worden", () => {
  const e = createEngine("ab", clock().now);
  assert.equal(e.press("x"), "error");
  let s = e.state();
  assert.equal(s.index, 0);
  assert.equal(s.errors, 1);
  assert.equal(s.errorAtIndex, true);
  e.clearError();
  assert.equal(e.state().errorAtIndex, false);
  assert.equal(e.press("x"), "error");
  assert.equal(e.press("a"), "correct");
  s = e.state();
  assert.equal(s.errorAtIndex, false);
  assert.equal(s.errors, 2);
  assert.equal(s.accuracy, 33);
});

test("nauwkeurigheid staat los van snelheid", () => {
  const slow = clock();
  const fast = clock();
  const a = createEngine("abc", slow.now);
  const b = createEngine("abc", fast.now);
  for (const k of "abc") {
    slow.advance(5000);
    a.press(k);
    fast.advance(100);
    b.press(k);
  }
  assert.equal(a.state().accuracy, b.state().accuracy);
});

test("pauzetijd telt niet mee in actieve tijd", () => {
  const c = clock();
  const e = createEngine("abc", c.now);
  e.press("a");
  c.advance(1000);
  assert.equal(e.pause(), true);
  c.advance(60000);
  assert.equal(e.state().activeMs, 1000);
  assert.equal(e.press("b"), "ignored");
  assert.equal(e.resume(), true);
  c.advance(500);
  e.press("b");
  c.advance(500);
  e.press("c");
  assert.equal(e.state().activeMs, 2000);
});

test("pauzeren voor de start of na afloop kan niet; tijd start bij eerste toets", () => {
  const c = clock();
  const e = createEngine("a", c.now);
  c.advance(9000);
  assert.equal(e.pause(), false);
  e.press("a");
  assert.equal(e.state().activeMs, 0);
  assert.equal(e.pause(), false);
});

test("speciale toetsen en meerletterige waarden worden genegeerd", () => {
  const e = createEngine("a", clock().now);
  for (const k of ["Shift", "Dead", "Enter", "", undefined, 5]) {
    assert.equal(e.press(k), "ignored");
  }
  assert.equal(e.state().errors, 0);
});

test("hoofdletters en leestekens worden exact vergeleken", () => {
  const e = createEngine("D?", clock().now);
  assert.equal(e.press("d"), "error");
  assert.equal(e.press("D"), "correct");
  assert.equal(e.press("?"), "done");
});

test("opmaakhulpen", () => {
  assert.equal(formatSeconds(12340), "12,3 seconden");
  assert.equal(formatSeconds(75000), "1 min 15 s");
  assert.match(encouragement(100), /Geit gedaan/);
  assert.doesNotMatch(encouragement(10), /slecht|fout!|mislukt/i);
  assert.ok(encouragement(null));
});

test("een afgeronde oefening verdient 1–5 sterren met inclusieve drempels", () => {
  const thresholds = [60, 75, 85, 95];
  for (const [accuracy, stars] of [
    [null, 0], [0, 1], [59, 1], [60, 2], [74, 2], [75, 3],
    [84, 3], [85, 4], [94, 4], [95, 5], [100, 5],
  ]) {
    assert.equal(ratingForAccuracy(accuracy, thresholds), stars, `accuracy=${accuracy}`);
  }
});

test("sterren gebruiken de meegegeven serverdrempels en afgeronde nauwkeurigheid", () => {
  const e = createEngine("a".repeat(189), clock().now);
  for (const key of "x".repeat(11) + "a".repeat(189)) e.press(key);
  assert.equal(e.state().accuracy, 95);
  assert.equal(ratingForAccuracy(e.state().accuracy, [60, 75, 85, 95]), 5);
  assert.equal(ratingForAccuracy(e.state().accuracy, [70, 80, 90, 100]), 4);
});
