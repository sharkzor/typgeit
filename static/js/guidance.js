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

// Gaststaat per routestap: { lows, met, advanced }. Alleen aantallen, nooit tekst.
export function emptyEntry() {
  return { lows: 0, met: false, advanced: false };
}

export function stateOfEntry(entry) {
  if (entry.met) return "met";
  if (entry.advanced) return "advanced";
  if (entry.lows >= 2) return "choice";
  if (entry.lows === 1) return "retry";
  return "none";
}

export function entryAfterAttempt(entry, met) {
  return met ? { ...entry, met: true } : { ...entry, lows: entry.lows + 1 };
}

export function isForward(state) {
  return state !== "retry" && state !== "choice";
}

// Tijdelijke gastopslag per tab. Als sessionStorage ontbreekt, onleesbaar of vol raakt, blijft de
// reeds bekende staat in het geheugen staan en meldt `available` dat eerlijk (nooit stil vergeten).
export function createGuestStore(getStorage, key = GUEST_KEY) {
  const memory = {};
  let storage = null;
  let available = true;
  try {
    storage = getStorage();
    storage.setItem(`${key}:probe`, "1");
    storage.removeItem(`${key}:probe`);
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

  const clean = (entry) =>
    entry && typeof entry.lows === "number"
      ? { lows: entry.lows, met: entry.met === true, advanced: entry.advanced === true }
      : emptyEntry();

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
