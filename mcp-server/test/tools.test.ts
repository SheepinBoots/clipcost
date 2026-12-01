import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import test from "node:test";
import { fileURLToPath } from "node:url";
import { UTM, withUtm } from "../src/links.ts";
import { runTool, type Catalog } from "../src/tools.ts";

const here = dirname(fileURLToPath(import.meta.url));
const prices = JSON.parse(readFileSync(join(here, "fixtures", "prices.json"), "utf8"));
const deals = JSON.parse(readFileSync(join(here, "fixtures", "deals.json"), "utf8"));

function catalog(over: Partial<Catalog> = {}): Catalog {
  return {
    prices,
    deals,
    today: "2026-11-05",
    fromCache: false,
    pricesUrl: "https://vidfare.com/data/prices.json",
    dealsUrl: "https://vidfare.com/deals.json",
    ...over,
  };
}

function vidfareUrls(value: unknown, found: string[] = []): string[] {
  if (typeof value === "string" && /^https?:\/\/(?:www\.)?vidfare\.com\//i.test(value)) found.push(value);
  else if (Array.isArray(value)) value.forEach((item) => vidfareUrls(item, found));
  else if (value && typeof value === "object") Object.values(value).forEach((item) => vidfareUrls(item, found));
  return found;
}

test("list_models returns the nine catalog models and a citation", () => {
  const result = runTool("list_models", {}, catalog());
  const models = result.data.models as Array<{ name: string; slug: string; cheapest_usd_per_second: number }>;
  assert.equal(models.length, 9);
  assert.deepEqual(models.map((model) => model.name), [
    "Wan 3.0 Prime",
    "Wan 3.0",
    "Kling 3.0",
    "Seedance 2.5",
    "Veo 3.1",
    "Gemini Omni Flash 1.1",
    "MiniMax Hailuo / H3",
    "Runway Gen-4.x",
    "Grok Imagine Video 1.5",
  ]);
  assert.ok(models.every((model) => typeof model.cheapest_usd_per_second === "number"));
  const citation = result.data.citation as { source_url: string; last_checked: string; page: string };
  assert.equal(citation.last_checked, "2026-11-05");
  assert.match(citation.page, /\/models\//);
  for (const url of vidfareUrls(result.data)) {
    const parsed = new URL(url);
    for (const [key, value] of Object.entries(UTM)) assert.equal(parsed.searchParams.get(key), value);
  }
});

test("get_model_prices filters provider and resolution and does not invent a miss", () => {
  const hit = runTool("get_model_prices", { model: "Kling 3.0", provider: "fal", resolution: "not listed" }, catalog());
  const prices = hit.data.prices as Array<{ platform: string; resolution: string; usd_per_second: number; vendor_source_url: string }>;
  assert.ok(prices.length >= 1);
  assert.ok(prices.every((row) => row.platform === "fal"));
  assert.ok(prices.every((row) => row.resolution === "Pro tier"));
  assert.ok(prices.every((row) => row.vendor_source_url.startsWith("https://fal.ai/")));
  assert.ok(!rowHasUtm(prices[0].vendor_source_url));
  const miss = runTool("get_model_prices", { model: "not-a-model" }, catalog());
  assert.equal(miss.isError, true);
  assert.equal(miss.data.missing, true);
  assert.equal(JSON.stringify(miss.data).includes("usd_per_second"), false);
  const empty = runTool("get_model_prices", { model: "kling-3-0", resolution: "12k" }, catalog());
  assert.equal(empty.data.missing, true);
  assert.deepEqual(empty.data.prices, []);
});

test("estimate_cost keeps calculator query params and adds the campaign", () => {
  const result = runTool("estimate_cost", {
    model: "wan-3-0",
    seconds: 10,
    resolution: "720p",
    provider: "fal",
    audio: "off",
  }, catalog());
  const page = (result.data.citation as { page: string }).page;
  const parsed = new URL(page);
  assert.equal(parsed.searchParams.get("model"), "wan-3-0");
  assert.equal(parsed.searchParams.get("seconds"), "10");
  assert.equal(parsed.searchParams.get("resolution"), "720p");
  assert.equal(parsed.searchParams.get("audio"), "without");
  for (const [key, value] of Object.entries(UTM)) assert.equal(parsed.searchParams.get(key), value);
  const priced = result.data.priced as Array<{ total_usd: number; usd_per_second: number; platform: string }>;
  const fal = priced.find((row) => row.platform === "fal");
  if (!fal) throw new Error("missing fal row");
  assert.equal(fal.usd_per_second, 0.1);
  assert.equal(fal.total_usd, 1);
});

test("withUtm does not drop or duplicate an existing campaign", () => {
  const once = withUtm("https://vidfare.com/calculator/?model=kling-3-0&seconds=10");
  const twice = withUtm(once);
  assert.equal(once, twice);
  const parsed = new URL(twice);
  assert.equal(parsed.searchParams.get("model"), "kling-3-0");
  assert.equal(parsed.searchParams.get("seconds"), "10");
  assert.equal(parsed.searchParams.get("utm_source"), "mcp");
  assert.equal(withUtm("https://fal.ai/pricing"), "https://fal.ai/pricing");
  const hash = new URL(withUtm("https://vidfare.com/deals/#hf-api-wan-60"));
  assert.equal(hash.hash, "#hf-api-wan-60");
  assert.equal(hash.searchParams.get("utm_campaign"), "vidfare_mcp");
});

test("a 10 second request does not price a clip the page only states at 5 seconds", () => {
  const result = runTool("estimate_cost", {
    model: "wan-3-0",
    seconds: 10,
    resolution: "480p",
    plan: "hf-starter",
  }, catalog());
  assert.equal(result.data.missing, true);
  assert.deepEqual(result.data.priced, []);
  const held = JSON.stringify(result.data);
  assert.equal(held.includes("total_usd"), false);
});

test("starter plan 5 second cost matches plan price divided by credits", () => {
  const result = runTool("estimate_cost", {
    model: "wan-3-0",
    seconds: 5,
    resolution: "480p",
    plan: "hf-starter",
    used: 100,
  }, catalog());
  const row = (result.data.priced as Array<{ usd_per_second: number; total_usd: number; clips_per_month: number }>)[0];
  const rate = (19 / 270) * 5 / 5;
  const clip = (19 / 270) * 5;
  assert.ok(Math.abs(row.usd_per_second - rate) < 1e-12);
  assert.ok(Math.abs(row.total_usd - clip) < 1e-12);
  assert.equal(row.clips_per_month, 54);
});

test("using fewer credits raises the clip cost and the share link keeps used", () => {
  const result = runTool("estimate_cost", {
    model: "wan-3-0",
    seconds: 5,
    resolution: "480p",
    plan: "hf-starter",
    used: 50,
  }, catalog());
  const row = (result.data.priced as Array<{ total_usd: number }>)[0];
  const full = (19 / 270) * 5;
  assert.ok(Math.abs(row.total_usd - full / 0.5) < 1e-12);
  const page = new URL((result.data.citation as { page: string }).page);
  assert.equal(page.searchParams.get("used"), "50");
  assert.equal(page.searchParams.get("plan"), "hf-starter");
});

test("cheapest_options omits a model with no stated price at that length", () => {
  const result = runTool("cheapest_options", { seconds: 10, resolution: "720p" }, catalog());
  const names = (result.data.by_model as Array<{ model_name: string }>).map((row) => row.model_name);
  assert.ok(names.length >= 1);
  const omitted = result.data.omitted as Array<{ message: string }>;
  assert.ok(omitted.length >= 1);
  assert.match(omitted[0].message, /does not state/);
  const cheapest = result.data.cheapest as { total_usd: number };
  assert.equal(typeof cheapest.total_usd, "number");
});

test("list_deals does not invent an end date", () => {
  const result = runTool("list_deals", { status: "live" }, catalog());
  const deals = result.data.deals as Array<{ end: string | null; end_note?: string; page: string; vendor_source_url: string }>;
  assert.ok(deals.length >= 1);
  for (const deal of deals) {
    if (!deal.end) assert.equal(deal.end_note, "No end date is stated.");
    assert.match(deal.page, /utm_source=mcp/);
    if (deal.vendor_source_url && !deal.vendor_source_url.includes("vidfare.com")) {
      assert.equal(rowHasUtm(deal.vendor_source_url), false);
    }
  }
  const citation = result.data.citation as { source_url: string; page: string };
  assert.match(citation.source_url, /vidfare\.com\/deals\.json/);
  assert.match(citation.page, /\/deals\//);
});

test("the published deals.json shape is read as live, upcoming, and ended", () => {
  const result = runTool("list_deals", { status: "all" }, catalog({
    deals: {
      updated: "2026-11-05",
      deals: [{ id: "live-one", status: "live", title: "A live sale", vendor: "fal", source_url: "https://fal.ai/live", verified_date: "2026-11-01", end: null }],
      upcoming: [{ id: "soon", status: "upcoming", title: "Starts later", vendor: "Krea", source_url: "https://www.krea.ai/pricing", start: "2026-12-01", end: "2026-12-02" }],
      archive: [{ id: "old", status: "ended", title: "Ended sale", vendor: "fal", source_url: "https://fal.ai/old", end: "2026-10-01" }],
      history: [],
    },
  }));
  const ids = (result.data.deals as Array<{ id: string }>).map((deal) => deal.id);
  assert.deepEqual(ids, ["live-one", "soon", "old"]);
});

test("an empty catalog says the data is missing", () => {
  const empty = catalog({ prices: { models: {}, plans: {}, rows: [] }, deals: { deals: [] } });
  const result = runTool("estimate_cost", { model: "wan-3-0", seconds: 10 }, empty);
  assert.equal(result.data.missing, true);
  assert.match(String(result.data.message), /not in the VidFare catalog/);
});

test("plan_video_budget ranks published prices and refuses a missing combo", () => {
  const prices = {
    models: { "kling-3-0": { name: "Kling 3.0" } },
    plans: { "hf-ultra-annual": { plan: "Ultra (annual)" } },
    rows: [
      {
        id: "priced",
        model: "kling-3-0",
        platform: "fal",
        kind: "api",
        resolution: "1080p",
        usd_per_second: 0.2,
        status: "verified",
        source_url: "https://fal.ai/example",
        checked: "2026-12-01",
        variation: { audio: "with", input: ["t2v"] },
      },
      {
        id: "unstated",
        model: "kling-3-0",
        platform: "Higgsfield",
        plan: "hf-ultra-annual",
        plan_name: "Ultra (annual)",
        kind: "plan",
        resolution: "1080p",
        usd_per_second: 0.05,
        status: "verified",
        source_url: "https://higgsfield.ai/pricing",
        checked: "2026-12-01",
        variation: { audio: "not stated", input: "not stated" },
      },
    ],
  };
  const live = catalog({
    today: "2026-12-01",
    prices,
    deals: {
      deals: [{
        id: "live-fal",
        vendor: "fal",
        type: "percent_off",
        title: "Fal deal",
        models: ["kling-3-0"],
        plans: [],
        status: "live",
        end: "2026-12-31",
        ends_at: "2099-01-01T00:00:00Z",
        link_url: "https://fal.ai/deal",
      }],
    },
  });
  const result = runTool("plan_video_budget", {
    model: "Kling 3.0",
    resolution: "1080p",
    audio: "on",
    finished_minutes: 3,
    tries: 3,
  }, live);
  assert.equal(result.isError, undefined);
  assert.equal(result.data.tries_label, "3 tries per clip (your guess)");
  assert.match(String(result.data.usage_assumption), /every credit you pay for is used/);
  const rows = result.data.rows as Array<{
    platform: string;
    priced: boolean;
    total_usd: number | null;
    total_display: string | null;
    message: string;
    tier: string;
    resolution: string;
    audio: string;
    deals: Array<{ id: string; ends_at: string; url: string }>;
  }>;
  assert.equal(rows[0].platform, "fal");
  assert.equal(rows[0].priced, true);
  assert.equal(rows[0].total_usd, 108);
  assert.equal(rows[0].total_display, "$108.00");
  assert.equal(rows[0].resolution, "1080p");
  assert.equal(rows[0].audio, "with");
  assert.equal(rows[0].deals[0].id, "live-fal");
  assert.equal(rows[0].deals[0].ends_at, "2099-01-01T00:00:00Z");
  assert.equal(rows[0].deals[0].url, "https://fal.ai/deal");
  assert.equal(rowHasUtm(rows[0].deals[0].url), false);
  const missing = rows.find((row) => row.platform === "Higgsfield");
  assert.ok(missing);
  assert.equal(missing?.priced, false);
  assert.equal(missing?.total_usd, null);
  assert.equal(missing?.message, "No published price for 1080p with audio, text-to-video");
  assert.equal(missing?.tier, "Ultra (annual)");
  assert.equal(missing?.deals.length, 0);
  assert.equal(JSON.stringify(missing).includes("0.05"), false);

  const expired = catalog({
    today: "2026-12-01",
    prices,
    deals: {
      deals: [{
        id: "old-fal",
        vendor: "fal",
        type: "percent_off",
        title: "Old fal deal",
        models: ["kling-3-0"],
        plans: [],
        status: "live",
        end: "2026-12-31",
        ends_at: "2020-01-01T00:00:00Z",
        link_url: "https://fal.ai/old",
      }],
    },
  });
  const after = runTool("plan_video_budget", { model: "kling-3-0", resolution: "1080p", audio: "with" }, expired);
  const covered = runTool("plan_video_budget", {
    model: "kling-3-0",
    finished_minutes: 1,
    tries: 1,
  }, catalog({
    today: "2026-12-01",
    prices: {
      models: { "kling-3-0": { name: "Kling 3.0" } },
      plans: {},
      rows: [
        { id: "low", model: "kling-3-0", platform: "fal", kind: "api", resolution: "720p", usd_per_second: 0.1, status: "verified", source_url: "https://fal.ai/low", checked: "2026-12-01", variation: { audio: "with", input: ["t2v"] } },
        { id: "hi-a", model: "kling-3-0", platform: "Runway API", kind: "api", resolution: "1080p", usd_per_second: 0.2, status: "verified", source_url: "https://docs.dev.runwayml.com/hi", checked: "2026-12-01", variation: { audio: "with", input: ["t2v"] } },
        { id: "hi-b", model: "kling-3-0", platform: "Kling API", kind: "api", resolution: "1080p", usd_per_second: 0.3, status: "verified", source_url: "https://kling.ai/hi", checked: "2026-12-01", variation: { audio: "with", input: ["t2v"] } },
      ],
    },
    deals: { deals: [] },
  }));
  assert.equal(covered.data.resolution, "1080p");
  assert.equal(covered.data.audio, null);
  assert.equal(covered.data.input, null);
  assert.equal(covered.data.priced_count, 2);
  const opened = runTool("plan_video_budget", { finished_minutes: 3, tries: 3 }, catalog({
    today: "2026-12-01",
    prices: {
      models: {
        "wan-3-0": { name: "Wan 3.0" },
        "kling-3-0": { name: "Kling 3.0" },
      },
      plans: {},
      rows: [
        { id: "wan", model: "wan-3-0", platform: "fal", kind: "api", resolution: "1080p", usd_per_second: 0.2, status: "verified", source_url: "https://fal.ai/wan", checked: "2026-12-01", variation: { audio: "not stated", input: ["t2v"] } },
        { id: "kling-off", model: "kling-3-0", platform: "Kling API", kind: "api", resolution: "1080p", usd_per_second: 0.112, status: "verified", source_url: "https://kling.ai/off", checked: "2026-12-01", variation: { audio: "without", input: "not stated" } },
        { id: "kling-hi", model: "kling-3-0", platform: "fal", kind: "api", resolution: "720p", usd_per_second: 0.05, status: "verified", source_url: "https://fal.ai/kling", checked: "2026-12-01", variation: { audio: "with", input: ["t2v"] } },
      ],
    },
    deals: { deals: [] },
  }));
  assert.equal(opened.data.model, "kling-3-0");
  assert.equal(opened.data.resolution, "1080p");
  assert.equal(opened.data.audio, null);
  assert.equal(opened.data.input, null);
  assert.equal(opened.data.priced_count, 1);
  const named = runTool("plan_video_budget", { model: "wan-3-0" }, catalog({
    today: "2026-12-01",
    prices: {
      models: { "wan-3-0": { name: "Wan 3.0" } },
      plans: {},
      rows: [
        { id: "wan", model: "wan-3-0", platform: "fal", kind: "api", resolution: "1080p", usd_per_second: 0.2, status: "verified", source_url: "https://fal.ai/wan", checked: "2026-12-01", variation: { audio: "not stated", input: ["t2v"] } },
      ],
    },
    deals: { deals: [] },
  }));
  assert.equal(named.data.resolution, "1080p");
  assert.equal(named.data.audio, null);
  assert.equal(named.data.input, null);
  assert.equal(named.data.priced_count, 1);
  const above = runTool("plan_video_budget", { model: "veo-3-1" }, catalog({
    today: "2026-12-01",
    prices: {
      models: { "veo-3-1": { name: "Veo 3.1" } },
      plans: {},
      rows: [
        { id: "four-a", model: "veo-3-1", platform: "Magnific", kind: "plan", resolution: "4K", usd_per_second: 0.1, status: "verified", source_url: "https://magnific.com/a", checked: "2026-12-01", variation: { audio: "with", input: ["t2v"] } },
        { id: "four-b", model: "veo-3-1", platform: "fal", kind: "api", resolution: "4K", usd_per_second: 0.2, status: "verified", source_url: "https://fal.ai/b", checked: "2026-12-01", variation: { audio: "with", input: ["t2v"] } },
        { id: "hd", model: "veo-3-1", platform: "Runway API", kind: "api", resolution: "1080p", usd_per_second: 0.5, status: "verified", source_url: "https://docs.dev.runwayml.com/hd", checked: "2026-12-01", variation: { audio: "with", input: ["t2v"] } },
      ],
    },
    deals: { deals: [] },
  }));
  assert.equal(above.data.resolution, "1080p");
  assert.equal(above.data.priced_count, 1);
  const only4k = runTool("plan_video_budget", { model: "veo-3-1" }, catalog({
    today: "2026-12-01",
    prices: {
      models: { "veo-3-1": { name: "Veo 3.1" } },
      plans: {},
      rows: [
        { id: "four", model: "veo-3-1", platform: "fal", kind: "api", resolution: "4K", usd_per_second: 0.4, status: "verified", source_url: "https://fal.ai/4k", checked: "2026-12-01", variation: { audio: "with", input: ["t2v"] } },
      ],
    },
    deals: { deals: [] },
  }));
  assert.equal(only4k.data.resolution, "4K");
  assert.equal(only4k.data.audio, "with");
  assert.equal(only4k.data.input, "t2v");
  const fal = (after.data.rows as Array<{ platform: string; deals: unknown[] }>).find((row) => row.platform === "fal");
  assert.deepEqual(fal?.deals, []);
});

function rowHasUtm(url: string): boolean {
  return new URL(url).searchParams.has("utm_source");
}
