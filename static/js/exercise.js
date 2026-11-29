import { createEngine, encouragement, formatSeconds, ratingForAccuracy } from "./typing-engine.js";

const root = document.getElementById("exercise");
if (root) {
  const text = root.dataset.text;
  const saveUrl = root.dataset.saveUrl;
  const canSave = root.dataset.canSave === "true";
  const csrf = root.dataset.csrf;
  const starThresholds = JSON.parse(document.getElementById("star-thresholds").textContent);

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

  function announce(textContent) {
    announcer.textContent = textContent;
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

  function begin() {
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

  async function save(data) {
    const status = $("save-status");
    const retry = $("save-retry");
    retry.hidden = true;
    if (!canSave) return;
    status.textContent = "Resultaat opslaan…";
    try {
      const response = await fetch(saveUrl, {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
        body: JSON.stringify(data),
      });
      const payload = await response.json().catch(() => ({}));
      if (response.ok && payload.saved) {
        status.textContent = "Opgeslagen in je voortgang.";
        status.dataset.state = "ok";
      } else {
        throw new Error(payload.error || `Serverfout (${response.status})`);
      }
    } catch (error) {
      status.dataset.state = "error";
      status.textContent = `Niet opgeslagen: ${error.message}. Je resultaat staat hier nog; probeer opnieuw.`;
      retry.hidden = false;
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
    lastResult = { active_ms: Math.max(1, s.activeMs), correct: s.correct, errors: s.errors };
    $("save-status").dataset.state = "";
    $("save-status").textContent = canSave
      ? ""
      : "Je oefent zonder account: dit resultaat wordt niet bewaard.";
    save(lastResult);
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
    fingerToggle.addEventListener("click", () => {
      const show = fingerPanel.hidden;
      fingerPanel.hidden = !show;
      if (kbLive) kbLive.hidden = !show;
      fingerToggle.setAttribute("aria-pressed", String(show));
      fingerToggle.textContent = show ? "Vingerhulp verbergen" : "Vingerhulp";
    });
  }
  $("resume").addEventListener("click", resume);
  $("start").addEventListener("click", begin);
  $("again").addEventListener("click", begin);
  $("restart").addEventListener("click", begin);
  $("save-retry").addEventListener("click", () => lastResult && save(lastResult));

  root.dataset.ready = "true";
}
