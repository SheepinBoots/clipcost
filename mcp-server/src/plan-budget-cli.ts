/**
 * stdin: { today, now, rows, plans, models, deals, cases }
 * stdout: array of planVideo results
 * Used by scripts/test_plan_budget.py. Does not deploy the worker.
 */
import { readFileSync } from "node:fs";
import { bestCombo, defaultModelQuery, planVideo, type PlanCatalog, type PlanQuery } from "./plan-budget.ts";

type Input = {
  today: string;
  now?: string | null;
  rows: PlanCatalog["rows"];
  plans: PlanCatalog["plans"];
  models: PlanCatalog["models"];
  deals: PlanCatalog["deals"];
  cases?: PlanQuery[];
  combos?: string[];
};

const input = JSON.parse(readFileSync(0, "utf8")) as Input;
const catalog: PlanCatalog = {
  rows: input.rows,
  plans: input.plans,
  models: input.models,
  deals: input.deals,
  today: input.today,
  now: input.now ?? null,
};
const out = (input.cases || []).map((query) => planVideo(catalog, query));
if (input.combos) {
  const combos: Record<string, ReturnType<typeof bestCombo>> = {};
  for (const model of input.combos) combos[model] = bestCombo(catalog, model);
  process.stdout.write(JSON.stringify({ results: out, combos, opening: defaultModelQuery(catalog) }));
} else {
  process.stdout.write(JSON.stringify(out));
}
