const { test } = require("node:test");
const assert = require("node:assert/strict");
const { chromium } = require("playwright");

const site = process.env.PRACTICE_SITE || "http://localhost:8000/";
const storageKey = "practice.solved";

test("practice site", async (t) => {
  const browser = await chromium.launch({ channel: "chrome" });
  t.after(() => browser.close());

  async function load(context, titles) {
    const page = await context.newPage();
    page.setDefaultTimeout(5000);
    const problems = titles.map((title) => ({
      title, url: "https://example.org/" + title, platform: "Example",
      focus: "Sorting", in_slides: true,
    }));
    await page.route("**/practice.json", (route) =>
      route.fulfill({ json: { sorting: { easy: problems } } }),
    );
    await page.goto(site);
    await page.waitForSelector("article");
    return page;
  }

  await t.test("search survives a delayed catalog and reload", async () => {
    const context = await browser.newContext();
    const page = await context.newPage();
    page.setDefaultTimeout(5000);
    let release;
    const gate = new Promise((resolve) => { release = resolve; });
    await page.route("**/practice.json", async (route) => {
      await gate;
      await route.continue();
    });
    await page.goto(site, { waitUntil: "domcontentloaded" });
    assert.ok(await page.locator("#copy").isDisabled());
    await page.fill("#search", "Distinct Numbers");
    release();
    await page.waitForSelector("article");
    assert.equal(await page.locator("#search").inputValue(), "Distinct Numbers");
    assert.equal(await page.locator("article").count(), 1);
    assert.equal(await page.locator(".topic").count(), 2);
    await page.reload();
    await page.waitForSelector("article");
    assert.equal(await page.locator("#search").inputValue(), "Distinct Numbers");
    await page.click('button[type="reset"]');
    await page.waitForFunction(() => location.search === "");
    assert.equal(await page.locator("#search").inputValue(), "");
    assert.ok(await page.locator("article").count() > 1);
    await context.close();
  });

  await t.test("different catalog versions preserve each other's progress", async () => {
    const context = await browser.newContext();
    const full = await load(context, ["Alpha", "Beta"]);
    const smaller = await load(context, ["Beta"]);
    await full.locator("article input").first().check();
    await full.getByText("1 / 2 solved").waitFor();
    await smaller.locator("article input").check();
    await smaller.getByText("1 / 1 solved").waitFor();
    await full.getByText("2 / 2 solved").waitFor();
    await full.reload();
    await full.getByText("2 / 2 solved").waitFor();
    await smaller.locator("article input").uncheck();
    await full.getByText("1 / 2 solved").waitFor();
    assert.ok(await full.locator("article input").first().isChecked());
    await context.close();
  });

  await t.test("toolbar actions use the latest search even before debounce", async () => {
    const page = await load(await browser.newContext(), ["Alpha", "Beta"]);
    const calls = await page.evaluate(() => {
      const actions = [];
      window.open = (url) => actions.push(["open", url]);
      Object.defineProperty(navigator, "clipboard", {
        value: { writeText: async (text) => actions.push(["copy", text]) },
      });
      const input = document.querySelector("#search");
      function run(query, action) {
        input.value = query;
        input.dispatchEvent(new Event("input"));
        document.querySelector(action).click();
      }
      for (const action of ["#copy", "#random"]) {
        run("no-such-result", action);
        run("Alpha", action);
        run("Beta", action);
      }
      run("Alpha", "#share");
      return actions;
    });
    const share = calls.pop();
    assert.equal(share[0], "copy");
    assert.equal(new URL(share[1]).searchParams.get("q"), "Alpha");
    assert.deepEqual(calls, [
      ["copy", "https://example.org/Alpha"],
      ["copy", "https://example.org/Beta"],
      ["open", "https://example.org/Alpha"],
      ["open", "https://example.org/Beta"],
    ]);
    await page.context().close();
  });

  await t.test("copy success cannot hide storage failures", async () => {
    const context = await browser.newContext();
    await context.addInitScript((key) => {
      const write = Storage.prototype.setItem;
      Storage.prototype.setItem = function (name, value) {
        if (name === key) throw new Error("Storage unavailable");
        return write.call(this, name, value);
      };
      Object.defineProperty(navigator, "clipboard", {
        value: { writeText: async () => {} },
      });
    }, storageKey);
    const page = await load(context, ["Alpha"]);
    await page.locator("article input").check();
    await page.locator("#storage-warning").waitFor();
    await page.click("#copy");
    await page.getByText("Problem links copied").waitFor();
    await page.locator("#message").waitFor({ state: "hidden" });
    assert.ok(await page.locator("#storage-warning").isVisible());
    assert.ok(await page.locator("article input").isChecked());
    await context.close();
  });
});
