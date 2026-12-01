/**
 * Same project-budget ranking as scripts/plan_budget.py and scripts/plan_budget.mjs.
 * Audio and input match only when the row states them. Missing prices stay missing.
 */

const TIER_RESOLUTIONS = new Set(["Pro tier", "Pro", "Standard"]);
const MISSING_RESOLUTIONS = new Set(["", "—", "-", "–"]);
export const USAGE_ASSUMPTION = "Subscription dollars per second assume every credit you pay for is used.";
export const ERR_MINUTES = "Finished minutes must be a number, 0 or more. No cost is estimated.";
export const ERR_TRIES = "Tries per clip must be a number, 0 or more. No cost is estimated.";
export const ERR_MODEL = "That model is not in the VidFare catalog. No cost is estimated.";
export const ERR_RESOLUTION = "Resolution is required. VidFare does not rank a project total without one.";
export const ERR_AUDIO = "Audio must be with, without, on, or off. VidFare does not guess a price for any other value.";
export const ERR_INPUT = "Input must be t2v or i2v. VidFare does not guess a price for any other value.";
export const ERR_NONE = "No platform in the VidFare catalog publishes a price for this combination.";

const AUDIO_WORDS: Record<string, string> = { with: "with", without: "without", on: "with", off: "without" };
const INPUT_WORDS = ["t2v", "i2v"];
const INPUT_LABELS: Record<string, string> = { t2v: "text-to-video", i2v: "image-to-video" };
const PLATFORMS: Record<string, string[]> = {
  Higgsfield: ["Higgsfield"],
  "Higgsfield API": ["Higgsfield API"],
  Krea: ["Krea"],
  Magnific: ["Magnific"],
  Runway: ["Runway", "Runway API"],
  fal: ["fal"],
};

type Dict = Record<string, unknown>;

export type PlanQuery = {
  finished_minutes?: unknown;
  minutes?: unknown;
  tries?: unknown;
  retries?: unknown;
  model?: unknown;
  resolution?: unknown;
  audio?: unknown;
  input?: unknown;
};

export type PlanCatalog = {
  rows?: Dict[];
  plans?: Record<string, { plan?: string }>;
  models?: Record<string, { name?: string }>;
  deals?: Dict[];
  today: string;
  now?: string | null;
};

function isNum(value: unknown): value is number {
  return typeof value === "number" && Number.isFinite(value);
}

function str(value: unknown): string {
  return value == null ? "" : String(value);
}

function shownResolution(row: Dict): string {
  const res = str(row.resolution).trim();
  if (MISSING_RESOLUTIONS.has(res) || TIER_RESOLUTIONS.has(res)) return "not listed";
  return res;
}

function variation(row: Dict): Dict {
  return (row.variation && typeof row.variation === "object") ? row.variation as Dict : {};
}

function shownAudio(row: Dict): string {
  const stated = variation(row).audio;
  if (stated === "with" || stated === "without" || stated === "not stated") return stated;
  if (row.audio === true) return "with";
  if (row.audio === false) return "without";
  return "not stated";
}

function shownInputs(row: Dict): string[] {
  const stated = variation(row).input;
  if (!Array.isArray(stated)) return [];
  return stated.filter((item): item is string => typeof item === "string");
}

function audioLabel(audio: string | null): string {
  if (audio === "with") return "with audio";
  if (audio === "without") return "without audio";
  return "not stated";
}

function missingMessage(resolution: string, audio: string | null, inputType: string | null): string {
  let head = resolution;
  if (audio === "with") head += " with audio";
  else if (audio === "without") head += " without audio";
  if (inputType && INPUT_LABELS[inputType]) head += ", " + INPUT_LABELS[inputType];
  return "No published price for " + head;
}

function triesLabel(tries: number): string {
  const text = Number.isInteger(tries) ? String(tries) : String(tries);
  return text + " tries per clip (your guess)";
}

function currentRow(row: Dict, today: string): boolean {
  if (row.status === "discontinued") return false;
  if (typeof row.discontinued_on === "string" && row.discontinued_on < today) return false;
  if (typeof row.promo_until === "string" && row.promo_until < today) return false;
  return true;
}

function shownTier(row: Dict, plans: Record<string, { plan?: string }>): string {
  const name = str(row.plan_name).trim();
  if (name) return name;
  const pid = str(row.plan);
  if (pid && plans[pid]) {
    const label = str(plans[pid].plan || pid).trim();
    if (label) return label;
  }
  const res = str(row.resolution_raw != null ? row.resolution_raw : row.resolution).trim();
  if (TIER_RESOLUTIONS.has(res)) return res;
  return "not listed";
}

function normalizeRow(row: Dict): Dict {
  const usd = row.usd_per_second;
  return {
    id: str(row.id),
    model: str(row.model),
    platform: str(row.platform),
    plan: str(row.plan),
    plan_name: str(row.plan_name).trim(),
    kind: str(row.kind),
    status: str(row.status),
    resolution: shownResolution(row),
    resolution_raw: str(row.resolution).trim(),
    audio: shownAudio(row),
    input: shownInputs(row),
    usd_per_second: isNum(usd) ? usd : null,
    source_url: str(row.source_url),
    checked: str(row.checked),
    note: str(row.note).trim(),
    variant: str(row.variant),
    deal_ids: Array.isArray(row.deal_ids) ? row.deal_ids.filter((item): item is string => typeof item === "string") : [],
  };
}

function vendorPlatforms(vendor: string): string[] {
  if (!vendor) return [];
  return PLATFORMS[vendor] || [vendor];
}

function planNameMatches(name: string, wanted: string[]): boolean {
  return wanted.some((label) => name === label || name.startsWith(label + " ") || name.startsWith(label + "("));
}

function pairs(deal: Dict): Dict[] {
  if (Array.isArray(deal.price_pairs) && deal.price_pairs.length) return deal.price_pairs as Dict[];
  if (["price_before", "price_after", "full_plan_id", "deal_plan_id"].some((key) => deal[key] != null)) {
    return [{ full_plan_id: deal.full_plan_id, deal_plan_id: deal.deal_plan_id }];
  }
  return [];
}

function pairIds(deal: Dict): string[] {
  const ids = new Set<string>(Array.isArray(deal.plan_ids) ? deal.plan_ids.filter((item): item is string => typeof item === "string") : []);
  for (const pair of pairs(deal)) {
    if (typeof pair.full_plan_id === "string" && pair.full_plan_id) ids.add(pair.full_plan_id);
    if (typeof pair.deal_plan_id === "string" && pair.deal_plan_id) ids.add(pair.deal_plan_id);
  }
  return [...ids].sort();
}

function conditions(deal: Dict): Dict {
  const base: Dict = {
    new_users_only: false,
    annual_only: false,
    first_months: null,
    max_resolution: null,
    web_only: false,
    code: null,
    standing: false,
  };
  const extra = (deal.conditions && typeof deal.conditions === "object") ? deal.conditions as Dict : {};
  return Object.assign(base, extra);
}

function asList(value: unknown): string[] {
  if (!Array.isArray(value)) return [];
  return value.filter((item): item is string => typeof item === "string");
}

function dealView(deal: Dict): Dict {
  return {
    id: str(deal.id),
    vendor: str(deal.vendor),
    type: str(deal.type),
    title: str(deal.title || deal.id),
    models: asList(deal.models),
    plans: asList(deal.plans),
    variants: asList(deal.variants),
    plan_ids: pairIds(deal),
    conditions: conditions(deal),
    start: str(deal.start),
    end: str(deal.end),
    ends_at: str(deal.ends_at),
    status: str(deal.status || "unconfirmed"),
    show_on_rows: deal.show_on_rows === false ? false : true,
    link_url: str(deal.link_url || deal.source_url),
  };
}

function dealIsLive(deal: Dict, today: string, nowIso: string | null): boolean {
  const status = str(deal.status || "unconfirmed");
  if (status !== "live") return false;
  if (deal.end && str(deal.end) < String(today)) return false;
  if (deal.ends_at) {
    const end = Date.parse(str(deal.ends_at));
    const now = nowIso ? Date.parse(nowIso) : Date.now();
    if (Number.isFinite(end) && Number.isFinite(now) && now >= end) return false;
  }
  if (deal.start && str(deal.start) > String(today)) return false;
  return true;
}

function rowMatches(deal: Dict, row: Dict): boolean {
  if (deal.show_on_rows === false) return false;
  const tagged = asList(row.deal_ids);
  if (deal.id && tagged.indexOf(str(deal.id)) >= 0) return true;
  if (vendorPlatforms(str(deal.vendor)).indexOf(str(row.platform)) < 0) return false;
  const models = asList(deal.models);
  const variants = asList(deal.variants);
  if (deal.type === "unlimited_window" && !models.length && !variants.length) return false;
  if (models.length && models.indexOf(str(row.model)) < 0) return false;
  if (variants.length && variants.indexOf(str(row.variant)) < 0) return false;
  const cond = (deal.conditions && typeof deal.conditions === "object") ? deal.conditions as Dict : {};
  const cap = cond.max_resolution;
  if (cap && str(row.resolution_raw).toLowerCase() !== str(cap).toLowerCase()) return false;
  const wanted = asList(deal.plans);
  const planIds = asList(deal.plan_ids);
  const constrained = models.length || wanted.length || planIds.length || variants.length || cap;
  if (!constrained) return false;
  if (wanted.length || planIds.length) {
    if (planIds.indexOf(str(row.plan)) >= 0) return true;
    if (wanted.length && planNameMatches(str(row.plan_name), wanted)) return true;
    return false;
  }
  return true;
}

function readNumber(value: unknown, fallback: number, error: string): { ok: true; value: number } | { ok: false; message: string } {
  if (value == null || value === "") return { ok: true, value: fallback };
  const number = typeof value === "number" ? value : Number(str(value).trim());
  if (!Number.isFinite(number) || number < 0) return { ok: false, message: error };
  return { ok: true, value: number };
}

function readAudio(value: unknown): { ok: true; value: string | null } | { ok: false; message: string } {
  if (value == null || value === "") return { ok: true, value: null };
  const key = str(value).trim().toLowerCase();
  if (!AUDIO_WORDS[key]) return { ok: false, message: ERR_AUDIO };
  return { ok: true, value: AUDIO_WORDS[key] };
}

function readInput(value: unknown): { ok: true; value: string | null } | { ok: false; message: string } {
  if (value == null || value === "") return { ok: true, value: null };
  const key = str(value).trim().toLowerCase();
  if (INPUT_WORDS.indexOf(key) < 0) return { ok: false, message: ERR_INPUT };
  return { ok: true, value: key };
}

function assumptionText(row: Dict): string {
  if (row.kind === "plan") {
    const kind = row.status === "estimate" ? "Estimated from credit plan. " : "From credit plan. ";
    return kind + "Assumes every credit you pay for is used.";
  }
  if (row.status === "estimate") {
    const note = str(row.note).trim();
    if (note) return "Estimated rate. " + note;
    return "Estimated rate. The vendor marks this rate as approximate.";
  }
  return "";
}

function fail(message: string) {
  return { ok: false as const, message, rows: [] as Dict[] };
}

export function planVideo(catalog: PlanCatalog, query: PlanQuery) {
  const rows = catalog.rows || [];
  const plans = catalog.plans || {};
  const models = catalog.models || {};
  const today = catalog.today || "";
  const now = catalog.now || null;
  const deals = (catalog.deals || []).map(dealView);
  const minutes = readNumber(query.finished_minutes != null ? query.finished_minutes : query.minutes, 3, ERR_MINUTES);
  if (!minutes.ok) return fail(minutes.message);
  const tries = readNumber(query.tries != null ? query.tries : query.retries, 3, ERR_TRIES);
  if (!tries.ok) return fail(tries.message);
  const model = str(query.model).trim();
  if (!model || !models[model]) return fail(ERR_MODEL);
  if (query.resolution == null || str(query.resolution).trim() === "") return fail(ERR_RESOLUTION);
  const resolution = str(query.resolution).trim();
  const audio = readAudio(query.audio);
  if (!audio.ok) return fail(audio.message);
  const input = readInput(query.input);
  if (!input.ok) return fail(input.message);

  const groups = new Map<string, Dict[]>();
  const order: string[] = [];
  for (const row of rows) {
    if (row.model !== model || !currentRow(row, today) || !isNum(row.usd_per_second)) continue;
    const item = normalizeRow(row);
    if (!isNum(item.usd_per_second)) continue;
    const key = str(item.platform) + "\0" + str(item.plan);
    if (!groups.has(key)) {
      groups.set(key, []);
      order.push(key);
    }
    groups.get(key)!.push(item);
  }

  const billed = minutes.value * 60 * tries.value;
  const sentence = missingMessage(resolution, audio.value, input.value);
  const priced: Dict[] = [];
  const missing: Dict[] = [];
  const textCmp = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);
  for (const key of order) {
    const group = groups.get(key)!;
    const hits = group.filter((item) => item.resolution === resolution
      && (audio.value == null || item.audio === audio.value)
      && (input.value == null || (item.input as string[]).indexOf(input.value) >= 0));
    const sample = group.slice().sort((a, b) => textCmp(str(a.id), str(b.id)))[0];
    const platform = str(sample.platform);
    const planId = str(sample.plan);
    if (hits.length) {
      const best = hits.slice().sort((a, b) => (a.usd_per_second as number) - (b.usd_per_second as number) || textCmp(str(a.id), str(b.id)))[0];
      const linked = deals.filter((deal) => dealIsLive(deal, today, now) && rowMatches(deal, best))
        .sort((a, b) => textCmp(str(a.id), str(b.id)));
      priced.push({
        priced: true,
        platform,
        plan: planId,
        tier: shownTier(best, plans),
        resolution: best.resolution,
        audio: best.audio,
        audio_label: audioLabel(str(best.audio)),
        input: (best.input as string[]).slice(),
        variant: best.variant,
        usd_per_second: best.usd_per_second,
        total_usd: (best.usd_per_second as number) * billed,
        row_id: best.id,
        source_url: best.source_url,
        checked: best.checked,
        assumption: assumptionText(best),
        kind: best.kind,
        message: "",
        deals: linked.map((deal) => ({
          id: str(deal.id),
          title: str(deal.title || deal.id),
          url: str(deal.link_url),
          ends_at: str(deal.ends_at),
          end: str(deal.end),
        })),
      });
    } else {
      let tier = "not listed";
      if (planId && plans[planId] && str(plans[planId].plan).trim()) tier = str(plans[planId].plan).trim();
      else if (sample.plan_name) tier = str(sample.plan_name);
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
  priced.sort((a, b) => (a.total_usd as number) - (b.total_usd as number) || textCmp(str(a.platform).toLowerCase(), str(b.platform).toLowerCase()) || textCmp(str(a.plan), str(b.plan)) || textCmp(str(a.row_id), str(b.row_id)));
  missing.sort((a, b) => textCmp(str(a.platform).toLowerCase(), str(b.platform).toLowerCase()) || textCmp(str(a.plan), str(b.plan)));
  const out = priced.concat(missing);
  return {
    ok: true as const,
    model,
    model_name: models[model]?.name || model,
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

function rankResolution(text: string): number | null {
  const match = /^(\d+(?:\.\d+)?)(p|k)$/i.exec(text || "");
  if (!match) return null;
  const number = Number(match[1]);
  return match[2].toLowerCase() === "k" ? number * 1000 : number;
}

export function controlsFor(catalog: PlanCatalog, model: string) {
  const rows = catalog.rows || [];
  const today = catalog.today || "";
  const audio = new Set<string>();
  const inputs = new Set<string>();
  const resolutions: string[] = [];
  const seen = new Set<string>();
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

export function bestCombo(
  catalog: PlanCatalog,
  model: string,
  fixed: { resolution?: string | null; audio?: string | null; input?: string | null } = {},
): { resolution: string; audio: string | null; input: string | null; priced_count: number } | null {
  const opts = controlsFor(catalog, model);
  const lockRes = fixed.resolution != null && fixed.resolution !== "";
  const lockAudio = Object.prototype.hasOwnProperty.call(fixed, "audio");
  const lockInput = Object.prototype.hasOwnProperty.call(fixed, "input");
  const resolutions = lockRes ? [fixed.resolution as string] : opts.resolution;
  const audios = lockAudio ? [fixed.audio ?? null] : (opts.audio.length ? opts.audio : [null]);
  const inputs = lockInput ? [fixed.input ?? null] : (opts.input.length ? opts.input : [null]);
  let best: { resolution: string; audio: string | null; input: string | null; priced_count: number } | null = null;
  let bestRank: number[] | null = null;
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

export type BudgetCandidate = {
  model: string;
  model_name: string;
  resolution: string;
  audio: string | null;
  input: string | null;
  priced_count: number;
  cheapest_total: number;
  cheapest_platform: string;
  cheapest_row_id: string | null;
};

function resolutionIs1080(text: string): boolean {
  return rankResolution(text) === 1080;
}

function cheapestPriced(rows: Dict[]): Dict | null {
  let cheapest: Dict | null = null;
  for (const row of rows) {
    if (row.priced !== true || typeof row.total_usd !== "number") continue;
    if (!cheapest || typeof cheapest.total_usd !== "number") {
      cheapest = row;
      continue;
    }
    const id = String(row.row_id || "");
    const bestId = String(cheapest.row_id || "");
    if (row.total_usd < cheapest.total_usd || (row.total_usd === cheapest.total_usd && id < bestId)) cheapest = row;
  }
  return cheapest;
}

function comboSort(a: BudgetCandidate, b: BudgetCandidate): number {
  const audioOrder: Record<string, number> = { without: 1, with: 2 };
  const inputOrder: Record<string, number> = { i2v: 1, t2v: 2 };
  const rank = (item: BudgetCandidate): Array<number | string> => [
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

export function budgetCandidates(
  catalog: PlanCatalog,
  fixed: { model?: string; audio?: string | null; input?: string | null } = {},
): BudgetCandidate[] {
  const models = catalog.models || {};
  const slugs = fixed.model ? [fixed.model] : Object.keys(models);
  const lockAudio = Object.prototype.hasOwnProperty.call(fixed, "audio");
  const lockInput = Object.prototype.hasOwnProperty.call(fixed, "input");
  const found: BudgetCandidate[] = [];
  for (const slug of slugs) {
    if (!models[slug]) continue;
    const options = controlsFor(catalog, slug);
    const resolutions = options.resolution.filter(resolutionIs1080);
    const audios = lockAudio ? [fixed.audio ?? null] : [null, ...options.audio];
    const inputs = lockInput ? [fixed.input ?? null] : [null, ...options.input];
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
          if (!cheapest || typeof cheapest.total_usd !== "number") continue;
          found.push({
            model: slug,
            model_name: models[slug]?.name || slug,
            resolution,
            audio,
            input,
            priced_count: (result.rows || []).filter((row) => row.priced === true).length,
            cheapest_total: cheapest.total_usd,
            cheapest_platform: str(cheapest.platform),
            cheapest_row_id: cheapest.row_id == null ? null : str(cheapest.row_id),
          });
        }
      }
    }
  }
  found.sort(comboSort);
  return found;
}

export function defaultModelQuery(catalog: PlanCatalog) {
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

