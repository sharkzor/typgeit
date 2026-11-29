import { expect, test } from "@playwright/test";

const EXERCISE = "/oefening/thuisrij-letters/";
const TEXT = "fff jjj ddd kkk sss lll fj fj dk dk sl sl";

async function startAndFocus(page) {
  await page.goto(EXERCISE);
  await page.locator("#exercise[data-ready='true']").waitFor();
  await page.getByRole("button", { name: "Start de oefening" }).click();
  await expect(page.locator("#line")).toBeFocused();
}

test("anonieme bezoeker voltooit een oefening met fout en correctie", async ({ page }) => {
  await startAndFocus(page);
  await page.keyboard.press("x");
  await expect(page.locator("#message")).toContainText("Oeps");
  await expect(page.locator(".ch-error")).toHaveCount(1);
  await page.keyboard.type(TEXT);
  await expect(page.locator("#result")).toBeVisible();
  await expect(page.locator("#res-heading")).toBeFocused();
  await expect(page.getByRole("img", { name: "5 van 5 sterren" })).toBeVisible();
  await expect(page.locator("#res-stars .is-earned")).toHaveCount(5);
  await expect(page.locator("#res-trophy")).toBeVisible();
  await expect(page.locator("#res-trophy-message")).toBeVisible();
  await expect(page.locator("#res-accuracy")).not.toBeVisible();
  await expect(page.locator("#res-time")).not.toBeVisible();
  await page.screenshot({ path: "test-results/result.png", fullPage: true, animations: "disabled" });
  await page.locator(".result-details summary").click();
  await expect(page.locator("#res-errors")).toHaveText("1");
  await expect(page.locator("#res-accuracy")).toHaveText(/^9\d%$/);
  await expect(page.locator("#save-status")).toContainText("niet bewaard");
  await page.getByRole("button", { name: "Nog een keer" }).click();
  await expect(page.locator("#stage")).toBeVisible();
  await expect(page.locator(".ch-done")).toHaveCount(0);
});

test("pauze telt niet mee in oefentijd en Escape pauzeert", async ({ page }) => {
  await startAndFocus(page);
  await page.keyboard.type(TEXT.slice(0, 5));
  await page.keyboard.press("Escape");
  await expect(page.locator("#paused-panel")).toBeVisible();
  await page.screenshot({ path: "test-results/paused.png", fullPage: true });
  await page.waitForTimeout(2500);
  await page.getByRole("button", { name: "Verder met typen" }).click();
  await expect(page.locator("#line")).toBeFocused();
  await page.keyboard.type(TEXT.slice(5));
  const text = await page.locator("#res-time").textContent();
  const seconds = Number.parseFloat(text.replace(",", "."));
  expect(seconds).toBeLessThan(2);
});

test("toetsenbord: Pauze-knop bereikbaar en wisselt naar Verder", async ({ page }) => {
  await startAndFocus(page);
  await page.keyboard.type("f");
  await page.keyboard.press("Tab");
  await expect(page.locator("#paused-panel")).toBeVisible();
  await expect(page.locator("#pause")).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.locator("#paused-panel")).toBeHidden();
});

test("ingelogde gebruiker slaat op en ziet eigen voortgang; opslagfout is zichtbaar", async ({
  page,
}) => {
  await page.goto("/accounts/login/");
  await page.getByLabel("E-mailadres").fill("e2e@example.com");
  await page.getByLabel("Wachtwoord").fill("geit-op-de-berg-42");
  await page.getByRole("button", { name: "Aanmelden", exact: true }).first().click();
  await expect(page.getByRole("link", { name: "Mijn voortgang" })).toBeVisible();

  await startAndFocus(page);
  await page.keyboard.type(TEXT);
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  await page.goto("/voortgang/");
  await expect(page.getByRole("list", { name: "Mijn recente oefeningen" })).toContainText("Geit op de thuisrij");
  await expect(page.getByRole("img", { name: "5 van 5 sterren" }).first()).toBeVisible();
  await expect(page.getByText("Beker verdiend!", { exact: false }).first()).toBeVisible();
  await page.screenshot({ path: "test-results/progress.png", fullPage: true });

  await page.route("**/resultaat/", (route) => route.fulfill({ status: 500, body: "boem" }));
  await startAndFocus(page);
  await page.keyboard.type(TEXT);
  await expect(page.locator("#save-status")).toContainText("Niet opgeslagen");
  await expect(page.getByRole("button", { name: "Opnieuw opslaan" })).toBeVisible();
  await page.unroute("**/resultaat/");
  await page.getByRole("button", { name: "Opnieuw opslaan" }).click();
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
});

test("dashboard rendert op smal scherm zonder horizontaal scrollen", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 800 });
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
  );
  expect(overflow).toBe(false);
  await page.screenshot({ path: "test-results/home-mobile.png", fullPage: true });
});

test("herhalen vervangt vijf sterren en beker door de nieuwe beoordeling", async ({ page }) => {
  await startAndFocus(page);
  await page.keyboard.type(TEXT);
  await expect(page.locator("#res-trophy")).toBeVisible();
  await page.locator(".result-details summary").click();
  await page.getByRole("button", { name: "Nog een keer" }).click();
  await page.keyboard.type("x".repeat(TEXT.length * 2));
  await page.keyboard.type(TEXT);
  await expect(page.locator("#res-stars .is-earned")).toHaveCount(1);
  await expect(page.getByRole("img", { name: "1 van 5 sterren" })).toBeVisible();
  await expect(page.locator("#res-trophy")).toBeHidden();
  await expect(page.locator("#res-trophy-message")).toBeHidden();
  await expect(page.locator("#res-accuracy")).toBeHidden();
  await expect(page.locator("#res-message")).toContainText("Goed dat je doorging");
  await page.screenshot({ path: "test-results/result-one-star.png", fullPage: true, animations: "disabled" });
});

test("nieuwe vormgeving blijft bruikbaar met toetsenbord en minder beweging", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Grote sprongen. Met kleine vingers." })).toBeVisible();
  await page.screenshot({ path: "test-results/home-desktop.png", fullPage: true });
  await page.keyboard.press("Tab");
  await expect(page.getByRole("link", { name: "Naar de inhoud" })).toBeFocused();
  await startAndFocus(page);
  await page.keyboard.type(TEXT);
  expect(await page.locator("#res-stars .star").first().evaluate(
    (element) => getComputedStyle(element).animationName,
  )).toBe("none");
  await page.setViewportSize({ width: 375, height: 800 });
  await expect(page.locator("#res-trophy")).toBeVisible();
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
  );
  expect(overflow).toBe(false);
  await page.screenshot({ path: "test-results/result-mobile.png", fullPage: true });
});

async function completeCurrent(page, { sloppy = false } = {}) {
  const text = await page.locator("#exercise").getAttribute("data-text");
  await page.getByRole("button", { name: "Start de oefening" }).click();
  await expect(page.locator("#line")).toBeFocused();
  if (sloppy) await page.keyboard.type("x".repeat(text.length * 2));
  await page.keyboard.type(text);
  await expect(page.locator("#result")).toBeVisible();
}

async function expectNoOverflow(page) {
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
  );
  expect(overflow).toBe(false);
}

async function login(page) {
  await page.goto("/accounts/login/");
  await page.getByLabel("E-mailadres").fill("e2e@example.com");
  await page.getByLabel("Wachtwoord").fill("geit-op-de-berg-42");
  await page.getByRole("button", { name: "Aanmelden", exact: true }).first().click();
  await expect(page.getByRole("link", { name: "Mijn voortgang" })).toBeVisible();
}

test("gast loopt moment 1 door: vingerhulp met toetsenbord, lage score blokkeert niets", async ({
  page,
}) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Van thuisrij tot hele zinnen" })).toBeVisible();
  await expect(page.locator(".module-panel")).toHaveCount(6);
  await expect(page.getByText("onthoudt de typgeit niet welke opdrachten")).toBeVisible();
  await page.screenshot({ path: "test-results/module-home.png", fullPage: true });
  await page.getByRole("link", { name: /Start de oefenroute/ }).click();
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(page.getByText("Schema van een QWERTY-toetsenbord").first()).toBeVisible();
  await expect(page.getByText("Dit is een vingeroefening")).toBeVisible();
  await page.screenshot({ path: "test-results/module-exercise.png", fullPage: true });

  await page.getByRole("button", { name: "Start de oefening" }).click();
  await expect(page.locator("#finger-help")).toBeHidden();
  await page.locator("#finger-toggle").focus();
  await page.keyboard.press("Enter");
  await expect(page.locator("#finger-toggle")).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator("#finger-now")).toContainText("linkerhand, wijsvinger");
  await page.screenshot({ path: "test-results/module-finger-help.png", fullPage: true });
  await page.getByRole("button", { name: "Opnieuw beginnen" }).click();
  await page.keyboard.type("x".repeat(60));
  await page.keyboard.type("ff jj ff jj fff jjj fff jjj");
  await expect(page.getByRole("img", { name: "1 van 5 sterren" })).toBeVisible();
  await expect(page.getByRole("link", { name: /Volgende opdracht/ })).toBeVisible();
  await page.getByRole("link", { name: /Volgende opdracht/ }).click();

  await completeCurrent(page);
  await page.getByRole("link", { name: /Volgende opdracht/ }).click();
  await completeCurrent(page);
  await page.getByRole("link", { name: /Volgende opdracht/ }).click();
  await expect(page.getByText("opdracht 4 van 4")).toBeVisible();
  await completeCurrent(page);
  await expect(page.getByRole("link", { name: "Klaar voor nu" })).toBeVisible();
  await expect(page.getByRole("link", { name: /Toch verder met moment 2/ })).toBeVisible();
  await expect(page.getByRole("link", { name: /Volgende opdracht/ })).toHaveCount(0);
  await expect(page.locator("#save-status")).toContainText("niet bewaard");
  await page.screenshot({ path: "test-results/module-moment-end.png", fullPage: true });
  await page.getByRole("link", { name: /Toch verder met moment 2/ }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Opwarmen: f, j en spatie");
});

test("opgeslagen module-voortgang overleeft opnieuw aanmelden; laatste opdracht alleen is niet af", async ({
  page,
}) => {
  await login(page);
  await page.goto("/oefening/start-6-4/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page);
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  await expect(page.getByRole("link", { name: "Klaar voor nu" })).toBeVisible();
  await page.goto("/");
  await expect(page.getByText("1 van 136 opdrachten geoefend")).toBeVisible();
  await expect(page.getByText("Oefenroute geoefend")).toHaveCount(0);

  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page, { sloppy: true });
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");

  await page.context().clearCookies();
  await login(page);
  await page.goto("/");
  await expect(page.getByText("2 van 136 opdrachten geoefend")).toBeVisible();
  await expect(page.getByRole("link", { name: /Ga verder met de oefenroute/ })).toHaveAttribute(
    "href",
    "/oefening/start-1-2/",
  );
  await expect(page.getByText("hier verder")).toBeVisible();
  await page.screenshot({ path: "test-results/module-home-progress.png", fullPage: true });
  await page.goto("/voortgang/");
  await expect(page.getByText("2 van 136 opdrachten geoefend")).toBeVisible();
});

test("startmodule blijft bruikbaar op smal scherm", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 800 });
  await page.goto("/");
  await expectNoOverflow(page);
  await page.screenshot({ path: "test-results/module-home-mobile.png", fullPage: true });
  await page.goto("/oefening/start-5-2/");
  await expect(page.getByText("Schema van een QWERTY-toetsenbord").first()).toBeVisible();
  await expectNoOverflow(page);
  await page.screenshot({ path: "test-results/module-exercise-mobile.png", fullPage: true });
  await page.getByRole("button", { name: "Start de oefening" }).click();
  await page.locator("#finger-toggle").click();
  await expect(page.locator("#finger-now")).toContainText("linkerhand, middelvinger");
  await expectNoOverflow(page);
});

async function typeAndFinish(page) {
  await completeCurrent(page);
  await expect(page.locator("#result")).toBeVisible();
}

test("module-overgang: einde van module 1 biedt stop, herhaalplek en doorgaan met module 2", async ({
  page,
}) => {
  await page.goto("/oefening/start-6-4/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await typeAndFinish(page);
  await expect(page.getByText("Deze module zit erop")).toBeVisible();
  await expect(page.getByRole("link", { name: "Klaar voor nu" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Herhaalplek" }).first()).toBeVisible();
  await page.screenshot({ path: "test-results/module-end.png", fullPage: true });
  await page.getByRole("link", { name: /Toch verder met module 2, moment 1/ }).click();
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Opwarmen: bekende woorden");
});

test("nieuwe letters met Shift en leestekens kunnen worden afgerond", async ({ page }) => {
  await page.goto("/oefening/m6-4-2/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(page.getByText("Vraagteken").first()).toBeVisible();
  await page.getByRole("button", { name: "Start de oefening" }).click();
  await page.locator("#finger-toggle").click();
  await expect(page.locator("#kb-live")).toBeVisible();
  await expect(page.locator("#kb-live .is-target").first()).toBeVisible();
  await page.getByRole("button", { name: "Opnieuw beginnen" }).click();
  const text = await page.locator("#exercise").getAttribute("data-text");
  await page.keyboard.type(text);
  await expect(page.locator("#result")).toBeVisible();
  await page.goto("/oefening/m6-1-2/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(page.getByText("Hoofdletter").first()).toBeVisible();
  await page.screenshot({ path: "test-results/shift-intro.png", fullPage: true });
  await completeCurrent(page);
});

test("herhaalplek: kies tekst, lange tekst, terugkeren naar de route zonder routevoortgang", async ({
  page,
}) => {
  await login(page);
  await page.goto("/");
  const before = await page.locator(".module-status strong").first().textContent();
  await page.goto("/herhalen/");
  await expect(page.getByRole("heading", { name: "Herhaalplek" })).toBeVisible();
  await page.screenshot({ path: "test-results/practice-hub.png", fullPage: true });
  await page.locator("#lange-teksten summary").click();
  await page.getByRole("link", { name: /Een ochtend op de boerderij/ }).click();
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(page.getByText("telt niet mee voor de oefenroute")).toBeVisible();
  await page.screenshot({ path: "test-results/practice-long.png", fullPage: true });
  await completeCurrent(page);
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  await expect(page.getByRole("link", { name: /Andere herhaaltekst/ })).toBeVisible();
  await expect(page.getByRole("link", { name: "Herhaalplek" }).first()).toBeVisible();
  await page.goto("/");
  await expect(page.locator(".module-status strong").first()).toHaveText(before);
  await page.goto("/herhalen/");
  await page.locator("#lange-teksten summary").click();
  await expect(page.getByText("1× geoefend")).toBeVisible();
});

test("herhaalplek en nieuwe route: smal scherm en minder beweging", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.setViewportSize({ width: 375, height: 800 });
  for (const url of ["/herhalen/", "/oefening/herhaal-5-2/", "/oefening/lang-3/", "/oefening/m3-1-2/"]) {
    await page.goto(url);
    await expectNoOverflow(page);
  }
  await page.screenshot({ path: "test-results/keyboard-mobile.png", fullPage: true });
  await page.goto("/");
  await page.locator("#module-3 summary").click();
  await expect(page.getByRole("link", { name: /Nieuw: r en u/ })).toBeVisible();
  await expectNoOverflow(page);
  await page.screenshot({ path: "test-results/route-mobile.png", fullPage: true });
});
