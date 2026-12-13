import assert from "node:assert/strict";
import { test } from "node:test";

import { MAX_NAME_LENGTH, diplomaName } from "../../static/js/diploma.js";

test("diplomaName vouwt witruimte samen en trimt", () => {
  assert.equal(diplomaName("  Mila   de \n Geit "), "Mila de Geit");
  assert.equal(diplomaName(""), "");
});

test("diplomaName knipt lange namen af op tekens, niet op halve tekens", () => {
  const long = "😀".repeat(MAX_NAME_LENGTH + 10);
  assert.equal([...diplomaName(long)].length, MAX_NAME_LENGTH);
  assert.equal(diplomaName("x ".repeat(100)).length <= MAX_NAME_LENGTH, true);
});

test("diplomaName laat markup ongemoeid (het scherm gebruikt textContent)", () => {
  assert.equal(diplomaName("<b>Bas</b> & co"), "<b>Bas</b> & co");
});

test("diplomaName negeert niet-tekst", () => {
  assert.equal(diplomaName(null), "");
  assert.equal(diplomaName(42), "");
});
