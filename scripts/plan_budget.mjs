/**
 * Same project-budget ranking as scripts/plan_budget.py.
 * The page inlines this file. The parity test imports planVideo.
 * Audio and input match only when the row states them. Missing prices stay missing.
 */

const TIER_RESOLUTIONS = new Set(["Pro tier", "Pro", "Standard"]);
const MISSING_RESOLUTIONS = new Set(["", "—", "-", "–"]);
const USAGE_ASSUMPTION = "Subscription dollars per second assume every credit you pay for is used.";
const ERR_MINUTES = "Finished minutes must be a number, 0 or more. No cost is estimated.";
const ERR_TRIES = "Tries per clip must be a number, 0 or more. No cost is estimated.";
const ERR_MODEL = "That model is not in the VidFare catalog. No cost is estimated.";
const ERR_RESOLUTION = "Resolution is required. VidFare does not rank a project total without one.";
const ERR_AUDIO = "Audio must be with, without, on, or off. VidFare does not guess a price for any other value.";
const ERR_INPUT = "Input must be t2v or i2v. VidFare does not guess a price for any other value.";
const ERR_NONE = "No platform in the VidFare catalog publishes a price for this combination.";
const AUDIO_WORDS = { with: "with", without: "without", on: "with", off: "without" };
const INPUT_WORDS = ["t2v", "i2v"];
const INPUT_LABELS = { t2v: "text-to-video", i2v: "image-to-video" };
const PLATFORMS = {
  Higgsfield: ["Higgsfield"],
  "Higgsfield API": ["Higgsfield API"],
  Krea: ["Krea"],
  Magnific: ["Magnific"],
  Runway: ["Runway", "Runway API"],
  fal: ["fal"],
};

function isNum(value) {
  return typeof value === "number" && Number.isFinite(value);
}

function isNormalized(row) {
  return row.resolution_raw != null && row.variation == null && Array.isArray(row.input);
}

function shownResolution(row) {
  if (isNormalized(row)) return row.resolution || "not listed";
  const res = String(row.resolution ?? "").trim();
  if (MISSING_RESOLUTIONS.has(res) || TIER_RESOLUTIONS.has(res)) return "not listed";
  return res;
}

function shownAudio(row) {
  if (isNormalized(row)) return row.audio || "not stated";
  const stated = row.variation && row.variation.audio;
  if (stated === "with" || stated === "without" || stated === "not stated") return stated;
  if (row.audio === true) return "with";
  if (row.audio === false) return "without";
  return "not stated";
}

function shownInputs(row) {
  if (isNormalized(row)) return row.input;
  const stated = row.variation && row.variation.input;
  if (!Array.isArray(stated)) return [];
  return stated.filter((item) => typeof item === "string");
}

function audioLabel(audio) {
  if (audio === "with") return "with audio";
  if (audio === "without") return "without audio";
  return "not stated";
}

function missingMessage(resolution, audio, inputType) {
  let head = resolution;
  if (audio === "with") head += " with audio";
  else if (audio === "without") head += " without audio";
  if (INPUT_LABELS[inputType]) head += ", " + INPUT_LABELS[inputType];
  return "No published price for " + head;
}

function countText(n) {
  if (Number.isInteger(n)) return String(n);
  return String(n);
}

function triesLabel(tries) {
  const text = Number.isInteger(tries) ? String(tries) : String(tries);
  return text + " tries per clip (your guess)";
}

function currentRow(row, today) {
  if (row.status === "discontinued") return false;
  if (row.discontinued_on && row.discontinued_on < today) return false;
  if (row.promo_until && row.promo_until < today) return false;
  return true;
}

function rankResolution(text) {
  const match = /^(\d+(?:\.\d+)?)(p|k)$/i.exec(text || "");
  if (!match) return null;
  const number = Number(match[1]);
  return match[2].toLowerCase() === "k" ? number * 1000 : number;
}

function shownTier(row, plans) {
  const name = String(row.plan_name || "").trim();
  if (name) return name;
  const pid = row.plan || "";
  if (pid && plans[pid]) {
    const label = String(plans[pid].plan || pid).trim();
    if (label) return label;
  }
  const res = String(row.resolution_raw != null ? row.resolution_raw : (row.resolution || "")).trim();
  if (TIER_RESOLUTIONS.has(res)) return res;
  return "not listed";
}

function normalizeRow(row) {
  const usd = row.usd_per_second;
  if (isNormalized(row)) {
    return {
      id: row.id || "",
      model: row.model || "",
      platform: row.platform || "",
      plan: row.plan || "",
      plan_name: String(row.plan_name || "").trim(),
      kind: row.kind || "",
      status: row.status || "",
      resolution: row.resolution || "not listed",
      resolution_raw: row.resolution_raw || "",
      audio: row.audio || "not stated",
      input: Array.isArray(row.input) ? row.input.slice() : [],
      usd_per_second: isNum(usd) ? usd : null,
      source_url: row.source_url || "",
      checked: row.checked || "",
      note: String(row.note || "").trim(),
      variant: row.variant || "",
      deal_ids: Array.isArray(row.deal_ids) ? row.deal_ids.slice() : [],
    };
  }
  return {
    id: row.id || "",
    model: row.model || "",
    platform: row.platform || "",
    plan: row.plan || "",
    plan_name: String(row.plan_name || "").trim(),
    kind: row.kind || "",
    status: row.status || "",
    resolution: shownResolution(row),
    resolution_raw: String(row.resolution ?? "").trim(),
    audio: shownAudio(row),
    input: shownInputs(row),
    usd_per_second: isNum(usd) ? usd : null,
    source_url: row.source_url || "",
    checked: row.checked || "",
    note: String(row.note || "").trim(),
    variant: row.variant || "",
    deal_ids: Array.isArray(row.deal_ids) ? row.deal_ids.slice() : [],
  };
}

function vendorPlatforms(vendor) {
  if (!vendor) return [];
  return PLATFORMS[vendor] || [vendor];
}

function planNameMatches(name, wanted) {
  const text = name || "";
  return (wanted || []).some((label) => text === label || text.startsWith(label + " ") || text.startsWith(label + "("));
}

function pairs(deal) {
  if (Array.isArray(deal.price_pairs) && deal.price_pairs.length) return deal.price_pairs;
  if (["price_before", "price_after", "full_plan_id", "deal_plan_id"].some((key) => deal[key] != null)) {
    return [{
      full_plan_id: deal.full_plan_id,
      deal_plan_id: deal.deal_plan_id,
    }];
  }
  return [];
}

function pairIds(deal) {
  const ids = new Set(Array.isArray(deal.plan_ids) ? deal.plan_ids : []);
  for (const pair of pairs(deal)) {
    if (pair.full_plan_id) ids.add(pair.full_plan_id);
    if (pair.deal_plan_id) ids.add(pair.deal_plan_id);
  }
  return [...ids].sort();
}

function conditions(deal) {
  return Object.assign({
    new_users_only: false,
    annual_only: false,
    first_months: null,
    max_resolution: null,
    web_only: false,
    code: null,
    standing: false,
  }, deal.conditions || {});
}

function dealView(deal) {
  if (deal && Array.isArray(deal.plan_ids) && deal.conditions && typeof deal.show_on_rows === "boolean" && deal.link_url != null && !deal.price_pairs) {
    return deal;
  }
  return {
    id: deal.id || "",
    vendor: deal.vendor || "",
    type: deal.type || "",
    title: deal.title || deal.id || "",
    models: Array.isArray(deal.models) ? deal.models.slice() : [],
    plans: Array.isArray(deal.plans) ? deal.plans.slice() : [],
    variants: Array.isArray(deal.variants) ? deal.variants.slice() : [],
    plan_ids: pairIds(deal),
    conditions: conditions(deal),
    start: deal.start || "",
    end: deal.end || "",
    ends_at: deal.ends_at || "",
    status: deal.status || "unconfirmed",
    show_on_rows: deal.show_on_rows === false ? false : true,
    link_url: deal.link_url || deal.source_url || "",
  };
}

function dealIsLive(deal, today, nowIso) {
  const status = deal.status || "unconfirmed";
  if (status !== "live") return false;
  if (deal.end && String(deal.end) < String(today)) return false;
  if (deal.ends_at) {
    const end = Date.parse(deal.ends_at);
    const now = nowIso ? Date.parse(nowIso) : Date.now();
    if (Number.isFinite(end) && Number.isFinite(now) && now >= end) return false;
  }
  if (deal.start && String(deal.start) > String(today)) return false;
  return true;
}

function rowMatches(deal, row) {
  if (deal.show_on_rows === false) return false;
  const tagged = row.deal_ids || [];
  if (deal.id && tagged.indexOf(deal.id) >= 0) return true;
  if (vendorPlatforms(deal.vendor).indexOf(row.platform) < 0) return false;
  const models = deal.models || [];
  const variants = deal.variants || [];
  if (deal.type === "unlimited_window" && !models.length && !variants.length) return false;
  if (models.length && models.indexOf(row.model) < 0) return false;
  if (variants.length && variants.indexOf(row.variant) < 0) return false;
  const cap = (deal.conditions || {}).max_resolution;
  if (cap && String(row.resolution_raw || "").toLowerCase() !== String(cap).toLowerCase()) return false;
  const wanted = deal.plans || [];
  const planIds = deal.plan_ids || [];
  const constrained = models.length || wanted.length || planIds.length || variants.length || cap;
  if (!constrained) return false;
  if (wanted.length || planIds.length) {
    if (planIds.indexOf(row.plan) >= 0) return true;
    if (wanted.length && planNameMatches(row.plan_name, wanted)) return true;
    return false;
  }
  return true;
}

function readNumber(value, fallback, error) {
  if (value == null || value === "") return { ok: true, value: fallback };
  const number = typeof value === "number" ? value : Number(String(value).trim());
  if (!Number.isFinite(number) || number < 0) return { ok: false, message: error };
  return { ok: true, value: number };
}

function readAudio(value) {
  if (value == null || value === "") return { ok: true, value: null };
  const key = String(value).trim().toLowerCase();
  if (!AUDIO_WORDS[key]) return { ok: false, message: ERR_AUDIO };
  return { ok: true, value: AUDIO_WORDS[key] };
}

function readInput(value) {
  if (value == null || value === "") return { ok: true, value: null };
  const key = String(value).trim().toLowerCase();
  if (INPUT_WORDS.indexOf(key) < 0) return { ok: false, message: ERR_INPUT };
  return { ok: true, value: key };
}

function assumptionText(row) {
  if (row.kind === "plan") {
    const kind = row.status === "estimate" ? "Estimated from credit plan. " : "From credit plan. ";
    return kind + "Assumes every credit you pay for is used.";
  }
  if (row.status === "estimate") {
    const note = String(row.note || "").trim();
    if (note) return "Estimated rate. " + note;
    return "Estimated rate. The vendor marks this rate as approximate.";
  }
  return "";
}

function fail(message) {
  return { ok: false, message, rows: [] };
}

export function planVideo(catalog, query) {
  const rows = (catalog && catalog.rows) || [];
  const plans = (catalog && catalog.plans) || {};
  const models = (catalog && catalog.models) || {};
  const today = (catalog && catalog.today) || "";
  const now = catalog && catalog.now ? catalog.now : null;
  const deals = ((catalog && catalog.deals) || []).map(dealView);
  const asked = query || {};
  const minutes = readNumber(asked.finished_minutes != null ? asked.finished_minutes : asked.minutes, 3, ERR_MINUTES);
  if (!minutes.ok) return fail(minutes.message);
  const tries = readNumber(asked.tries != null ? asked.tries : asked.retries, 3, ERR_TRIES);
  if (!tries.ok) return fail(tries.message);
  const model = String(asked.model == null ? "" : asked.model).trim();
  if (!model || !models[model]) return fail(ERR_MODEL);
  if (asked.resolution == null || String(asked.resolution).trim() === "") return fail(ERR_RESOLUTION);
  const resolution = String(asked.resolution).trim();
  const audio = readAudio(asked.audio);
  if (!audio.ok) return fail(audio.message);
  const input = readInput(asked.input);
  if (!input.ok) return fail(input.message);

  const groups = new Map();
  const order = [];
  for (const row of rows) {
    if (row.model !== model || !currentRow(row, today)) continue;
    if (!isNum(row.usd_per_second) && !(row.resolution_raw != null && isNum(row.usd_per_second))) continue;
    if (!isNum(row.usd_per_second)) continue;
    const item = normalizeRow(row);
    if (!isNum(item.usd_per_second)) continue;
    const key = item.platform + "\0" + item.plan;
    if (!groups.has(key)) {
      groups.set(key, []);
      order.push(key);
    }
    groups.get(key).push(item);
  }

  const billed = minutes.value * 60 * tries.value;
  const sentence = missingMessage(resolution, audio.value, input.value);
  const priced = [];
  const missing = [];
  for (const key of order) {
    const group = groups.get(key);
    const hits = group.filter((item) => item.resolution === resolution
      && (audio.value == null || item.audio === audio.value)
      && (input.value == null || item.input.indexOf(input.value) >= 0));
    const sample = group.slice().sort((a, b) => a.id < b.id ? -1 : a.id > b.id ? 1 : 0)[0];
    const platform = sample.platform;
    const planId = sample.plan;
    if (hits.length) {
      const best = hits.slice().sort((a, b) => a.usd_per_second - b.usd_per_second || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0))[0];
      const linked = deals.filter((deal) => dealIsLive(deal, today, now) && rowMatches(deal, best))
        .sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
      priced.push({
        priced: true,
        platform,
        plan: planId,
        tier: shownTier(best, plans),
        resolution: best.resolution,
        audio: best.audio,
        audio_label: audioLabel(best.audio),
        input: best.input.slice(),
        variant: best.variant,
        usd_per_second: best.usd_per_second,
        total_usd: best.usd_per_second * billed,
        row_id: best.id,
        source_url: best.source_url,
        checked: best.checked,
        assumption: assumptionText(best),
        kind: best.kind,
        message: "",
        deals: linked.map((deal) => ({
          id: deal.id || "",
          title: deal.title || deal.id || "",
          url: deal.link_url || "",
          ends_at: deal.ends_at || "",
          end: deal.end || "",
        })),
      });
    } else {
      let tier = "not listed";
      if (planId && plans[planId] && String(plans[planId].plan || "").trim()) tier = String(plans[planId].plan).trim();
      else if (sample.plan_name) tier = sample.plan_name;
      missing.push({
        priced: false,
        platform,
        plan: planId,
        tier,
        resolution,
        audio: audio.value || "not stated",
        audio_label: audioLabel(audio.value),
        input: input.value ? [input.value] : [],
        variant: "",
        usd_per_second: null,
        total_usd: null,
        row_id: null,
        source_url: sample.source_url,
        checked: "",
        assumption: "",
        kind: sample.kind,
        message: sentence,
        deals: [],
      });
    }
  }
  const textCmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
  priced.sort((a, b) => a.total_usd - b.total_usd || textCmp(a.platform.toLowerCase(), b.platform.toLowerCase()) || textCmp(a.plan, b.plan) || textCmp(a.row_id, b.row_id));
  missing.sort((a, b) => textCmp(a.platform.toLowerCase(), b.platform.toLowerCase()) || textCmp(a.plan, b.plan));
  const out = priced.concat(missing);
  return {
    ok: true,
    model,
    model_name: (models[model] && models[model].name) || model,
    finished_minutes: minutes.value,
    tries: tries.value,
    tries_label: triesLabel(tries.value),
    billed_seconds: billed,
    resolution,
    audio: audio.value,
    input: input.value,
    usage_assumption: USAGE_ASSUMPTION,
    rows: out,
    priced_count: priced.length,
    message: priced.length ? "" : ERR_NONE,
  };
}

export function bestCombo(catalog, model, fixed) {
  const opts = controlsFor(catalog, model);
  const lockRes = fixed && fixed.resolution != null && fixed.resolution !== "";
  const lockAudio = fixed && Object.prototype.hasOwnProperty.call(fixed, "audio");
  const lockInput = fixed && Object.prototype.hasOwnProperty.call(fixed, "input");
  const resolutions = lockRes ? [fixed.resolution] : opts.resolution;
  const audios = lockAudio ? [fixed.audio] : (opts.audio.length ? opts.audio : [null]);
  const inputs = lockInput ? [fixed.input] : (opts.input.length ? opts.input : [null]);
  let best = null;
  let bestRank = null;
  resolutions.forEach((resolution, ri) => {
    audios.forEach((audio, ai) => {
      inputs.forEach((input, ii) => {
        const result = planVideo(catalog, {
          model,
          resolution,
          audio,
          input,
          finished_minutes: 0,
          tries: 0,
        });
        if (!result.ok) return;
        const rank = [-result.priced_count, ri, ai, ii];
        const better = !bestRank || rank[0] < bestRank[0]
          || (rank[0] === bestRank[0] && rank[1] < bestRank[1])
          || (rank[0] === bestRank[0] && rank[1] === bestRank[1] && rank[2] < bestRank[2])
          || (rank[0] === bestRank[0] && rank[1] === bestRank[1] && rank[2] === bestRank[2] && rank[3] < bestRank[3]);
        if (better) {
          bestRank = rank;
          best = { resolution, audio, input, priced_count: result.priced_count };
        }
      });
    });
  });
  return best;
}

export function controlsFor(catalog, model) {
  const rows = (catalog && catalog.rows) || [];
  const today = (catalog && catalog.today) || "";
  const audio = new Set();
  const inputs = new Set();
  const resolutions = [];
  const seen = new Set();
  for (const row of rows) {
    if (row.model !== model || !currentRow(row, today) || !isNum(row.usd_per_second)) continue;
    const heard = shownAudio(row);
    if (heard === "with" || heard === "without") audio.add(heard);
    for (const item of shownInputs(row)) {
      if (INPUT_WORDS.indexOf(item) >= 0) inputs.add(item);
    }
    const res = shownResolution(row);
    if (!seen.has(res)) {
      seen.add(res);
      resolutions.push(res);
    }
  }
  resolutions.sort((a, b) => {
    const ra = rankResolution(a);
    const rb = rankResolution(b);
    if (ra != null && rb != null && ra !== rb) return ra - rb;
    if (ra != null && rb == null) return -1;
    if (rb != null && ra == null) return 1;
    return a < b ? -1 : a > b ? 1 : 0;
  });
  return {
    audio: ["with", "without"].filter((item) => audio.has(item)),
    input: INPUT_WORDS.filter((item) => inputs.has(item)),
    resolution: resolutions,
  };
}

function resolutionIs1080(text) {
  return rankResolution(text) === 1080;
}

function cheapestPriced(rows) {
  let cheapest = null;
  for (const row of rows) {
    if (!row.priced) continue;
    if (!cheapest) {
      cheapest = row;
      continue;
    }
    const id = String(row.row_id || "");
    const bestId = String(cheapest.row_id || "");
    if (row.total_usd < cheapest.total_usd || (row.total_usd === cheapest.total_usd && id < bestId)) cheapest = row;
  }
  return cheapest;
}

function comboSort(a, b) {
  const audioOrder = { without: 1, with: 2 };
  const inputOrder = { i2v: 1, t2v: 2 };
  const rank = (item) => [
    -item.priced_count,
    item.cheapest_total,
    item.model,
    rankResolution(item.resolution) || 0,
    item.audio == null ? 0 : (audioOrder[item.audio] ?? 9),
    item.input == null ? 0 : (inputOrder[item.input] ?? 9),
  ];
  const left = rank(a);
  const right = rank(b);
  for (let i = 0; i < left.length; i++) {
    if (left[i] < right[i]) return -1;
    if (left[i] > right[i]) return 1;
  }
  return 0;
}

export function budgetCandidates(catalog, fixed) {
  const models = (catalog && catalog.models) || {};
  const slugs = fixed && fixed.model ? [fixed.model] : Object.keys(models);
  const lockAudio = !!(fixed && Object.prototype.hasOwnProperty.call(fixed, "audio"));
  const lockInput = !!(fixed && Object.prototype.hasOwnProperty.call(fixed, "input"));
  const found = [];
  for (const slug of slugs) {
    if (!models[slug]) continue;
    const options = controlsFor(catalog, slug);
    const resolutions = options.resolution.filter(resolutionIs1080);
    const audios = lockAudio ? [fixed.audio ?? null] : [null].concat(options.audio);
    const inputs = lockInput ? [fixed.input ?? null] : [null].concat(options.input);
    for (const resolution of resolutions) {
      for (const audio of audios) {
        for (const input of inputs) {
          const result = planVideo(catalog, {
            model: slug,
            resolution,
            audio,
            input,
            finished_minutes: 3,
            tries: 3,
          });
          if (!result.ok) continue;
          const cheapest = cheapestPriced(result.rows || []);
          if (!cheapest) continue;
          const pricedCount = (result.rows || []).filter((row) => row.priced).length;
          found.push({
            model: slug,
            model_name: (models[slug] && models[slug].name) || slug,
            resolution,
            audio,
            input,
            priced_count: pricedCount,
            cheapest_total: cheapest.total_usd,
            cheapest_platform: cheapest.platform,
            cheapest_row_id: cheapest.row_id,
          });
        }
      }
    }
  }
  found.sort(comboSort);
  return found;
}

export function defaultModelQuery(catalog) {
  const ranked = budgetCandidates(catalog);
  if (!ranked.length) return null;
  const top = ranked[0];
  return {
    finished_minutes: 3,
    tries: 3,
    model: top.model,
    resolution: top.resolution,
    audio: top.audio,
    input: top.input,
    priced_count: top.priced_count,
    cheapest_total: top.cheapest_total,
  };
}

export { audioLabel, missingMessage, triesLabel, USAGE_ASSUMPTION };
