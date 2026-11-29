// Pure typlogica zonder DOM. Wordt zowel in de browser als in node:test gebruikt.

export function createEngine(target, now = () => performance.now()) {
  let index = 0;
  let correct = 0;
  let errors = 0;
  let started = false;
  let paused = false;
  let activeMs = 0;
  let lastTick = null;
  let errorAtIndex = false;

  function settle() {
    if (lastTick !== null) {
      activeMs += now() - lastTick;
      lastTick = null;
    }
  }

  function snapshot() {
    if (lastTick !== null) {
      // Lopende tijd meetellen zonder de toestand te wijzigen.
      return Math.round(activeMs + (now() - lastTick));
    }
    return Math.round(activeMs);
  }

  return {
    // Elke toets: geeft 'correct' | 'error' | 'ignored' | 'done' terug.
    press(key) {
      if (index >= target.length || paused || typeof key !== "string" || key.length !== 1) {
        return "ignored";
      }
      if (!started) {
        started = true;
      }
      if (lastTick === null) {
        lastTick = now();
      }
      if (key === target[index]) {
        index += 1;
        correct += 1;
        errorAtIndex = false;
        if (index >= target.length) {
          settle();
          return "done";
        }
        return "correct";
      }
      errors += 1;
      errorAtIndex = true;
      return "error";
    },
    // Backspace wist alleen de foutmarkering; er is niets verkeerds getypt dat verwijderd moet worden.
    clearError() {
      errorAtIndex = false;
    },
    pause() {
      if (!started || paused || index >= target.length) return false;
      settle();
      paused = true;
      return true;
    },
    resume() {
      if (!paused) return false;
      paused = false;
      lastTick = now();
      return true;
    },
    state() {
      const total = correct + errors;
      return {
        index,
        length: target.length,
        correct,
        errors,
        started,
        paused,
        done: index >= target.length,
        errorAtIndex,
        activeMs: snapshot(),
        accuracy: total ? Math.round((100 * correct) / total) : null,
      };
    },
  };
}

export function formatSeconds(ms) {
  const seconds = Math.max(0, ms) / 1000;
  return seconds < 60
    ? `${seconds.toFixed(1).replace(".", ",")} seconden`
    : `${Math.floor(seconds / 60)} min ${Math.round(seconds % 60)} s`;
}

export function encouragement(accuracy) {
  if (accuracy === null) return "Meh! Klaar.";
  if (accuracy >= 95) return "Geit gedaan! Wat een rustige, nette oefening.";
  if (accuracy >= 80) return "Mooi gedaan! Nog een keer, dan gaat het weer een stukje soepeler.";
  return "Goed dat je doorging! Oefening baart geit. Probeer het gerust nog eens.";
}

export function ratingForAccuracy(accuracy, thresholds) {
  if (accuracy === null) return 0;
  return 1 + thresholds.filter((threshold) => accuracy >= threshold).length;
}
