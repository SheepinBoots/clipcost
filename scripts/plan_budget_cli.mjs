import { readFileSync } from "node:fs";
import { planVideo } from "./plan_budget.mjs";

const input = JSON.parse(readFileSync(0, "utf8"));
const out = input.cases.map((query) => planVideo({
  rows: input.rows,
  plans: input.plans,
  models: input.models,
  deals: input.deals,
  today: input.today,
  now: input.now,
}, query));
process.stdout.write(JSON.stringify(out));
