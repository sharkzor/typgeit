// De naam voor het diploma blijft in dit scherm: niet naar de server, niet in browseropslag.

export const MAX_NAME_LENGTH = 60;

// Witruimte samenvouwen en inkorten; het resultaat gaat alleen via textContent het scherm op.
export function diplomaName(raw) {
  const text = typeof raw === "string" ? raw : "";
  return [...text.replace(/\s+/g, " ").trim()].slice(0, MAX_NAME_LENGTH).join("").trim();
}

if (typeof document !== "undefined") {
  const input = document.getElementById("diploma-name");
  const output = document.getElementById("diploma-name-out");
  const line = document.getElementById("diploma-line");
  const print = document.getElementById("diploma-print");
  if (input && output && line) {
    const render = () => {
      const name = diplomaName(input.value);
      output.textContent = name;
      line.dataset.empty = String(name === "");
    };
    input.addEventListener("input", render);
    render();
  }
  if (print) print.addEventListener("click", () => window.print());
}
