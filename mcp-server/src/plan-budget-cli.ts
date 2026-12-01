/**
 * stdin: { today, now, rows, plans, models, deals, cases }
 * stdout: array of planVideo results
 * Used by scripts/test_plan_budget.py. Does not deploy the worker.
 */
import { readFileSync } from "node:fs";
import { planVideo, type PlanCatalog, type PlanQuery } from "./plan-budget.ts";

type Input = {
  today: string;
  now?: string | null;
  rows: PlanCatalog["rows"];
  plans: PlanCatalog["plans"];
  models: PlanCatalog["models"];
  deals: PlanCatalog["deals"];
  cases: PlanQuery[];
};

const input = JSON.parse(readFileSync(0, "utf8")) as Input;
const out = input.cases.map((query) => planVideo({
  rows: input.rows,
  plans: input.plans,
  models: input.models,
  deals: input.deals,
  today: input.today,
  now: input.now ?? null,
}, query));
process.stdout.write(JSON.stringify(out));
