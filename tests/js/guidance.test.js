import assert from "node:assert/strict";
import { test } from "node:test";

import {
  attemptGoal,
  blockingEarlier,
  createGuestStore,
  emptyEntry,
  entryAfterAttempt,
  formatTenths,
  goalMet,
  meetsPercent,
  newAttemptId,
  standardWpm,
  stateOfEntry,
  tempoMet,
  tempoOutcome,
  tempoTenths,
  upgradeEntry,
  withBestStars,
} from "../../static/js/guidance.js";

const rules = { goalPercent: 90, tempoMinAccuracy: 90, tempoMinChars: 150, tempoMinMs: 20000 };

function memoryStorage() {
  const data = new Map();
  return {
    getItem: (key) => (data.has(key) ? data.get(key) : null),
    setItem: (key, value) => data.set(key, String(value)),
    removeItem: (key) => data.delete(key),
  };
}

test("doel gebruikt ongeronde nauwkeurigheid", () => {
  assert.equal(goalMet(180, 20, rules), true);
  assert.equal(goalMet(179, 21, rules), false);
  assert.equal(meetsPercent(0, 0, 90), false);
});

test("gaststaat: één herkansing, dan keuze, bewust verder en gehaald", () => {
  let entry = emptyEntry();
  assert.equal(stateOfEntry(entry), "none");
  entry = entryAfterAttempt(entry, false);
  assert.equal(stateOfEntry(entry), "retry");
  entry = entryAfterAttempt(entry, false);
  assert.equal(stateOfEntry(entry), "choice");
  assert.equal(stateOfEntry({ ...entry, advanced: true }), "advanced");
  assert.equal(stateOfEntry(entryAfterAttempt(entry, true)), "met");
});

test("tempo: eerste meting is startpunt, volgende vergelijkt met vorige", () => {
  const measure = { correct: 300, errors: 0, length: 300, activeMs: 60000 };
  assert.equal(standardWpm(300, 60000), 60);
  const first = tempoOutcome(measure, null, rules);
  assert.deepEqual([first.qualifies, first.wpm, first.met], [true, 60, null]);
  const next = tempoOutcome(measure, 59, rules);
  assert.deepEqual([next.target_wpm, next.met], [60, true]);
  assert.equal(tempoOutcome(measure, 60, rules).met, false);
  assert.equal(tempoOutcome({ ...measure, activeMs: 19999 }, 10, rules).reason, "time");
  assert.equal(tempoOutcome({ ...measure, correct: 179, errors: 21 }, 10, rules).reason, "accuracy");
  assert.equal(tempoOutcome({ ...measure, length: 149 }, 10, rules).reason, "short");
});

test("gastopslag bewaart aantallen per tab en meldt blokkade eerlijk", () => {
  const storage = memoryStorage();
  const store = createGuestStore(() => storage);
  store.write("start-1-1", { lows: 1, met: false, advanced: false });
  const reloaded = createGuestStore(() => storage);
  assert.equal(reloaded.available, true);
  assert.equal(reloaded.read("start-1-1").lows, 1);
  assert.equal(reloaded.read("start-1-2").lows, 0);

  const blocked = createGuestStore(() => {
    throw new Error("geblokkeerd");
  });
  assert.equal(blocked.available, false);
  blocked.write("start-1-1", { lows: 1, met: false, advanced: false });
  assert.equal(blocked.read("start-1-1").lows, 1);

  const full = memoryStorage();
  const failing = createGuestStore(() => ({
    ...full,
    setItem: (key, value) => {
      if (!key.endsWith(":probe")) throw new Error("vol");
      full.setItem(key, value);
    },
  }));
  failing.write("start-1-1", { lows: 2, met: false, advanced: false });
  assert.equal(failing.available, false);
  assert.equal(failing.read("start-1-1").lows, 2);
});

test("poging-id is een canoniek uuid, ook zonder randomUUID", () => {
  const pattern = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
  const fallback = { getRandomValues: (bytes) => bytes.fill(171) };
  assert.match(newAttemptId(fallback), pattern);
  assert.match(newAttemptId(), pattern);
  assert.notEqual(newAttemptId(), newAttemptId());
});

test("gastopslag: leesfout na de probe vergeet de bekende staat niet en meldt dat", () => {
  const storage = memoryStorage();
  const store = createGuestStore(() => storage);
  store.write("start-1-1", { lows: 1, met: false, advanced: false });
  assert.equal(store.read("start-1-1").lows, 1);

  storage.getItem = () => {
    throw new Error("leesfout");
  };
  assert.equal(store.read("start-1-1").lows, 1);
  assert.equal(store.available, false);

  const corrupt = memoryStorage();
  const other = createGuestStore(() => corrupt);
  other.write("start-1-1", { lows: 2, met: false, advanced: false });
  corrupt.setItem("typgeit:begeleiding:v1", "{kapot");
  assert.equal(other.read("start-1-1").lows, 2);
  assert.equal(other.available, false);
  other.write("start-1-1", { lows: 3, met: false, advanced: false });
  assert.equal(other.read("start-1-1").lows, 3);
});

test("gastopslag: schrijffout na een leesbeurt houdt staat in geheugen en meldt dat", () => {
  const storage = memoryStorage();
  const store = createGuestStore(() => storage);
  store.write("start-1-1", { lows: 1, met: false, advanced: false });
  assert.equal(store.read("start-1-1").lows, 1);
  const realSet = storage.setItem;
  storage.setItem = (key, value) => {
    if (key.endsWith(":probe")) realSet(key, value);
    else throw new Error("vol");
  };
  store.write("start-1-1", { lows: 2, met: false, advanced: false });
  assert.equal(store.available, false);
  assert.equal(store.read("start-1-1").lows, 2);
  assert.deepEqual(Object.keys(store.entries()), ["start-1-1"]);
});

test("tempodoel: exact en ongerond, 4,99 haalt 5 niet", () => {
  assert.equal(tempoMet(5, 12000, 5), true);
  assert.equal(tempoMet(5, 12001, 5), false);
  assert.equal(tempoMet(499, 1200000, 5), false);
  assert.equal(tempoTenths(499, 1200000), 49);
  assert.equal(formatTenths(49), "4,9");
});

test("poging haalt alleen met nauwkeurigheid én tempo in dezelfde poging", () => {
  const goal = (correct, errors, activeMs) => attemptGoal({ correct, errors, activeMs }, 5, rules);
  assert.deepEqual(goal(90, 10, 12000 * 18), { accuracyMet: true, speedMet: true, met: true });
  assert.equal(goal(90, 10, 12000 * 18 + 1).met, false);
  assert.equal(goal(89, 11, 1000).met, false);
});

test("strikte stap: nooit keuze, 004-staat houdt toegang zonder gecombineerd doel", () => {
  const low = { lows: 3, met: false, advanced: false, v: 2 };
  assert.equal(stateOfEntry(low, true), "retry");
  assert.equal(stateOfEntry(low, false), "choice");
  const old = { lows: 0, met: true, advanced: false };
  assert.equal(stateOfEntry(old, true), "legacy");
  assert.equal(upgradeEntry(old, true).met, false);
  assert.equal(stateOfEntry({ lows: 2, met: false, advanced: false }, true), "retry");
  assert.equal(stateOfEntry(entryAfterAttempt(old, false, true), true), "legacy");
  assert.equal(stateOfEntry(entryAfterAttempt(low, true, true), true), "met");
});

test("beste sterren dalen nooit en blokkeren zoekt open strikte stap", () => {
  assert.equal(withBestStars({ ...emptyEntry(), stars: 4 }, 2).stars, 4);
  assert.equal(withBestStars(emptyEntry(), 3).stars, 3);
  assert.equal("stars" in withBestStars(emptyEntry(), 0), false);
  const entries = { a: { lows: 1, met: false, advanced: false, v: 2 } };
  const read = (slug) => entries[slug] || emptyEntry();
  const steps = [{ slug: "a", strict: true }, { slug: "b", strict: true }];
  assert.equal(blockingEarlier(read, steps).slug, "a");
  assert.equal(blockingEarlier(read, [{ slug: "a", strict: false }]), null);
});

test("gastopslag: clear wist opslag en geheugen en meldt eerlijk als dat niet kan", () => {
  const storage = memoryStorage();
  const store = createGuestStore(() => storage);
  store.write("start-1-1", withBestStars({ lows: 1, met: false, advanced: false }, 4));
  assert.equal(store.clear(), true);
  assert.equal(storage.getItem("typgeit:begeleiding:v1"), null);
  assert.deepEqual(store.entries(), {});
  assert.equal(createGuestStore(() => storage).read("start-1-1").lows, 0);
  assert.equal(store.available, true);

  const corrupt = memoryStorage();
  const repaired = createGuestStore(() => corrupt);
  corrupt.setItem("typgeit:begeleiding:v1", "{kapot");
  assert.deepEqual(repaired.entries(), {});
  assert.equal(repaired.available, false);
  assert.equal(repaired.clear(), true);
  assert.equal(repaired.available, true);

  const blocked = createGuestStore(() => {
    throw new Error("geblokkeerd");
  });
  blocked.write("start-1-1", { lows: 1, met: false, advanced: false });
  assert.equal(blocked.clear(), false);
  assert.equal(blocked.available, false);
  assert.deepEqual(blocked.entries(), {});

  const stuck = memoryStorage();
  const refusing = createGuestStore(() => ({
    ...stuck,
    removeItem: (key) => {
      if (!key.endsWith(":probe")) throw new Error("vast");
    },
  }));
  assert.equal(refusing.clear(), false);
  assert.equal(refusing.available, false);
});
