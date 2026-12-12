// Pure begeleidingslogica zonder DOM, gespiegeld aan apps/course/guidance.py.
// De drempels komen als `rules` van de pagina; zo zijn er geen losse kopieën van de getallen.

export const GUEST_KEY = "typgeit:begeleiding:v1";

// Ongeronde verhouding in gehele getallen: 179 van 200 (89,5%) haalt 90% niet.
export function meetsPercent(correct, errors, percent) {
  const total = correct + errors;
  return total > 0 && 100 * correct >= percent * total;
}

export function goalMet(correct, errors, rules) {
  return meetsPercent(correct, errors, rules.goalPercent);
}

// Ongeronde snelheid: juist / 5 per actieve minuut, dus correct * 12000 / activeMs, in gehele
// getallen vergeleken. 4,99 woorden per minuut haalt een doel van 5 niet.
export function tempoMet(correct, activeMs, goal) {
  return activeMs > 0 && correct * 12000 >= goal * activeMs;
}

// Beide doelen in dezelfde poging; `tempoGoal` is null bij een opdracht met nieuwe toetsen.
export function attemptGoal({ correct, errors, activeMs }, tempoGoal, rules) {
  const accuracyMet = goalMet(correct, errors, rules);
  const speedMet = tempoGoal === null || tempoGoal === undefined ? null : tempoMet(correct, activeMs, tempoGoal);
  return { accuracyMet, speedMet, met: accuracyMet && speedMet !== false };
}

// Tempo op een tiende naar beneden afgekapt, zodat een net gemist doel nooit als gehaald oogt.
export function tempoTenths(correct, activeMs) {
  const numerator = correct * 120000;
  return (numerator - (numerator % activeMs)) / activeMs;
}

export function formatTenths(tenths) {
  return `${Math.floor(tenths / 10)},${tenths % 10}`;
}

// Gestandaardiseerde woorden per minuut (5 tekens = 1 woord), op hele getallen afgerond.
export function standardWpm(length, activeMs) {
  const numerator = 2 * length * 12000 + activeMs;
  const denominator = 2 * activeMs;
  return (numerator - (numerator % denominator)) / denominator;
}

export function tempoReason({ correct, errors, length, activeMs }, rules) {
  if (!meetsPercent(correct, errors, rules.tempoMinAccuracy)) return "accuracy";
  if (length < rules.tempoMinChars) return "short";
  if (activeMs < rules.tempoMinMs) return "time";
  return null;
}

// Uitkomst voor één poging; `previousWpm` is het referentiepunt van vóór die poging (of null).
export function tempoOutcome(measure, previousWpm, rules) {
  const reason = tempoReason(measure, rules);
  if (reason) {
    return { qualifies: false, reason, wpm: null, previous_wpm: previousWpm, target_wpm: null, met: null };
  }
  const wpm = standardWpm(measure.length, measure.activeMs);
  const target = previousWpm === null ? null : previousWpm + 1;
  return {
    qualifies: true,
    reason: null,
    wpm,
    previous_wpm: previousWpm,
    target_wpm: target,
    met: target === null ? null : wpm >= target,
  };
}

// Gaststaat per slug: { lows, met, advanced, released, stars, v }. Alleen aantallen en de beste
// sterren, nooit tekst. `v` ontbreekt bij de oude staat van 004 (alleen lows/met/advanced); die
// wordt bij het lezen expliciet vertaald in `upgradeEntry` zodat een lopende tab niets kwijtraakt.
export function emptyEntry() {
  return { lows: 0, met: false, advanced: false, released: false, v: 2 };
}

// Zet een oude 004-staat om. Bij een tempo-opdracht (`strict`) was "doel gehaald" alleen een
// nauwkeurigheidsdoel: dat blijft toegang geven (`released`) maar is geen gecombineerd doel.
export function upgradeEntry(entry, strict = false) {
  if (entry.v === 2) return entry;
  const base = { ...emptyEntry(), ...entry, v: 2 };
  return strict ? { ...base, met: false, released: entry.met === true || entry.released === true } : base;
}

export function stateOfEntry(entry, strict = false) {
  const e = upgradeEntry(entry, strict);
  if (e.met) return "met";
  if (strict) {
    if (e.released) return "legacy";
    if (e.advanced) return "advanced";
    return e.lows >= 1 ? "retry" : "none";
  }
  if (e.advanced) return "advanced";
  if (e.lows >= 2) return "choice";
  if (e.lows === 1) return "retry";
  return "none";
}

export function entryAfterAttempt(entry, met, strict = false) {
  const e = upgradeEntry(entry, strict);
  return met ? { ...e, met: true } : { ...e, lows: e.lows + 1 };
}

// De beste sterren van één echte poging; een lagere poging verlaagt dit nooit.
export function withBestStars(entry, stars) {
  const best = Math.max(entry.stars || 0, stars);
  return best > 0 ? { ...entry, stars: best } : entry;
}

// Eerste eerdere tempo-opdracht met een open doel: die houdt in dit tabblad de volgende dicht.
export function blockingEarlier(read, steps) {
  return steps.find((step) => step.strict && stateOfEntry(read(step.slug), true) === "retry") || null;
}

export function isForward(state) {
  return state !== "retry" && state !== "choice";
}

// Tijdelijke gastopslag per tab. Als sessionStorage ontbreekt, onleesbaar of vol raakt, blijft de
// reeds bekende staat in het geheugen staan en meldt `available` dat eerlijk (nooit stil vergeten).
export function createGuestStore(getStorage, key = GUEST_KEY) {
  const memory = {};
  let storage = null;
  let backing = null;
  let available = true;
  try {
    storage = getStorage();
    storage.setItem(`${key}:probe`, "1");
    storage.removeItem(`${key}:probe`);
    backing = storage;
  } catch {
    storage = null;
    available = false;
  }

  function fail() {
    storage = null;
    available = false;
  }

  function readAll() {
    if (!storage) return memory;
    try {
      const data = JSON.parse(storage.getItem(key) || "{}");
      if (!data || typeof data !== "object" || Array.isArray(data)) throw new Error("onleesbaar");
      for (const [slug, entry] of Object.entries(data)) memory[slug] = entry;
    } catch {
      fail();
    }
    return memory;
  }

  const clean = (entry) => {
    if (!entry || typeof entry !== "object") return emptyEntry();
    const base = {
      lows: typeof entry.lows === "number" ? entry.lows : 0,
      met: entry.met === true,
      advanced: entry.advanced === true,
      released: entry.released === true,
    };
    if (Number.isInteger(entry.stars) && entry.stars >= 1 && entry.stars <= 5) base.stars = entry.stars;
    if (entry.v === 2) base.v = 2;
    return base;
  };

  return {
    get available() {
      return available;
    },
    read(slug) {
      return clean(readAll()[slug]);
    },
    entries() {
      const all = readAll();
      return Object.fromEntries(Object.keys(all).map((slug) => [slug, clean(all[slug])]));
    },
    // Wist alles wat dit tabblad onthoudt, ook de reeds bekende staat in het geheugen. Geeft true
    // alleen als de opslag echt leeg is gemaakt; zonder bruikbare opslag false (nooit stil slagen).
    clear() {
      for (const slug of Object.keys(memory)) delete memory[slug];
      if (!backing) return false;
      try {
        backing.removeItem(key);
      } catch {
        fail();
        return false;
      }
      storage = backing;
      available = true;
      return true;
    },
    write(slug, entry) {
      readAll();
      memory[slug] = entry;
      if (!storage) return;
      try {
        storage.setItem(key, JSON.stringify(memory));
      } catch {
        fail();
      }
    },
  };
}

// Willekeurig poging-id; werkt ook zonder veilige context (randomUUID bestaat dan niet).
export function newAttemptId(cryptoObject = globalThis.crypto) {
  if (cryptoObject && typeof cryptoObject.randomUUID === "function") return cryptoObject.randomUUID();
  const bytes = new Uint8Array(16);
  cryptoObject.getRandomValues(bytes);
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  const hex = [...bytes].map((byte) => byte.toString(16).padStart(2, "0")).join("");
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}
