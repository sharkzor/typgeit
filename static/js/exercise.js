import { createEngine, encouragement, formatSeconds, ratingForAccuracy } from "./typing-engine.js";
import {
  createGuestStore,
  entryAfterAttempt,
  goalMet,
  isForward,
  newAttemptId,
  stateOfEntry,
  tempoOutcome,
} from "./guidance.js";

const root = document.getElementById("exercise");
if (root) {
  const text = root.dataset.text;
  const saveUrl = root.dataset.saveUrl;
  const canSave = root.dataset.canSave === "true";
  const csrf = root.dataset.csrf;
  const slug = root.dataset.slug;
  const starThresholds = JSON.parse(document.getElementById("star-thresholds").textContent);
  const config = JSON.parse(document.getElementById("guided-config").textContent);
  const guided = config.guided;
  const store = guided && !canSave ? createGuestStore(() => window.sessionStorage) : null;

  const $ = (id) => document.getElementById(id);
  const intro = $("intro");
  const stage = $("stage");
  const result = $("result");
  const line = $("line");
  const message = $("message");
  const announcer = $("announcer");
  const progress = $("progress");
  const pauseButton = $("pause");
  const pausedPanel = $("paused-panel");

  const fingerMapElement = document.getElementById("finger-map");
  const fingerMap = fingerMapElement ? JSON.parse(fingerMapElement.textContent) : {};
  const fingerToggle = $("finger-toggle");
  const fingerPanel = $("finger-help");
  const fingerNow = $("finger-now");
  const kbLive = $("kb-live");
  const kbMapElement = document.getElementById("kb-map");
  const kbMap = kbMapElement ? JSON.parse(kbMapElement.textContent) : {};

  let engine;
  let chars = [];
  let lastResult = null;
  let backgroundAttempt = null;
  let guidance = null;

  function localGuidance() {
    const entry = store.read(slug);
    const state = stateOfEntry(entry);
    return { state, lows: entry.lows, seq: 0, forward: isForward(state) };
  }

  // Een laat antwoord kan nieuwer zijn dan wat het scherm toont (pogingen worden in willekeurige
  // volgorde verwerkt); toon dan alleen de begeleiding opnieuw, niet de poging zelf.
  function applyGuidance(next) {
    if (!next || (guidance && next.seq < guidance.seq)) return;
    const changed = !guidance || next.seq > guidance.seq;
    guidance = next;
    if (changed && guided) {
      renderIntro();
      if (lastResult) renderGuidance(lastResult);
    }
  }

  let tempoRef = config.tempoReference;
  let attemptRef = tempoRef;

  function applyTempoReference(next) {
    if (!next || (tempoRef && next.id <= tempoRef.id)) return;
    tempoRef = next;
    const intro = document.getElementById("tempo-intro-text");
    if (intro) {
      intro.textContent = `Je vorige tempo op deze tekst: ${next.wpm} woorden per minuut. Een uitnodiging voor nu: probeer ${next.wpm + 1}, zonder dat je nauwkeurigheid daaronder lijdt.`;
    }
  }

  function storageNotice() {
    return store && !store.available
      ? " Je browser kan geen tijdelijke opslag gebruiken: onthouden werkt alleen zolang je op deze pagina blijft."
      : "";
  }

  if (guided) guidance = canSave ? config.initial : localGuidance();

  function announce(textContent) {
    announcer.textContent = textContent;
  }

  function navigateOn() {
    window.location.assign(config.continueUrl);
  }

  function setFingerHelp(show) {
    if (!fingerToggle) return;
    fingerPanel.hidden = !show;
    if (kbLive) kbLive.hidden = !show;
    fingerToggle.setAttribute("aria-pressed", String(show));
    fingerToggle.textContent = show ? "Vingerhulp verbergen" : "Vingerhulp";
  }

  const goal = config.goalPercent;
  const INTRO_STATE = {
    none: "",
    retry: `Je vorige poging bleef onder ${goal}%. Probeer deze opdracht nu nog één keer helemaal opnieuw, rustig en met vingerhulp.`,
    choice: `Je hebt twee keer geoefend en bleef onder ${goal}%. Je mag nog een keer oefenen, of toch verder gaan en later terugkomen.`,
    met: "Doel gehaald! Je mag verder. Herhalen mag altijd.",
    advanced: "Je koos om verder te gaan. Deze opdracht staat bij ‘nog oefenen’; een nauwkeurige poging maakt er ‘doel gehaald’ van.",
    legacy: "Je hebt deze opdracht al eerder geoefend. Je mag gewoon verder.",
  };

  function renderIntro() {
    if (!guided) return;
    const state = guidance.state;
    const stateText = $("guided-state");
    stateText.textContent = INTRO_STATE[state] || "";
    stateText.dataset.state = state;
    $("guided-intro-actions").hidden = state !== "choice";
    const storage = $("guided-storage");
    if (store) {
      storage.hidden = false;
      storage.textContent = store.available
        ? "Zonder account onthoudt de typgeit alleen in dit tabblad hoeveel pogingen onder het doel bleven (geen tekst). Sluit je het tabblad, dan is dat weg."
        : "Je browser laat geen tijdelijke opslag toe. De herkansing werkt alleen zolang je op deze pagina blijft; herlaad je, dan begint de opdracht opnieuw.";
    }
    renderEarlier();
  }

  // Gasten hebben geen serverpoort: een eerdere open herkansing in dit tabblad wordt alleen aangeraden.
  function renderEarlier() {
    const box = $("guided-earlier");
    if (!box || !store) return;
    const pending = (config.earlierSteps || []).find((step) => {
      const state = stateOfEntry(store.read(step.slug));
      return state === "retry" || state === "choice";
    });
    box.hidden = !pending;
    if (!pending) return;
    const link = document.createElement("a");
    link.href = pending.url;
    link.textContent = pending.title;
    box.replaceChildren(
      "Eerst nog even opnieuw proberen: ",
      link,
      ". Je mag hier ook beginnen; dit is een tip van de typgeit, geen slot.",
    );
  }

  function guidanceMessage(attempt, info) {
    const near = !attempt.met && attempt.accuracy !== null && attempt.accuracy >= goal;
    const nearText = near ? " Je zat er net onder; de procenten op het scherm zijn afgerond." : "";
    if (attempt.met) {
      return { title: "Doel gehaald!", text: `Minstens ${goal}% goede toetsen. Je mag verder.` };
    }
    const low = `Dit keer bleef je onder ${goal}%.${nearText}`;
    switch (info.state) {
      case "retry":
        return {
          title: "Nog niet op het doel",
          text: `${low} Probeer deze opdracht nog één keer helemaal opnieuw. Zoek eerst de juiste toets en tik dan; de vingerhulp staat voor je klaar. Stoppen mag ook.`,
        };
      case "choice":
        return {
          title: "Weer net niet",
          text: `${low} Je mag nog een keer oefenen, of toch verder gaan. Dan blijft deze opdracht bij ‘nog oefenen’ staan.`,
        };
      case "advanced":
        return { title: "Onder het doel", text: `${low} Je koos eerder om verder te gaan; de opdracht blijft bij ‘nog oefenen’ tot een nauwkeurige poging.` };
      default:
        return { title: "Onder het doel", text: `${low} Je had deze opdracht al gehaald of geoefend, dus je mag verder.` };
    }
  }

  function outcomeMode(attempt) {
    if (!canSave) return "local";
    if (attempt.saved) return "saved";
    return attempt.failed ? "failed" : "pending";
  }

  function renderGuidance(attempt) {
    if (!guided) return;
    const mode = outcomeMode(attempt);
    const panel = $("res-guidance");
    const again = $("again");
    let info = null;
    let message;
    if (mode === "saved") info = guidance;
    else if (mode === "local") info = guidance;
    if (info) {
      message = guidanceMessage(attempt, info);
    } else if (mode === "failed") {
      message = {
        title: "Opslaan nodig",
        text: "Je kunt verder zodra het opslaan gelukt is. Probeer opnieuw op te slaan, of stop nu en kom later terug.",
      };
    } else {
      message = { title: "Resultaat opslaan…", text: "We kijken eerst of het opslaan lukt." };
    }
    panel.hidden = false;
    $("res-guidance-title").textContent = message.title;
    $("res-guidance-text").textContent = message.text + (mode === "local" ? storageNotice() : "");
    $("res-guidance-text").dataset.state = "";
    $("res-guidance-actions").hidden = !(info && info.state === "choice");
    const pendingRetry = info && (info.state === "retry" || info.state === "choice");
    again.textContent = info && info.state === "retry" ? "Opnieuw proberen" : "Nog een keer";
    again.classList.toggle("btn-quiet", !pendingRetry);
    const open = Boolean(info && info.forward);
    root.querySelectorAll("[data-forward]").forEach((element) => {
      element.hidden = !open;
    });
  }

  function tempoText(outcome, mode) {
    if (!outcome.qualifies) {
      const reasons = {
        accuracy: "Rustig opnieuw oefenen gaat voor sneller typen. Deze poging telt niet als tempometing.",
        short: `Deze tekst is te kort voor een tempometing (minstens ${config.tempoMinChars} tekens).`,
        time: `Deze poging was te kort voor een tempometing (minstens ${config.tempoMinMs / 1000} seconden typtijd).`,
      };
      const keep =
        mode === "saved" && outcome.previous_wpm !== null
          ? ` Je vorige tempo van ${outcome.previous_wpm} woorden per minuut blijft je referentie.`
          : "";
      return reasons[outcome.reason] + keep;
    }
    const wpm = outcome.wpm;
    if (mode === "local") {
      return `Je tempo: ${wpm} woorden per minuut. Zonder account onthoudt de typgeit geen eerdere tempo’s om mee te vergelijken.`;
    }
    if (mode !== "saved") {
      return `Je tempo: ${wpm} woorden per minuut. De vergelijking met je vorige keer verschijnt zodra het opslaan gelukt is.`;
    }
    if (outcome.previous_wpm === null) {
      return `Je startpunt: ${wpm} woorden per minuut. Een uitnodiging voor de volgende keer: probeer ${wpm + 1}, met behoud van nauwkeurigheid.`;
    }
    if (outcome.met) {
      return `${wpm} woorden per minuut. Vorige keer ${outcome.previous_wpm}: een stapje vlotter, mooi! Een uitnodiging voor de volgende keer: probeer ${wpm + 1}.`;
    }
    return `${wpm} woorden per minuut; vorige keer ${outcome.previous_wpm}. Geen probleem, nauwkeurig typen gaat voor. Een uitnodiging voor de volgende keer: probeer ${wpm + 1}.`;
  }

  function renderTempo(attempt) {
    if (!config.tempo) return;
    const mode = outcomeMode(attempt);
    const panel = $("res-tempo");
    if (mode === "pending") {
      panel.hidden = true;
      return;
    }
    const outcome =
      mode === "saved" ? attempt.server.tempo : tempoOutcome(attempt.measure, null, config);
    panel.hidden = false;
    $("res-tempo-text").textContent = tempoText(outcome, mode);
  }

  function renderOutcome(attempt) {
    renderGuidance(attempt);
    renderTempo(attempt);
  }

  function buildLine() {
    line.replaceChildren();
    chars = [...text].map((char) => {
      const span = document.createElement("span");
      span.className = "ch";
      span.textContent = char === " " ? "\u00a0" : char;
      span.setAttribute("aria-hidden", "true");
      line.append(span);
      return span;
    });
  }

  function paintFinger(index) {
    if (!fingerNow) return;
    fingerNow.textContent = fingerMap[text[index]] || "Klaar!";
    if (kbLive) {
      const wanted = new Set(kbMap[text[index]] || []);
      kbLive.querySelectorAll("[data-key]").forEach((key) => {
        key.classList.toggle("is-target", wanted.has(key.dataset.key));
      });
    }
  }

  function paintCurrent(previousIndex) {
    const s = engine.state();
    paintFinger(s.index);
    if (previousIndex !== null && chars[previousIndex]) {
      chars[previousIndex].classList.remove("ch-current", "ch-error");
      if (previousIndex < s.index) chars[previousIndex].classList.add("ch-done");
    }
    const current = chars[s.index];
    if (current) {
      current.classList.add("ch-current");
      current.classList.toggle("ch-error", s.errorAtIndex);
    }
    progress.value = s.index;
    progress.textContent = `${s.index} van ${s.length}`;
    if (s.errorAtIndex && current) {
      const expected = text[s.index] === " " ? "de spatiebalk" : `‘${text[s.index]}’`;
      message.textContent = `Oeps! Zoek ${expected}. Geen stress, probeer het opnieuw.`;
      message.dataset.state = "error";
    } else {
      message.textContent = "Typ de gemarkeerde letter.";
      message.dataset.state = "";
    }
  }

  function showBackgroundFailure(attempt) {
    backgroundAttempt = attempt;
    $("background-save-text").textContent =
      `Een eerdere poging is niet opgeslagen: ${attempt.failed}. Die telt nog niet in je voortgang.`;
    $("background-save").hidden = false;
  }

  function begin() {
    if (lastResult && lastResult.failed && !lastResult.saved) showBackgroundFailure(lastResult);
    // Een nieuw begin maakt eerdere (nog lopende) opslagantwoorden verouderd voor het scherm.
    lastResult = null;
    attemptRef = tempoRef;
    engine = createEngine(text);
    buildLine();
    progress.max = text.length;
    result.hidden = true;
    intro.hidden = true;
    stage.hidden = false;
    pausedPanel.hidden = true;
    pauseButton.disabled = false;
    pauseButton.textContent = "Pauze";
    line.removeAttribute("aria-disabled");
    result.querySelector("details").open = false;
    if (guided) {
      $("res-guidance").hidden = true;
      if (guidance.state === "retry" || guidance.state === "choice") setFingerHelp(true);
    }
    if (config.tempo) $("res-tempo").hidden = true;
    paintCurrent(null);
    line.focus();
    announce("Oefening gestart. Typ de gemarkeerde letter.");
  }

  function pause(reason) {
    if (!engine || !engine.pause()) return;
    pausedPanel.hidden = false;
    line.setAttribute("aria-disabled", "true");
    pauseButton.textContent = "Verder";
    announce(reason || "Gepauzeerd. De tijd loopt niet door.");
  }

  function resume() {
    if (!engine || !engine.resume()) return;
    pausedPanel.hidden = true;
    line.removeAttribute("aria-disabled");
    pauseButton.textContent = "Pauze";
    line.focus();
    announce("Verder gaan.");
  }

  async function save(attempt) {
    if (!canSave || attempt.saving || attempt.saved) return;
    const status = $("save-status");
    const retry = $("save-retry");
    const isCurrent = () => attempt === lastResult;
    attempt.saving = true;
    attempt.failed = null;
    if (isCurrent()) {
      retry.hidden = true;
      status.dataset.state = "";
      status.textContent = "Resultaat opslaan…";
      renderOutcome(attempt);
    }
    try {
      const response = await fetch(saveUrl, {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
        body: JSON.stringify(attempt.payload),
      });
      const payload = await response.json().catch(() => ({}));
      if (response.ok && payload.saved) {
        attempt.saved = true;
        attempt.server = payload;
        applyTempoReference(payload.tempo_reference);
        applyGuidance(payload.guidance);
        if (backgroundAttempt === attempt) $("background-save").hidden = true;
        if (isCurrent()) {
          status.textContent = "Opgeslagen in je voortgang.";
          status.dataset.state = "ok";
          renderOutcome(attempt);
        }
      } else if (response.status === 403 && !payload.error) {
        throw new Error("je sessie is niet meer geldig; open de pagina opnieuw en meld je aan");
      } else {
        throw new Error(payload.error || `Serverfout (${response.status})`);
      }
    } catch (error) {
      attempt.failed = error.message;
      if (isCurrent()) {
        status.dataset.state = "error";
        status.textContent = `Niet opgeslagen: ${error.message}. Je resultaat staat hier nog; probeer opnieuw.`;
        retry.hidden = false;
        renderOutcome(attempt);
      } else {
        showBackgroundFailure(attempt);
      }
    } finally {
      attempt.saving = false;
    }
  }

  async function continueAnyway(button, messageElement) {
    if (store) {
      store.write(slug, { ...store.read(slug), advanced: true });
      navigateOn();
      return;
    }
    button.disabled = true;
    try {
      const response = await fetch(config.advanceUrl, {
        method: "POST",
        credentials: "same-origin",
        headers: { "X-CSRFToken": csrf },
      });
      const payload = await response.json().catch(() => ({}));
      if (!response.ok || !payload.saved) {
        throw new Error(payload.error || `Serverfout (${response.status})`);
      }
      applyGuidance(payload.guidance);
      navigateOn();
    } catch (error) {
      messageElement.dataset.state = "error";
      messageElement.textContent = `Je keuze is niet opgeslagen: ${error.message}. Probeer het opnieuw.`;
      button.disabled = false;
    }
  }

  function finish() {
    const s = engine.state();
    stage.hidden = true;
    result.hidden = false;
    $("res-accuracy").textContent = s.accuracy === null ? "–" : `${s.accuracy}%`;
    $("res-time").textContent = formatSeconds(s.activeMs);
    $("res-errors").textContent = String(s.errors);
    $("res-message").textContent = encouragement(s.accuracy);
    const stars = ratingForAccuracy(s.accuracy, starThresholds);
    const ratingLabel = `${stars} van 5 sterren`;
    $("res-stars").querySelector(".stars").setAttribute("aria-label", ratingLabel);
    $("res-stars").querySelectorAll("[data-star]").forEach((star, index) => {
      star.classList.toggle("is-earned", index < stars);
    });
    $("res-rating").textContent = ratingLabel;
    $("res-trophy").hidden = stars !== 5;
    $("res-trophy-message").hidden = stars !== 5;
    const heading = $("res-heading");
    heading.focus();
    announce(`Oefening klaar. ${ratingLabel}.${stars === 5 ? " Je hebt een beker verdiend!" : ""}`);
    const measure = {
      correct: s.correct,
      errors: s.errors,
      length: s.length,
      activeMs: Math.max(1, s.activeMs),
    };
    const attempt = {
      payload: {
        active_ms: measure.activeMs,
        correct: s.correct,
        errors: s.errors,
        attempt_id: newAttemptId(),
        ...(config.tempo ? { reference_id: attemptRef ? attemptRef.id : null } : {}),
      },
      measure,
      accuracy: s.accuracy,
      met: guided || config.tempo ? goalMet(s.correct, s.errors, config) : false,
      saving: false,
      saved: false,
      failed: null,
      server: null,
    };
    lastResult = attempt;
    if (store) {
      store.write(slug, entryAfterAttempt(store.read(slug), attempt.met));
      guidance = localGuidance();
    }
    $("save-status").dataset.state = "";
    $("save-status").textContent = canSave
      ? ""
      : "Je oefent zonder account: dit resultaat wordt niet bewaard.";
    renderIntro();
    renderOutcome(attempt);
    save(attempt);
  }

  line.addEventListener("keydown", (event) => {
    if (!engine || event.ctrlKey || event.metaKey || event.altKey) return;
    const s = engine.state();
    if (event.key === "Escape") {
      pause();
      return;
    }
    if (event.key === "Tab") return;
    if (s.paused) {
      if (event.key === "Enter") resume();
      return;
    }
    if (event.key === "Backspace") {
      event.preventDefault();
      engine.clearError();
      paintCurrent(null);
      return;
    }
    if (event.key.length !== 1) return;
    event.preventDefault();
    const before = s.index;
    const outcome = engine.press(event.key);
    if (outcome === "ignored") return;
    paintCurrent(outcome === "error" ? null : before);
    if (outcome === "done") {
      chars[before].classList.add("ch-done");
      finish();
    }
  });

  line.addEventListener("blur", () => {
    if (engine && !engine.state().done && engine.state().started) {
      pause("Gepauzeerd omdat je ergens anders klikte. De tijd loopt niet door.");
    }
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && engine) pause("Gepauzeerd. Welkom terug wanneer je er klaar voor bent.");
  });

  // Voorkom dat een muisklik op Pauze eerst de automatische blur-pauze activeert.
  pauseButton.addEventListener("pointerdown", (event) => event.preventDefault());
  pauseButton.addEventListener("click", () => {
    const s = engine.state();
    if (s.paused) resume();
    else if (s.started) pause();
    else line.focus();
  });
  if (fingerToggle) {
    // Een muisklik mag de oefening niet pauzeren door de focus van de typregel te halen.
    fingerToggle.addEventListener("pointerdown", (event) => event.preventDefault());
    fingerToggle.addEventListener("click", () => setFingerHelp(fingerPanel.hidden));
  }
  $("resume").addEventListener("click", resume);
  $("start").addEventListener("click", begin);
  $("again").addEventListener("click", begin);
  $("restart").addEventListener("click", begin);
  $("save-retry").addEventListener("click", () => lastResult && save(lastResult));
  $("background-retry").addEventListener("click", () => backgroundAttempt && save(backgroundAttempt));
  if (guided) {
    $("guided-continue").addEventListener("click", (event) =>
      continueAnyway(event.currentTarget, $("res-guidance-text")),
    );
    $("guided-continue-intro").addEventListener("click", (event) =>
      continueAnyway(event.currentTarget, $("guided-state")),
    );
    renderIntro();
  }

  root.dataset.ready = "true";
}
