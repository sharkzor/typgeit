import { createEngine, encouragement, formatSeconds, ratingForAccuracy } from "./typing-engine.js";
import {
  attemptGoal,
  blockingEarlier,
  createGuestStore,
  entryAfterAttempt,
  formatTenths,
  goalMet,
  isForward,
  newAttemptId,
  stateOfEntry,
  tempoOutcome,
  tempoTenths,
  upgradeEntry,
  withBestStars,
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
  const tempoGoal = guided && typeof config.tempoGoal === "number" ? config.tempoGoal : null;
  const strict = tempoGoal !== null;
  const isExam = config.exam === true;
  // Elke pauze (knop, Esc, blur, tabwissel) in deze poging; alleen de eindopdracht stuurt dit mee.
  let pausedInAttempt = false;
  // Gasten onthouden in dit tabblad ook hun beste sterren van losse en vrije oefeningen.
  const store = !canSave ? createGuestStore(() => window.sessionStorage) : null;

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
    const state = stateOfEntry(entry, strict);
    return { state, lows: entry.lows, seq: 0, forward: isForward(state), tempo_goal: tempoGoal };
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
    retry: strict
      ? `Je vorige poging haalde nog niet allebei de doelen. Probeer deze opdracht opnieuw, rustig en nauwkeurig, met vingerhulp. Je kunt het zo vaak proberen als je wilt.`
      : `Je vorige poging bleef onder ${goal}%. Probeer deze opdracht nu nog één keer helemaal opnieuw, rustig en met vingerhulp.`,
    choice: `Je hebt twee keer geoefend en bleef onder ${goal}%. Je mag nog een keer oefenen, of toch verder gaan en later terugkomen.`,
    met: strict
      ? "Beide doelen gehaald! Je mag verder. Herhalen mag altijd."
      : "Doel gehaald! Je mag verder. Herhalen mag altijd.",
    advanced: strict
      ? "Je koos eerder om verder te gaan. Deze opdracht staat bij ‘nog oefenen’; ‘doel gehaald’ wordt het pas als je nauwkeurigheid én tempo in één poging haalt."
      : "Je koos om verder te gaan. Deze opdracht staat bij ‘nog oefenen’; een nauwkeurige poging maakt er ‘doel gehaald’ van.",
    legacy: strict
      ? "Je hebt deze opdracht al eerder geoefend en mag gewoon verder. De twee doelen heb je nog niet samen in één poging gehaald; je mag dat gerust proberen."
      : "Je hebt deze opdracht al eerder geoefend. Je mag gewoon verder.",
  };

  // Gasten hebben geen serverpoort. Een open tempodoel van een eerdere opdracht houdt deze opdracht
  // wel dicht binnen dit tabblad; een nieuw tabblad is geen beveiligingsgrens.
  function guestBlock() {
    if (!store) return null;
    return blockingEarlier((earlier) => store.read(earlier), config.earlierSteps || []);
  }

  function renderIntro() {
    if (!guided) return;
    const state = guidance.state;
    const stateText = $("guided-state");
    stateText.textContent = INTRO_STATE[state] || "";
    stateText.dataset.state = state;
    $("guided-intro-actions").hidden = state !== "choice";
    const pendingRetry = state === "retry" || state === "choice";
    const block = guestBlock();
    $("start").hidden = Boolean(block);
    $("start").firstChild.textContent = pendingRetry ? "Opnieuw proberen " : "Start de oefening ";
    const storage = $("guided-storage");
    if (store) {
      storage.hidden = false;
      storage.textContent = store.available
        ? "Zonder account onthoudt de typgeit alleen in dit tabblad hoeveel pogingen onder het doel bleven en je beste sterren (geen tekst). Sluit je het tabblad, dan is dat weg."
        : "Je browser laat geen tijdelijke opslag toe. De herkansing werkt alleen zolang je op deze pagina blijft; herlaad je, dan begint de opdracht opnieuw.";
    }
    renderEarlier(block);
  }

  function renderEarlier(block) {
    const box = $("guided-earlier");
    if (!box || !store) return;
    const pending =
      block ||
      (config.earlierSteps || []).find((step) => {
        const state = stateOfEntry(store.read(step.slug), step.strict);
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
      block
        ? ". In dit tabblad wacht deze opdracht daarop. Stoppen of vrij oefenen mag altijd; een nieuw tabblad is geen echt slot."
        : ". Je mag hier ook beginnen; dit is een tip van de typgeit, geen slot.",
    );
  }

  // Doelen van één poging: bij een opgeslagen poging komt dit van de server, anders is het lokaal berekend.
  function goalInfo(attempt) {
    const server = attempt.server && attempt.server.goal;
    if (server) return { accuracyMet: server.accuracy_met, speedMet: server.speed_met, met: server.met };
    return attemptGoal(attempt.measure, tempoGoal, config);
  }

  function percentTenths(measure) {
    const total = measure.correct + measure.errors;
    const numerator = measure.correct * 1000;
    return total ? (numerator - (numerator % total)) / total : 0;
  }

  function renderGoals(attempt, info) {
    const list = $("res-goals");
    if (!strict || !info) {
      list.hidden = true;
      return;
    }
    const result = goalInfo(attempt);
    const tenths = percentTenths(attempt.measure);
    const wpm = formatTenths(tempoTenths(attempt.measure.correct, attempt.measure.activeMs));
    const items = [
      [`Nauwkeurigheid: ${formatTenths(tenths)}% goede toetsen (doel ${goal}%)`, result.accuracyMet],
      [`Tempo: ${wpm} woorden per minuut (doel ${tempoGoal})`, result.speedMet],
    ];
    list.replaceChildren(
      ...items.map(([text, ok]) => {
        const item = document.createElement("li");
        item.dataset.ok = String(ok);
        item.textContent = `${text}: ${ok ? "gehaald ✓" : "nog niet gehaald"}`;
        return item;
      }),
    );
    list.hidden = false;
  }

  function strictMessage(attempt, info) {
    const result = goalInfo(attempt);
    if (result.met) {
      return {
        title: "Beide doelen gehaald!",
        text: `Minstens ${goal}% goede toetsen én minstens ${tempoGoal} woorden per minuut, in dezelfde poging. Je mag verder.`,
      };
    }
    const near = !result.accuracyMet && attempt.accuracy !== null && attempt.accuracy >= goal;
    const nearText = near ? " Je zat er net onder; de procenten in de samenvatting zijn afgerond." : "";
    if (info.state !== "retry") {
      return {
        title: "Doelen nog niet gehaald",
        text: `Niet allebei de doelen in deze poging.${nearText} Je mag verder, want je had deze opdracht al eerder geoefend. Wil je de twee doelen nog samen halen, probeer het dan opnieuw.`,
      };
    }
    if (!result.accuracyMet && result.speedMet === false) {
      return {
        title: "Nog niet op de doelen",
        text: `Eerst nauwkeurigheid: zoek rustig de juiste toets en tik dan; het tempo komt daarna vanzelf. Beide doelen moeten in dezelfde poging lukken.${nearText} Probeer deze opdracht opnieuw; stoppen mag ook.`,
      };
    }
    if (!result.accuracyMet) {
      return {
        title: "Nog niet nauwkeurig genoeg",
        text: `Je tempo was genoeg, maar je bleef onder ${goal}% goede toetsen.${nearText} Nauwkeurigheid gaat voor: typ iets rustiger en zoek eerst de juiste toets. Probeer opnieuw; stoppen mag ook.`,
      };
    }
    return {
      title: "Nauwkeurig, maar nog niet vlot genoeg",
      text: `Mooi nauwkeurig! Het tempodoel is nog niet gehaald. Probeer opnieuw in een rustig, steeds soepeler ritme. Nauwkeurigheid blijft voorop; stoppen mag ook.`,
    };
  }

  function guidanceMessage(attempt, info) {
    if (strict) return strictMessage(attempt, info);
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
    renderGoals(attempt, info);
    const pendingRetry = Boolean(info && (info.state === "retry" || info.state === "choice"));
    $("guided-continue").hidden = !(info && info.state === "choice");
    again.textContent = pendingRetry ? "Opnieuw proberen" : "Nog een keer";
    again.classList.toggle("btn-quiet", !pendingRetry);
    $("done-for-now")?.classList.toggle("btn-quiet", pendingRetry);
    orderActions(pendingRetry);
    const open = Boolean(info && info.forward);
    root.querySelectorAll("[data-forward]").forEach((element) => {
      element.hidden = !open;
    });
  }

  // Bij een open doel staat opnieuw proberen vooraan in de leesvolgorde en op het scherm; de
  // bewuste vervolgkeuze volgt direct daarna. Stoppen blijft bereikbaar maar is nooit de standaard.
  function orderActions(pendingRetry) {
    const group = $("again-group");
    if (pendingRetry) $("result-actions").prepend(group);
    else $("again-home").after(group);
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
    renderExam(attempt);
  }

  function examText(exam) {
    if (exam.passed) {
      return exam.first_pass
        ? "Gehaald! Je haalde de nauwkeurigheid én het tempo in één poging, zonder pauze. Je hebt het typgeit-diploma verdiend."
        : "Gehaald! Je haalde weer allebei de normen, zonder pauze. Je diploma had je al.";
    }
    if (exam.paused) {
      return "Je pauzeerde tijdens deze poging. Dat mag, maar zo’n poging telt niet voor het diploma. Het was dus oefenen. Een nieuwe poging kan altijd, met een andere tekst.";
    }
    if (exam.accuracy_met) {
      return "Mooi nauwkeurig! Het tempo is nog niet genoeg voor het diploma. Probeer het gerust nog eens, met een andere tekst.";
    }
    if (exam.speed_met) {
      return "Lekker vlot! Maar je nauwkeurigheid bleef onder de norm. Zoek rustig de juiste toets; nauwkeurig typen gaat voor.";
    }
    return "Nog niet gehaald, en dat is niet erg. Oefenen helpt. Probeer het later opnieuw, met een andere tekst.";
  }

  function renderExam(attempt) {
    if (!isExam) return;
    const mode = outcomeMode(attempt);
    const panel = $("res-exam");
    const goals = $("res-exam-goals");
    const link = $("res-diploma");
    const again = $("exam-again");
    panel.hidden = false;
    if (mode !== "saved") {
      $("res-exam-title").textContent = mode === "failed" ? "Opslaan nodig" : "Resultaat opslaan…";
      $("res-exam-text").textContent =
        mode === "failed"
          ? "De uitslag verschijnt zodra het opslaan gelukt is. Probeer opnieuw op te slaan."
          : "We kijken eerst of het opslaan lukt. De server bepaalt of de poging telt.";
      goals.hidden = true;
      link.hidden = true;
      again.hidden = true;
      return;
    }
    const exam = attempt.server.exam;
    $("res-exam-title").textContent = exam.passed ? "Diploma-norm gehaald!" : "Nog niet gehaald";
    $("res-exam-text").textContent = examText(exam);
    const items = [
      [`Nauwkeurigheid: ${formatDecimal(exam.accuracy)}% goede toetsen (norm ${goal}%)`, exam.accuracy_met],
      [`Tempo: ${formatDecimal(exam.wpm)} woorden per minuut (norm ${config.examTempo})`, exam.speed_met],
      [exam.paused ? "Pauze: ja, deze poging telt niet voor het diploma" : "Pauze: nee", !exam.paused],
    ];
    goals.replaceChildren(
      ...items.map(([text, ok]) => {
        const item = document.createElement("li");
        item.dataset.ok = String(ok);
        item.textContent = ok ? `${text} ✓` : text;
        return item;
      }),
    );
    goals.hidden = false;
    link.hidden = !exam.diploma_earned;
    again.hidden = false;
  }

  function formatDecimal(value) {
    return value.toFixed(1).replace(".", ",");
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
    if (guestBlock()) return;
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
    if (isExam) {
      pausedInAttempt = false;
      $("res-exam").hidden = true;
    }
    paintCurrent(null);
    line.focus();
    announce("Oefening gestart. Typ de gemarkeerde letter.");
  }

  function pause(reason) {
    if (!engine || !engine.pause()) return;
    pausedInAttempt = true;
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
      store.write(slug, { ...upgradeEntry(store.read(slug), strict), advanced: true });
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
        ...(isExam ? { paused: pausedInAttempt } : {}),
      },
      measure,
      accuracy: s.accuracy,
      met: strict
        ? attemptGoal(measure, tempoGoal, config).met
        : guided || config.tempo
          ? goalMet(s.correct, s.errors, config)
          : false,
      saving: false,
      saved: false,
      failed: null,
      server: null,
    };
    lastResult = attempt;
    if (store) {
      const entry = guided ? entryAfterAttempt(store.read(slug), attempt.met, strict) : upgradeEntry(store.read(slug));
      store.write(slug, withBestStars(entry, stars));
      if (guided) guidance = localGuidance();
    }
    $("save-status").dataset.state = "";
    $("save-status").textContent = canSave
      ? ""
      : `Je oefent zonder account: dit resultaat wordt niet bewaard.${
          store.available
            ? " Alleen dit tabblad onthoudt je beste sterren (geen tekst)."
            : " Je browser laat geen tijdelijke opslag toe, dus ook je beste sterren worden niet onthouden."
        }`;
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
