import { createGuestStore, stateOfEntry } from "./guidance.js";

// Zonder account staat de begeleiding en de beste sterren alleen in dit tabblad; toon die ook op
// de overzichtspagina's (route, losse proefoefeningen en Herhaalplek).
const store = createGuestStore(() => window.sessionStorage);
// Een pagina uit de terugknop-cache kan sterren tonen die intussen gewist zijn: herlaad dan.
window.addEventListener("pageshow", (event) => {
  if (event.persisted) window.location.reload();
});
const labels = { met: ["goal", "doel gehaald"], advanced: ["needs", "nog oefenen"], legacy: ["practiced", "geoefend"] };
const template = document.getElementById("best-template");
let firstPending = null;

function showBest(slug, stars) {
  const slot = document.querySelector(`[data-best-slot="${slug}"]`);
  if (!slot || !template) return;
  if (!stars) {
    // Een oude gaststaat zonder sterrenscore verzint geen sterren en toont ook geen "nog niet geoefend".
    slot.replaceChildren();
    return;
  }
  const fragment = template.content.cloneNode(true);
  fragment.querySelectorAll("[data-star]").forEach((star, index) => {
    star.classList.toggle("is-earned", index < stars);
  });
  if (stars !== 5) fragment.querySelector(".trophy")?.remove();
  const text = document.createElement("span");
  text.className = "best-text";
  text.textContent = `Beste: ${stars} van 5 sterren${stars === 5 ? ", beker" : ""}`;
  slot.classList.toggle("has-trophy", stars === 5);
  slot.replaceChildren(fragment, text);
}

for (const [slug, entry] of Object.entries(store.entries())) {
  showBest(slug, entry.stars);
  const link = document.querySelector(`.step-list a[href$="/oefening/${slug}/"][data-step]`);
  if (!link) continue;
  const strict = link.dataset.strict === "true";
  const state = stateOfEntry(entry, strict);
  const pending = state === "retry" || state === "choice";
  const label = labels[state] || (pending ? ["needs", "nog oefenen"] : null);
  if (label) {
    const badge = document.createElement("span");
    badge.className = `step-state ${label[0]}`;
    badge.textContent = label[1];
    (link.querySelector(".step-states") || link).append(badge);
  }
  if (pending && !firstPending) firstPending = link;
}

const notice = document.getElementById("guest-guidance");
if (notice && firstPending) {
  const link = document.createElement("a");
  link.href = firstPending.getAttribute("href");
  link.textContent = firstPending.querySelector(".step-title")?.textContent || "deze opdracht";
  const strict = firstPending.dataset.strict === "true";
  notice.replaceChildren(
    strict ? "In dit tabblad staat nog een doel open: " : "In dit tabblad staat nog een herkansing open: ",
    link,
    strict
      ? ". Dit doel is nauwkeurigheid én tempo in dezelfde poging; latere opdrachten wachten daar in dit tabblad op. Zonder account geldt dat alleen in dit tabblad, geen echt slot."
      : ". Zonder account onthoudt alleen dit tabblad dat; het is een tip, geen slot.",
  );
  notice.hidden = false;
}
