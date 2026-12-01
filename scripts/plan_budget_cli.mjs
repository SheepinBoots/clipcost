import { readFileSync } from "node:fs";
import { bestCombo, defaultModelQuery, planVideo } from "./plan_budget.mjs";

const input = JSON.parse(readFileSync(0, "utf8"));
const catalog = {
  rows: input.rows,
  plans: input.plans,
  models: input.models,
  deals: input.deals,
  today: input.today,
  now: input.now,
};
const out = (input.cases || []).map((query) => planVideo(catalog, query));
if (input.combos) {
  const combos = {};
  for (const model of input.combos) combos[model] = bestCombo(catalog, model);
  process.stdout.write(JSON.stringify({ results: out, combos, opening: defaultModelQuery(catalog) }));
} else {
  process.stdout.write(JSON.stringify(out));
}
