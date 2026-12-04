import { createGuestStore, stateOfEntry } from "./guidance.js";

// Zonder account staat de begeleiding alleen in dit tabblad; toon die ook op de route-overzichtspagina.
const store = createGuestStore(() => window.sessionStorage);
const labels = { met: ["goal", "doel gehaald"], advanced: ["needs", "nog oefenen"] };
let firstPending = null;

for (const [slug, entry] of Object.entries(store.entries())) {
  const state = stateOfEntry(entry);
  const link = document.querySelector(`.step-list a[href$="/oefening/${slug}/"]`);
  if (!link) continue;
  const label = labels[state] || (state === "retry" || state === "choice" ? ["needs", "nog oefenen"] : null);
  if (label) {
    const badge = document.createElement("span");
    badge.className = `step-state ${label[0]}`;
    badge.textContent = label[1];
    (link.querySelector(".step-states") || link).append(badge);
  }
  if ((state === "retry" || state === "choice") && !firstPending) firstPending = link;
}

const notice = document.getElementById("guest-guidance");
if (notice && firstPending) {
  const link = document.createElement("a");
  link.href = firstPending.getAttribute("href");
  link.textContent = firstPending.querySelector(".step-title")?.textContent || "deze opdracht";
  notice.replaceChildren(
    "In dit tabblad staat nog een herkansing open: ",
    link,
    ". Zonder account onthoudt alleen dit tabblad dat; het is een tip, geen slot.",
  );
  notice.hidden = false;
}
