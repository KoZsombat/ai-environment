import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import { decide as decideRepo } from "../../../extras/guard/policy.js";

const cases = readFileSync(new URL("../../../extras/guard/fixtures/cases.jsonl", import.meta.url), "utf8")
  .split("\n")
  .filter(Boolean)
  .map((line) => JSON.parse(line));

function check(decide, label) {
  let pass = 0;
  let fail = 0;
  for (const c of cases) {
    const d = decide({ tool: c.tool, input: c.input, cwd: c.cwd, ui: c.ui, profile: c.profile });
    let ok = d.action === c.expect.action;
    if (ok && c.expect.command) ok = String(d.reason ?? "").includes(c.expect.command);
    if (c.name.includes("env")) {
      console.log(`${ok ? "ok  " : "FAIL"} ${label} ${c.name} -> ${d.action}`);
    }
    if (ok) pass++;
    else {
      fail++;
      console.log(`FAIL ${label} ${c.name}: got ${d.action}, expected ${c.expect.action}`);
    }
  }
  console.log(`${label}: ${pass}/${cases.length} fixtures pass, ${fail} fail`);
  return fail === 0;
}

let good = check(decideRepo, "repo policy");
const home = process.env.HOME;
if (home) {
  for (const [label, file] of [
    ["installed omp policy", `${home}/.omp/guard/policy.js`],
    ["installed claude policy", `${home}/.claude/guard/policy.js`],
  ]) {
    try {
      const mod = await import(pathToFileURL(file).href);
      good = check(mod.decide, label) && good;
    } catch (error) {
      console.log(`${label}: skipped (${error.message})`);
    }
  }
}
process.exit(good ? 0 : 1);
