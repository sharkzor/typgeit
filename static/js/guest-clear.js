import { createGuestStore } from "./guidance.js";

// Zonder account staat er alleen tijdelijke tabstatus. Dit wist die in twee bevestigde stappen,
// volledig in de browser: er gaat niets naar de server.
const root = document.getElementById("guest-clear");
if (root) {
  const store = createGuestStore(() => window.sessionStorage);
  const start = document.getElementById("guest-clear-start");
  const confirm = document.getElementById("guest-clear-confirm");
  const question = document.getElementById("guest-clear-question");
  const status = document.getElementById("guest-clear-status");
  const say = (text) => {
    status.textContent = text;
  };

  root.hidden = false;

  start.addEventListener("click", () => {
    say("");
    if (!store.available) {
      say("Dit tabblad kan niets onthouden (de browseropslag is niet beschikbaar), dus er is niets te wissen.");
      return;
    }
    if (Object.keys(store.entries()).length === 0) {
      say("Dit tabblad onthoudt nu niets. Er is niets te wissen.");
      return;
    }
    start.hidden = true;
    confirm.hidden = false;
    question.focus();
  });

  document.getElementById("guest-clear-no").addEventListener("click", () => {
    confirm.hidden = true;
    start.hidden = false;
    say("Je tabblad is niet gewist.");
    start.focus();
  });

  document.getElementById("guest-clear-yes").addEventListener("click", () => {
    const cleared = store.clear();
    confirm.hidden = true;
    start.hidden = false;
    say(
      cleared
        ? "Gewist. Dit tabblad onthoudt niets meer: geen beste sterren en geen open herkansingen."
        : "Wissen lukte niet: de browseropslag van dit tabblad is niet bereikbaar. Sluit het tabblad om alles kwijt te raken.",
    );
    start.focus();
  });
}
