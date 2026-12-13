import { expect, test } from "@playwright/test";

const EXERCISE = "/oefening/thuisrij-letters/";
const TEXT = "fff jjj ddd kkk sss lll fj fj dk dk sl sl";

async function startAndFocus(page) {
  await page.goto(EXERCISE);
  await page.locator("#exercise[data-ready='true']").waitFor();
  await page.getByRole("button", { name: /Start de oefening|Opnieuw proberen/ }).click();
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
  await page.getByRole("button", { name: /Start de oefening|Opnieuw proberen/ }).click();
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

async function login(page, email = "e2e@example.com") {
  await page.goto("/accounts/login/");
  await page.getByLabel("E-mailadres").fill(email);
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

  await page.getByRole("button", { name: /Start de oefening|Opnieuw proberen/ }).click();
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
  await expect(page.locator("#res-guidance")).toContainText("één keer helemaal opnieuw");
  await expect(page.getByRole("link", { name: /Volgende opdracht/ })).toBeHidden();
  await page.screenshot({ path: "test-results/guided-retry.png", fullPage: true });
  await page.reload();
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(page.locator("#guided-state")).toContainText("opnieuw");
  await page.getByRole("button", { name: /Start de oefening|Opnieuw proberen/ }).click();
  await page.keyboard.type("ff jj ff jj fff jjj fff jjj");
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
    "/oefening/start-1-1/",
  );
  await expect(page.getByText("nog oefenen").first()).toBeVisible();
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
  await page.getByRole("button", { name: /Start de oefening|Opnieuw proberen/ }).click();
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
  await page.getByRole("button", { name: /Start de oefening|Opnieuw proberen/ }).click();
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
  const before = await page.locator(".route-status strong").first().textContent();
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
  await expect(page.locator(".route-status strong").first()).toHaveText(before);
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

test("account: eerste lage poging vraagt één herkansing, directe URL's blijven dicht, daarna bewuste keuze", async ({
  page,
}) => {
  await login(page, "e2e-retry@example.com");
  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page, { sloppy: true });
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  await expect(page.locator("#res-guidance")).toContainText("één keer helemaal opnieuw");
  await expect(page.getByRole("link", { name: /Volgende opdracht/ })).toBeHidden();
  await expect(page.locator("#guided-continue")).toBeHidden();

  // Directe URL naar een latere stap leidt terug; vrij herhalen en de herhaalplek blijven open.
  await page.goto("/oefening/start-1-2/");
  await expect(page).toHaveURL(/\/oefening\/start-1-1\/$/);
  await page.goto("/oefening/herhaal-1-1/");
  await expect(page).toHaveURL(/herhaal-1-1/);
  await page.goto("/");
  await expect(page.getByText("nog oefenen").first()).toBeVisible();

  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page, { sloppy: true });
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  await expect(page.locator("#guided-continue")).toBeVisible();
  await expect(page.getByRole("link", { name: /Volgende opdracht/ })).toBeHidden();
  await page.screenshot({ path: "test-results/guided-choice.png", fullPage: true });
  await page.locator("#guided-continue").click();
  await expect(page).toHaveURL(/\/oefening\/start-1-2\/$/);
  await page.goto("/voortgang/");
  await expect(page.getByRole("heading", { name: "Nog oefenen" })).toBeVisible();
  await expect(page.getByText("doel nog niet gehaald").first()).toBeVisible();
});

test("account: opslagfout houdt de route dicht en opnieuw opslaan geeft één poging", async ({
  page,
}) => {
  await login(page, "e2e-error@example.com");
  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await page.route("**/resultaat/", (route) => route.fulfill({ status: 500, body: "boem" }));
  await completeCurrent(page);
  await expect(page.locator("#save-status")).toContainText("Niet opgeslagen");
  await expect(page.getByRole("link", { name: /Volgende opdracht/ })).toBeHidden();
  await page.unroute("**/resultaat/");
  await page.getByRole("button", { name: "Opnieuw opslaan" }).first().click();
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  await expect(page.getByRole("link", { name: /Volgende opdracht/ })).toBeVisible();
  await page.goto("/voortgang/");
  await expect(page.getByRole("list", { name: "Mijn recente oefeningen" }).locator("li")).toHaveCount(1);
});

test("gast zonder browseropslag krijgt eerlijke melding en herkansing op dezelfde pagina", async ({
  page,
}) => {
  await page.addInitScript(() => {
    Object.defineProperty(window, "sessionStorage", {
      get() {
        throw new Error("geblokkeerd");
      },
    });
  });
  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(page.locator("#guided-storage")).toContainText("geen tijdelijke opslag");
  await completeCurrent(page, { sloppy: true });
  await expect(page.locator("#res-guidance")).toContainText("één keer helemaal opnieuw");
  await expect(page.getByRole("link", { name: /Volgende opdracht/ })).toBeHidden();
  await page.getByRole("button", { name: "Opnieuw proberen" }).click();
  await page.keyboard.type("x".repeat(60));
  await page.keyboard.type(await page.locator("#exercise").getAttribute("data-text"));
  await expect(page.locator("#guided-continue")).toBeVisible();
  await page.locator("#guided-continue").click();
  await expect(page).toHaveURL(/\/oefening\/start-1-2\/$/);
});

test("lange tekst: persoonlijk tempo los van sterren, eerste meting is startpunt", async ({
  page,
}) => {
  await page.addInitScript(() => {
    window.__skew = 0;
    const original = performance.now.bind(performance);
    performance.now = () => original() + window.__skew;
  });
  await login(page, "e2e-final@example.com");
  await page.goto("/oefening/lang-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  const text = await page.locator("#exercise").getAttribute("data-text");
  for (let round = 0; round < 2; round += 1) {
    await page.getByRole("button", { name: round ? /Nog een keer/ : "Start de oefening" }).click();
    await page.keyboard.type(text.slice(0, 1));
    await page.evaluate((extra) => (window.__skew += extra), round ? 25000 : 40000);
    await page.keyboard.type(text.slice(1));
    await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
    await expect(page.locator("#res-tempo-text")).toContainText(
      round ? "Vorige keer" : "Je startpunt",
    );
    await expect(page.getByRole("img", { name: "5 van 5 sterren" })).toBeVisible();
  }
  await page.screenshot({ path: "test-results/tempo-result.png", fullPage: true });
  await page.goto("/herhalen/");
  await page.locator("#lange-teksten summary").click();
  await expect(page.getByText("laatste tempo")).toBeVisible();
});

test("laat opslagantwoord van een eerdere poging toont de nieuwste begeleiding bij de huidige poging", async ({
  page,
}) => {
  await login(page, "e2e-late@example.com");
  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  let release;
  const gate = new Promise((resolve) => (release = resolve));
  let calls = 0;
  await page.route("**/resultaat/", async (route) => {
    calls += 1;
    if (calls === 1) await gate;
    await route.continue();
  });
  await completeCurrent(page, { sloppy: true });
  await page.locator("#again").click();
  const text = await page.locator("#exercise").getAttribute("data-text");
  await page.keyboard.type("x".repeat(text.length * 2));
  await page.keyboard.type(text);
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  await expect(page.locator("#res-guidance")).toContainText("één keer helemaal opnieuw");
  await expect(page.locator("#guided-continue")).toBeHidden();
  release();
  await expect(page.locator("#guided-continue")).toBeVisible();
  await expect(page.locator("#res-guidance-title")).toHaveText("Weer net niet");
  await expect(page.getByRole("img", { name: "1 van 5 sterren" })).toBeVisible();
  await page.goto("/voortgang/");
  await expect(page.getByRole("list", { name: "Mijn recente oefeningen" }).locator("li")).toHaveCount(2);
});

test("gast: leesfout in browseropslag wordt in het resultaat gemeld en de herkansing blijft werken", async ({
  page,
}) => {
  await page.addInitScript(() => {
    const data = new Map();
    window.__breakRead = false;
    const fake = {
      getItem: (key) => {
        if (window.__breakRead) throw new Error("leesfout");
        return data.has(key) ? data.get(key) : null;
      },
      setItem: (key, value) => data.set(key, String(value)),
      removeItem: (key) => data.delete(key),
    };
    Object.defineProperty(window, "sessionStorage", { get: () => fake });
  });
  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(page.locator("#guided-storage")).toContainText("onthoudt de typgeit alleen in dit tabblad");
  await completeCurrent(page, { sloppy: true });
  await expect(page.locator("#res-guidance")).toContainText("één keer helemaal opnieuw");
  await page.evaluate(() => (window.__breakRead = true));
  await page.locator("#again").click();
  const text = await page.locator("#exercise").getAttribute("data-text");
  await page.keyboard.type("x".repeat(text.length * 2));
  await page.keyboard.type(text);
  await expect(page.locator("#res-guidance-title")).toHaveText("Weer net niet");
  await expect(page.locator("#res-guidance-text")).toContainText("geen tijdelijke opslag");
  await expect(page.locator("#guided-continue")).toBeVisible();
});

test("gast: een open herkansing wordt op de route en bij latere stappen aangeraden, zonder slot", async ({
  page,
}) => {
  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page, { sloppy: true });
  await expect(page.locator("#res-guidance")).toContainText("één keer helemaal opnieuw");
  await page.goto("/oefening/start-1-2/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(page.locator("#guided-earlier")).toContainText("Eerst nog even opnieuw proberen");
  await expect(page.getByRole("button", { name: /Start de oefening|Opnieuw proberen/ })).toBeEnabled();
  await page.goto("/");
  await expect(page.locator("#guest-guidance")).toContainText("herkansing open");
  await expect(page.locator(".step-state.needs").first()).toHaveText("nog oefenen");
});

test("tempo: referentie ligt vast bij het laden, ook als een ander tabblad eerst opslaat", async ({
  context,
}) => {
  await context.addInitScript(() => {
    window.__skew = 0;
    const original = performance.now.bind(performance);
    performance.now = () => original() + window.__skew;
  });
  const first = await context.newPage();
  await login(first, "e2e-tabs@example.com");
  async function run(tab, skew) {
    const text = await tab.locator("#exercise").getAttribute("data-text");
    await tab.getByRole("button", { name: /Start de oefening|Nog een keer/ }).click();
    await tab.keyboard.type(text.slice(0, 1));
    await tab.evaluate((extra) => (window.__skew += extra), skew);
    await tab.keyboard.type(text.slice(1));
    await expect(tab.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  }
  await first.goto("/oefening/lang-1/");
  await first.locator("#exercise[data-ready='true']").waitFor();
  await run(first, 60000);
  const start = await first.locator("#res-tempo-text").textContent();
  const reference = /(\d+) woorden/.exec(start)[1];

  const tabA = await context.newPage();
  await tabA.goto("/oefening/lang-1/");
  await tabA.locator("#exercise[data-ready='true']").waitFor();
  await expect(tabA.locator("#tempo-intro-text")).toContainText(`${reference} woorden`);
  const tabB = await context.newPage();
  await tabB.goto("/oefening/lang-1/");
  await tabB.locator("#exercise[data-ready='true']").waitFor();
  await run(tabB, 22000);
  await run(tabA, 40000);
  await expect(tabA.locator("#res-tempo-text")).toContainText(`Vorige keer ${reference}`);
  await expect(tabA.locator("#tempo-intro-text")).toContainText("probeer");
  await run(tabA, 30000);
  await expect(tabA.locator("#res-tempo-text")).not.toContainText(`Vorige keer ${reference}`);
});

async function slowAttempt(page) {
  const text = await page.locator("#exercise").getAttribute("data-text");
  await page.getByRole("button", { name: /Start de oefening|Opnieuw proberen|Nog een keer/ }).click();
  await page.keyboard.type(text.slice(0, 1));
  await page.evaluate(() => (window.__skew += 600000));
  await page.keyboard.type(text.slice(1));
  await expect(page.locator("#result")).toBeVisible();
}

test("tempo-stap: nauwkeurig maar te langzaam blijft dicht, opnieuw proberen staat eerst", async ({
  page,
}) => {
  await page.addInitScript(() => {
    window.__skew = 0;
    const original = performance.now.bind(performance);
    performance.now = () => original() + window.__skew;
  });
  await login(page, "e2e-strict@example.com");
  await page.goto("/oefening/start-1-2/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(page.locator("ul.goal-list:not([id])")).toBeVisible();
  for (let round = 0; round < 3; round += 1) {
    await slowAttempt(page);
    await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
    await expect(page.locator("#res-goals")).toContainText("Nauwkeurigheid");
    await expect(page.locator("#res-goals li[data-ok='true']")).toHaveCount(1);
    await expect(page.locator("#res-goals li[data-ok='false']")).toHaveCount(1);
    await expect(page.locator("#guided-continue")).toBeHidden();
    await expect(page.getByRole("link", { name: /Volgende opdracht/ })).toBeHidden();
    const order = await page.locator("#result-actions").evaluate((box) =>
      [...box.querySelectorAll("a:not([hidden]), button:not([hidden])")]
        .filter((el) => el.offsetParent !== null)
        .map((el) => el.textContent.trim()),
    );
    expect(order[0]).toBe("Opnieuw proberen");
    await page.keyboard.press("Tab");
    await expect(page.getByRole("button", { name: "Opnieuw proberen" })).toBeFocused();
    if (round === 0) {
      await expect(page.locator("#res-stars .is-earned")).toHaveCount(5);
      await expect(page.locator("#res-trophy")).toBeVisible();
      await page.screenshot({
        path: "test-results/strict-miss.png",
        fullPage: true,
        animations: "disabled",
      });
    }
    await page.reload();
    await page.locator("#exercise[data-ready='true']").waitFor();
  }
  await page.goto("/oefening/start-1-3/");
  await expect(page).toHaveURL(/\/oefening\/start-1-2\/$/);
  await page.goto("/oefening/herhaal-1-1/");
  await expect(page).toHaveURL(/herhaal-1-1/);
  await page.goto("/oefening/start-1-2/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page);
  await expect(page.locator("#res-goals li[data-ok='true']")).toHaveCount(2);
  await expect(page.getByRole("link", { name: /Volgende opdracht/ })).toBeVisible();
});

test("beste sterren: account en gast, compact op mobiel, onaangetast door een lagere poging", async ({
  page,
}) => {
  await page.addInitScript(() => {
    window.__skew = 0;
    const original = performance.now.bind(performance);
    performance.now = () => original() + window.__skew;
  });
  await page.setViewportSize({ width: 360, height: 740 });
  await login(page, "e2e-stars@example.com");
  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page);
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  await page.goto("/oefening/start-1-2/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await slowAttempt(page);
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  await page.goto("/oefening/thuisrij-letters/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page, { sloppy: true });
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  await page.goto("/");
  await expect(page.locator("[data-best-slot='start-1-1']")).toContainText("Beste: 5 van 5 sterren");
  await expect(page.locator("[data-best-slot='start-1-3']")).toContainText("Nog niet geoefend");
  const slot = page.locator("[data-best-slot='start-1-2']");
  await expect(slot).toContainText("Beste: 5 van 5 sterren, beker");
  await expect(slot.locator(".star.is-earned")).toHaveCount(5);
  await expect(slot.locator(".trophy")).toBeVisible();
  const card = page.locator(".moment-card").filter({ has: slot });
  await expect(card.locator("a[href$='start-1-2/'] .step-state.needs")).toHaveText("nog oefenen");
  await expect(page.locator("#module-1")).toHaveJSProperty("open", true);
  await expectNoOverflow(page);
  await card.scrollIntoViewIfNeeded();
  await card.screenshot({ path: "test-results/best-stars-mobile.png", animations: "disabled" });
  await page.goto("/herhalen/");
  await expect(page.getByText("Nog niet geoefend").first()).toBeVisible();
  await expectNoOverflow(page);
});

test("gast: open tempostap houdt elke latere routestap dicht in dit tabblad, vrij oefenen niet", async ({
  page,
}) => {
  await page.addInitScript(() => {
    window.__skew = 0;
    const original = performance.now.bind(performance);
    performance.now = () => original() + window.__skew;
  });
  await page.goto("/oefening/start-1-2/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await slowAttempt(page);
  const start = page.locator("#start");
  for (const later of ["/oefening/start-2-2/", "/oefening/start-1-3/"]) {
    await page.goto(later);
    await page.locator("#exercise[data-ready='true']").waitFor();
    await expect(start).toBeHidden();
    await expect(page.locator("#guided-earlier")).toContainText("Eerst nog even opnieuw proberen");
    await page.reload();
    await page.locator("#exercise[data-ready='true']").waitFor();
    await expect(start).toBeHidden();
    await page.keyboard.press("Enter");
    await expect(page.locator("#line")).not.toBeFocused();
  }
  await page.goto("/oefening/herhaal-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(page.getByRole("button", { name: /Start de oefening/ })).toBeVisible();
  await page.goto("/oefening/thuisrij-letters/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(page.getByRole("button", { name: /Start de oefening/ })).toBeVisible();

  await page.goto("/oefening/start-1-2/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page);
  await expect(page.locator("#res-goals li[data-ok='true']")).toHaveCount(2);
  await page.goto("/oefening/start-2-2/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await expect(start).toBeVisible();
});

test("intro-keuze: Opnieuw proberen blijft eerste actie op resultaat en na herladen", async ({
  page,
}) => {
  await login(page, "e2e-gate@example.com");
  for (let round = 0; round < 2; round += 1) {
    await page.goto("/oefening/start-1-1/");
    await page.locator("#exercise[data-ready='true']").waitFor();
    await completeCurrent(page, { sloppy: true });
    await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  }
  await expect(page.locator("#guided-continue")).toBeVisible();
  const order = await page.locator("#result-actions").evaluate((box) =>
    [...box.querySelectorAll("a, button")]
      .filter((el) => el.offsetParent !== null)
      .map((el) => el.textContent.trim()),
  );
  expect(order[0]).toBe("Opnieuw proberen");
  expect(order.indexOf("Toch verder, later oefenen")).toBeGreaterThan(0);
  await page.reload();
  await page.locator("#exercise[data-ready='true']").waitFor();
  const buttons = await page.locator("#start, #guided-continue-intro").evaluateAll((els) =>
    els.filter((el) => el.offsetParent !== null).map((el) => el.textContent.trim()),
  );
  expect(buttons[0]).toMatch(/^Opnieuw proberen/);
  expect(buttons[1]).toBe("Toch verder, later oefenen");
});

test("gast: beste sterren blijven in dit tabblad, zonder tekst", async ({ page }) => {
  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page);
  await expect(page.locator("#save-status")).toContainText("beste sterren");
  await page.goto("/");
  await expect(page.locator("[data-best-slot='start-1-1']")).toContainText("Beste: 5 van 5 sterren");
  await expect(page.locator("[data-best-slot='start-1-2']")).toContainText("Nog niet geoefend");
  const stored = await page.evaluate(() => sessionStorage.getItem("typgeit:begeleiding:v1"));
  expect(stored).not.toContain("fff");
});

async function expectModuleAboveFold(page) {
  const viewport = page.viewportSize();
  const summary = await page.locator(".module-panel[open] > summary").first().boundingBox();
  const card = await page.locator(".module-panel[open] .moment-card h3").first().boundingBox();
  expect(summary.y + summary.height).toBeLessThanOrEqual(viewport.height);
  expect(card.y + card.height).toBeLessThanOrEqual(viewport.height);
}

for (const size of [
  { width: 1280, height: 800 },
  { width: 360, height: 740 },
]) {
  test(`ingelogd: compacte beginpagina toont modules zonder scrollen (${size.width}px)`, async ({
    page,
  }) => {
    await page.setViewportSize(size);
    await login(page);
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("Jouw oefenroute");
    await expect(page.getByRole("heading", { name: "Grote sprongen. Met kleine vingers." })).toHaveCount(0);
    await expect(page.locator(".mascot-scene")).toHaveCount(0);
    await expect(page.getByRole("link", { name: "Uitleg" })).toBeVisible();
    await page.screenshot({
      path: `test-results/home-signed-in-${size.width}.png`,
      animations: "disabled",
    });
    await expectModuleAboveFold(page);
    await expectNoOverflow(page);
  });

  test(`gast en uitlegpagina: korte intro en geen overflow (${size.width}px)`, async ({ page }) => {
    await page.setViewportSize(size);
    await page.goto("/");
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    await expect(page.getByRole("link", { name: "Uitleg" })).toBeVisible();
    await expectNoOverflow(page);
    await page.getByRole("link", { name: "Uitleg" }).click();
    await expect(page).toHaveURL(/\/uitleg\/$/);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText("Zo werkt de typgeit");
    await expect(page.getByRole("link", { name: "Uitleg" })).toHaveAttribute("aria-current", "page");
    await expectNoOverflow(page);
    await page.screenshot({ path: `test-results/explanation-${size.width}.png`, fullPage: true });
    await page.getByRole("link", { name: /Naar de oefenroute/ }).click();
    await expect(page.locator("#oefenroute")).toBeVisible();
  });
}

test("ingelogd met opwarmtip en nog-oefenen: modulekop blijft zichtbaar zonder scrollen", async ({
  page,
}) => {
  await login(page, "e2e-return@example.com");
  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page);
  await page.goto("/oefening/start-1-2/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page, { sloppy: true });
  for (const size of [
    { width: 1280, height: 800 },
    { width: 360, height: 740 },
  ]) {
    await page.setViewportSize(size);
    await page.goto("/");
    const details = page.locator(".route-bar ~ details.finger-details");
    await expect(details.locator("summary")).toContainText("Nog oefenen (1)");
    await expect(details.locator("summary")).toContainText("Opwarmen of herhalen");
    await expect(details).not.toHaveAttribute("open", "");
    const summary = await page.locator(".module-panel[open] > summary").first().boundingBox();
    expect(summary.y + summary.height).toBeLessThanOrEqual(size.height);
    await details.locator("summary").click();
    await expect(details.getByText("Een tijdje weggeweest?")).toBeVisible();
    await expectNoOverflow(page);
  }
  await expect(page.getByRole("heading", { name: "Modules", level: 2 })).toBeAttached();
});

test("ingelogd: uitleg en navigatie lopen niet over op smal scherm", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 740 });
  await login(page);
  await page.goto("/uitleg/");
  await expectNoOverflow(page);
});

async function practiceStep(page, slug, options) {
  await page.goto(`/oefening/${slug}/`);
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page, options);
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
}

test("account: één module opnieuw beginnen laat de rest staan; Nee en terug wissen niets", async ({
  page,
}) => {
  await login(page, "e2e-reset-module@example.com");
  await practiceStep(page, "m2-1-1");
  await practiceStep(page, "start-1-1");
  await page.goto("/uitleg/");
  await expect(page.locator("#guest-clear")).toHaveCount(0);

  await page.goto("/voortgang/");
  await expect(page.getByText("2 van 136 opdrachten geoefend")).toBeVisible();
  await expect(page.locator(".reset-options")).not.toHaveAttribute("open", "");
  await page.locator(".reset-options summary").click();
  await page.locator(".reset-options").getByRole("link", { name: /^Module 1 · / }).click();
  await expect(page.getByRole("heading", { name: "Module 1 opnieuw beginnen" })).toBeVisible();
  await expect(page.getByText("1 bewaarde poging")).toBeVisible();

  await page.goBack();
  await page.goto("/voortgang/");
  await expect(page.getByText("2 van 136 opdrachten geoefend")).toBeVisible();

  await page.locator(".reset-options summary").click();
  await page.locator(".reset-options").getByRole("link", { name: /^Module 1 · / }).click();
  await page.getByRole("link", { name: "Nee, terug" }).click();
  await expect(page).toHaveURL(/\/voortgang\/$/);
  await expect(page.getByText("2 van 136 opdrachten geoefend")).toBeVisible();

  await page.locator(".reset-options summary").click();
  await page.locator(".reset-options").getByRole("link", { name: /^Module 1 · / }).click();
  await page.getByRole("button", { name: "Ja, wis en begin opnieuw" }).click();
  await expect(page).toHaveURL(/\/$/);
  await expect(page.getByText("is gewist", { exact: false })).toBeVisible();
  await expect(page.getByText("1 van 136 opdrachten geoefend")).toBeVisible();
  await expect(page.getByRole("link", { name: /Ga verder met de oefenroute/ })).toHaveAttribute(
    "href",
    "/oefening/start-1-1/",
  );
  await page.goto("/voortgang/");
  await expect(page.getByRole("link", { name: "Mijn voortgang" })).toBeVisible();
});

test("account: alles opnieuw beginnen toont een lege route en laat het account bestaan", async ({
  page,
}) => {
  await login(page, "e2e-reset-total@example.com");
  await practiceStep(page, "start-1-1");
  await page.goto("/voortgang/");
  await page.locator(".reset-options summary").click();
  await page.getByRole("link", { name: /^Alles wissen/ }).click();
  await expect(page.getByText("1 bewaarde poging")).toBeVisible();
  await page.getByRole("button", { name: "Ja, wis en begin opnieuw" }).click();
  await expect(page.getByText("Je voortgang is gewist", { exact: false })).toBeVisible();
  await expect(page.getByText("0 van 136 opdrachten geoefend")).toBeVisible();
  await expect(page.locator("[data-best-slot='start-1-1']")).not.toContainText("Beste");
  await page.goto("/voortgang/");
  await expect(page.getByText("Jouw avontuur begint hier.")).toBeVisible();
  await expect(page.locator(".reset-options")).toHaveCount(0);
  await page.goto("/privacy/");
  await expect(page.getByText("Wissen kan niet ongedaan worden gemaakt")).toBeVisible();
});

test("gast: tabstatus wissen in twee stappen, zonder serververkeer", async ({ page }) => {
  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page);
  await page.goto("/");
  await expect(page.locator("[data-best-slot='start-1-1']")).toContainText("Beste: 5 van 5 sterren");

  await page.goto("/uitleg/");
  const posts = [];
  page.on("request", (request) => {
    if (request.method() !== "GET") posts.push(request.url());
  });
  await page.getByRole("button", { name: "Wis wat dit tabblad onthoudt" }).click();
  await expect(page.getByText("Weet je het zeker?")).toBeVisible();
  await page.getByRole("button", { name: "Nee" }).click();
  await expect(page.locator("#guest-clear-status")).toContainText("niet gewist");
  expect(await page.evaluate(() => sessionStorage.getItem("typgeit:begeleiding:v1"))).not.toBeNull();

  await page.getByRole("button", { name: "Wis wat dit tabblad onthoudt" }).click();
  await page.getByRole("button", { name: "Ja, wis" }).click();
  await expect(page.locator("#guest-clear-status")).toContainText("Gewist");
  expect(await page.evaluate(() => sessionStorage.getItem("typgeit:begeleiding:v1"))).toBeNull();
  await page.getByRole("button", { name: "Wis wat dit tabblad onthoudt" }).click();
  await expect(page.locator("#guest-clear-status")).toContainText("niets te wissen");
  expect(posts).toEqual([]);

  await page.goto("/");
  await expect(page.locator("[data-best-slot='start-1-1']")).toContainText("Nog niet geoefend");
  await expect(page.locator("[data-best-slot='start-1-1']")).not.toContainText("Beste");
});

test("gast zonder browseropslag krijgt een eerlijke melding bij tab wissen", async ({ page }) => {
  await page.addInitScript(() => {
    Object.defineProperty(window, "sessionStorage", {
      get() {
        throw new Error("geblokkeerd");
      },
    });
  });
  await page.goto("/uitleg/");
  await page.getByRole("button", { name: "Wis wat dit tabblad onthoudt" }).click();
  await expect(page.locator("#guest-clear-status")).toContainText("niets te wissen");
  await expect(page.locator("#guest-clear-status")).toContainText("niet beschikbaar");
});

test("opnieuw beginnen: smal scherm zonder overloop en zichtbare opties", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 740 });
  await login(page, "e2e-reset-look@example.com");
  await practiceStep(page, "start-1-1");
  await page.goto("/voortgang/");
  await page.locator(".reset-options summary").click();
  await expectNoOverflow(page);
  await page.locator(".reset-options").screenshot({
    path: "test-results/reset-options.png",
    animations: "disabled",
  });
  await page.locator(".reset-options").getByRole("link", { name: /^Module 2 · / }).click();
  await expectNoOverflow(page);
  await page.locator(".reset-confirm").screenshot({
    path: "test-results/reset-confirm-empty.png",
    animations: "disabled",
  });
  await page.goto("/voortgang/");
  await page.locator(".reset-options summary").click();
  await page.locator(".reset-options").getByRole("link", { name: /^Module 1 · / }).click();
  await expectNoOverflow(page);
  await page.locator(".reset-confirm").screenshot({
    path: "test-results/reset-confirm.png",
    animations: "disabled",
  });
});

test("gast: uitleg met open bevestiging loopt niet over op smal scherm", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 740 });
  await page.goto("/oefening/start-1-1/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  await completeCurrent(page);
  await page.goto("/uitleg/");
  await page.getByRole("button", { name: "Wis wat dit tabblad onthoudt" }).click();
  await expect(page.getByText("Weet je het zeker?")).toBeVisible();
  await expectNoOverflow(page);
  await page.locator("#guest-clear").screenshot({
    path: "test-results/guest-clear.png",
    animations: "disabled",
  });
});

async function skewClock(page) {
  await page.addInitScript(() => {
    window.__skew = 0;
    const original = performance.now.bind(performance);
    performance.now = () => original() + window.__skew;
  });
}

async function typeExam(page, { pauseAfter = null, skew = 0 } = {}) {
  await page.locator("#exercise[data-ready='true']").waitFor();
  const text = await page.locator("#exercise").getAttribute("data-text");
  await page.getByRole("button", { name: "Start de oefening" }).click();
  await expect(page.locator("#line")).toBeFocused();
  await page.keyboard.type(text.slice(0, 1));
  if (skew) await page.evaluate((extra) => (window.__skew += extra), skew);
  if (pauseAfter) {
    await page.keyboard.type(text.slice(1, pauseAfter));
    await page.keyboard.press("Escape");
    await expect(page.locator("#paused-panel")).toBeVisible();
    await page.getByRole("button", { name: "Verder met typen" }).click();
    await page.keyboard.type(text.slice(pauseAfter));
  } else {
    await page.keyboard.type(text.slice(1));
  }
  await expect(page.locator("#res-exam-goals")).toBeVisible();
  return text;
}

test("eindopdracht: halen zonder pauze geeft diploma; naam blijft in de browser; printen zonder menu", async ({
  page,
}) => {
  const requests = [];
  page.on("request", (request) => requests.push(`${request.url()} ${request.postData() || ""}`));
  await skewClock(page);
  await login(page, "e2e-exam-pass@example.com");
  await page.goto("/");
  const entry = page.locator(".exam-entry");
  await expect(entry).toHaveAttribute("data-exam-status", "available");
  await entry.getByRole("link", { name: /Start de eindopdracht/ }).click();
  await expect(page).toHaveURL(/\/eindopdracht\/$/);
  await expect(page.locator("#exam-intro")).toContainText("telt niet voor het diploma");
  await expect(page.locator("#exam-intro")).toContainText("geen officieel certificaat");
  const first = await page.locator("#exercise").getAttribute("data-slug");
  await typeExam(page, { skew: 10000 });
  await expect(page.locator("#res-exam-title")).toHaveText("Diploma-norm gehaald!");
  await expect(page.locator("#res-exam-goals li[data-ok='true']")).toHaveCount(3);
  await expect(page.locator("#save-status")).toHaveText("Opgeslagen in je voortgang.");
  await expect(page.locator("#res-diploma")).toBeVisible();
  await page.screenshot({ path: "test-results/exam-result.png", fullPage: true, animations: "disabled" });

  await page.locator("#res-diploma").click();
  await expect(page).toHaveURL(/\/diploma\/$/);
  await expect(page.locator("#diploma-line")).toHaveAttribute("data-empty", "true");
  await page.getByLabel("Typ hier je naam voor op het diploma").fill("Mila <b>Geit</b>");
  await expect(page.locator("#diploma-name-out")).toHaveText("Mila <b>Geit</b>");
  await expect(page.locator("#diploma-name-out b")).toHaveCount(0);
  await expect(page.locator(".diploma-facts")).toContainText("%");
  await expect(page.locator(".diploma-small")).toContainText("geen officieel certificaat");
  await page.screenshot({ path: "test-results/diploma-screen.png", fullPage: true, animations: "disabled" });

  const stored = await page.evaluate(() => JSON.stringify(localStorage) + JSON.stringify(sessionStorage));
  expect(stored).not.toContain("Mila");
  expect(requests.filter((line) => line.includes("Mila"))).toEqual([]);

  await page.emulateMedia({ media: "print" });
  await expect(page.locator(".site-header")).toBeHidden();
  await expect(page.locator(".site-footer")).toBeHidden();
  await expect(page.locator("#diploma-name")).toBeHidden();
  await expect(page.locator("#diploma-print")).toBeHidden();
  await expect(page.locator(".diploma")).toBeVisible();
  await expect(page.locator("#diploma-name-out")).toBeVisible();
  await page.screenshot({ path: "test-results/diploma-print.png", fullPage: true, animations: "disabled" });
  const pdf = await page.pdf({ format: "A4", printBackground: true, preferCSSPageSize: true });
  const pages = pdf.toString("latin1").match(/\/Type\s*\/Page[^s]/g) || [];
  expect(pages.length).toBe(1);
  await page.emulateMedia({ media: "screen" });

  await page.goto("/eindopdracht/");
  await page.locator("#exercise[data-ready='true']").waitFor();
  expect(await page.locator("#exercise").getAttribute("data-slug")).not.toBe(first);
  await page.goto(`/oefening/${first}/`);
  await expect(page).toHaveURL(/\/eindopdracht\/$/);
  await page.goto("/");
  await expect(page.locator(".exam-entry")).toHaveAttribute("data-exam-status", "earned");
  await expect(page.locator(".exam-entry").getByRole("link", { name: /Naar mijn diploma/ })).toBeVisible();
  await page.goto("/voortgang/");
  await expect(page.getByRole("list", { name: "Mijn recente oefeningen" })).toContainText("Eindopdracht ·");
});

test("eindopdracht: een pauze maakt er een oefenpoging van, ook al is alles goed", async ({
  page,
}) => {
  await skewClock(page);
  await login(page, "e2e-exam-fail@example.com");
  await page.goto("/eindopdracht/");
  await typeExam(page, { pauseAfter: 40, skew: 10000 });
  await expect(page.locator("#res-exam-title")).toHaveText("Nog niet gehaald");
  await expect(page.locator("#res-exam-text")).toContainText("telt niet voor het diploma");
  await expect(page.locator("#res-exam-goals")).toContainText("Pauze: ja");
  await expect(page.locator("#res-diploma")).toBeHidden();
  await expect(page.locator("#exam-again")).toBeVisible();
  await page.screenshot({ path: "test-results/exam-paused-result.png", fullPage: true, animations: "disabled" });
  await page.goto("/diploma/");
  await expect(page.getByRole("heading", { name: "Nog geen diploma" })).toBeVisible();
  await expect(page.locator(".diploma")).toHaveCount(0);
  await page.goto("/");
  await expect(page.locator(".exam-entry")).toHaveAttribute("data-exam-status", "available");
});

test("eindopdracht: niet ontgrendeld voor gast en account zonder afgeronde route", async ({
  page,
}) => {
  await page.goto("/eindopdracht/");
  await expect(page.getByRole("heading", { name: "Alleen met een account" })).toBeVisible();
  await expect(page.locator("#exercise")).toHaveCount(0);
  await login(page, "e2e-exam-locked@example.com");
  await page.goto("/");
  await expect(page.locator(".exam-entry")).toContainText("Nog 136 opdrachten te gaan");
  await expect(page.locator(".exam-entry").getByRole("link", { name: /Start de eindopdracht/ })).toHaveCount(0);
  await page.goto("/eindopdracht/");
  await expect(page.getByRole("heading", { name: "Nog niet beschikbaar" })).toBeVisible();
  await page.goto("/oefening/eind-1/");
  await expect(page.getByRole("heading", { name: "Nog niet beschikbaar" })).toBeVisible();
  await expect(page.locator("#exercise")).toHaveCount(0);
  await page.screenshot({ path: "test-results/exam-locked.png", fullPage: true, animations: "disabled" });
});

test("eindopdracht en diploma lopen niet over op smal scherm", async ({ page }) => {
  await page.setViewportSize({ width: 360, height: 740 });
  await skewClock(page);
  await login(page, "e2e-exam-mobile@example.com");
  await page.goto("/");
  await expectNoOverflow(page);
  await page.goto("/eindopdracht/");
  await expectNoOverflow(page);
  await typeExam(page, { skew: 10000 });
  await expectNoOverflow(page);
  await page.screenshot({ path: "test-results/exam-result-360.png", fullPage: true, animations: "disabled" });
  await page.goto("/diploma/");
  await page.getByLabel("Typ hier je naam voor op het diploma").fill("Gerardus Maximiliaan Johannes van der Geitenberg-Langenaam junior");
  await expectNoOverflow(page);
  await page.screenshot({ path: "test-results/diploma-360.png", fullPage: true, animations: "disabled" });
});
