// Guard policy shared by the omp and Claude Code adapters.
//
// decide(event) -> { action, rule, reason } with action allow | ask | deny.
// Event: { tool, input, cwd, ui, profile }. Adapters own no rules; they only
// translate the decision into their runtime's hook protocol. An `ask` becomes
// a `deny` here when the runtime cannot prompt, so headless blocking is policy.

const SECRETS = /(^|[\\/])(\.env(?!\.example$)(\..*)?|[^\\/]*\.(pem|key)|id_rsa[^\\/]*|\.npmrc|\.netrc|credentials[^\\/]*)$/i;
const SECRET_COMMAND = /(^|[\s"'=<>|;&(\/])\.env(?!\.example(?=$|[\s"'<>|;&)]))(\.[\w.-]+)?(?=$|[\s"'<>|;&)])/i;
const LOCAL_DESTRUCTIVE =
  /(git\s+reset\s+--hard|drop\s+database|truncate\s+table|shutdown|format\s+[a-z]:)/i;
const DESTRUCTIVE_CMD = /\b(rm|rmdir|del|erase|mv|dd|truncate|shred|format|mkfs|diskpart|Remove-Item)\b/i;
const ABS_PATH = /(?:[A-Za-z]:[\\/][^\s"'|;&)]+|~[\\/][^\s"'|;&)]+|\/[^\s"'|;&)]+)/g;
const EVAL_SHELL = /\b(?:sh|exec|execSync|spawn|spawnSync|subprocess|os\.system)\s*\(|\bBun\.\$|\bchild_process\b/;

// Task-safe external actions the auto/yolo profile may run without a prompt.
const AUTO_ALLOW = new Set([
  "branch-push",
  "gh-pr-create",
  "gh-pr-edit",
  "gh-pr-merge",
  "gh-workflow-run",
  "gh-api-write",
]);

// Pushes the auto profile always refuses, whatever UI is present.
const AUTO_BLOCK = new Set([
  "git-push-default",
  "git-push-force",
  "git-push-delete",
  "git-push-tag",
  "git-push-unspecified",
]);

// Anything externally visible or irreversible asks first in the normal profile.
const APPROVALS = [
  { id: "gh-pr-create", test: /\bgh\s+pr\s+create\b/i },
  { id: "gh-pr-edit", test: /\bgh\s+pr\s+edit\b/i },
  { id: "gh-pr-merge", test: /\bgh\s+pr\s+merge\b/i },
  { id: "gh-workflow-run", test: /\bgh\s+workflow\s+run\b/i },
  { id: "gh-repo-edit", test: /\bgh\s+repo\s+edit\b/i },
  { id: "gh-repo-delete", test: /\bgh\s+repo\s+delete\b/i },
  { id: "gh-api-write", test: /\bgh\s+api\b[^\n]*(?:(?:\s|^)(?:-X|--method)[\s=]+(?:POST|PUT|PATCH|DELETE)\b|\s(?:-f|--field)\s)/i },
  { id: "npm-publish", test: /\bnpm\s+publish\b/i },
  { id: "docker-push", test: /\bdocker\s+push\b/i },
  { id: "gh-release", test: /\bgh\s+release\b/i },
  { id: "terraform-apply", test: /\bterraform\s+(?:-chdir=\S+\s+)?apply\b/i },
  { id: "terraform-destroy", test: /\bterraform\s+(?:-chdir=\S+\s+)?destroy\b/i },
  { id: "kubectl-apply", test: /\bkubectl\b[^;&|\n]*\bapply\b/i },
  { id: "kubectl-delete", test: /\bkubectl\b[^;&|\n]*\bdelete\b/i },
  { id: "prisma-migrate", test: /\bprisma\s+migrate\b/i },
  { id: "alembic-upgrade", test: /\balembic\s+upgrade\b/i },
  { id: "flyway-migrate", test: /\bflyway\s+migrate\b/i },
  { id: "db-migrate-up", test: /\bdb-migrate\s+up\b/i },
];

const LABELS = {
  "branch-push": "git push",
  "git-push-default": "git push to main or master",
  "git-push-force": "force push",
  "git-push-delete": "remote branch delete",
  "git-push-tag": "tag push",
  "git-push-unspecified": "git push without an explicit branch",
  "gh-pr-create": "gh pr create",
  "gh-pr-edit": "gh pr edit",
  "gh-pr-merge": "gh pr merge",
  "gh-workflow-run": "gh workflow run",
  "gh-repo-edit": "gh repo edit",
  "gh-repo-delete": "gh repo delete",
  "gh-api-write": "gh api write",
  "npm-publish": "npm publish",
  "docker-push": "docker push",
  "gh-release": "gh release",
  "terraform-apply": "terraform apply",
  "terraform-destroy": "terraform destroy",
  "kubectl-apply": "kubectl apply",
  "kubectl-delete": "kubectl delete",
  "prisma-migrate": "database migration",
  "alembic-upgrade": "database migration",
  "flyway-migrate": "database migration",
  "db-migrate-up": "database migration",
  "rm-absolute": "rm -rf on an absolute path",
};

function inputPath(input) {
  return String(input.path ?? input.file_path ?? input.pattern ?? "");
}

function outsideProject(value, cwd) {
  if (!value) return false;
  if (!/^([a-zA-Z]:[\\/]|\/)/.test(value)) return false;
  const normalized = value.replaceAll("\\", "/").replace(/\/+$/, "");
  const root = String(cwd).replaceAll("\\", "/").replace(/\/+$/, "");
  return normalized !== root && !normalized.startsWith(`${root}/`);
}

function segments(command) {
  return String(command).split(/&&|\|\||[;|\n]/);
}

function absolutePath(text) {
  for (const path of text.match(ABS_PATH) || []) {
    if (/^\/[A-Za-z]$/.test(path)) continue;
    if (path.startsWith("/") || path.startsWith("~") || /^[A-Za-z]:[\\/]/.test(path)) return true;
  }
  return false;
}

function destructiveOutside(command, cwd) {
  if (!DESTRUCTIVE_CMD.test(command)) return false;
  if (/(^|[\s"'=<>|;&(])\.\.[\\/]/.test(command)) return true;
  for (const path of command.match(ABS_PATH) || []) {
    if (/^\/[A-Za-z]$/.test(path)) continue;
    if (path.startsWith("~")) return true;
    if (outsideProject(path, cwd)) return true;
  }
  return false;
}

// `rm -rf /absolute` in any segment. Relative targets stay local.
function rmAbsolute(command) {
  for (const segment of segments(command)) {
    const match = /\brm\b(.*)$/i.exec(segment);
    if (!match) continue;
    const rest = match[1];
    const flags = rest.split(/\s+/).filter((word) => word.startsWith("-"));
    const recursive = flags.some((flag) => /^-[a-z]*r/i.test(flag) || flag === "--recursive");
    const force = flags.some((flag) => /^-[a-z]*f/i.test(flag) || flag === "--force");
    if (recursive && force && absolutePath(rest)) return true;
  }
  return false;
}

function cleanToken(token) {
  return String(token)
    .replace(/^[\s("'`]+/, "")
    .replace(/[\s)"'`,;|&]+$/, "");
}

function classifyPushArgs(rest) {
  const tokens = String(rest)
    .trim()
    .split(/\s+/)
    .filter(Boolean)
    .map(cleanToken)
    .filter(Boolean);
  const VALUE_OPTS = new Set(["-o", "--push-option", "--repo", "--receive-pack", "--exec"]);
  const ALL_FLAGS = new Set(["--tags", "--follow-tags", "--mirror", "--all", "--branches", "--prune"]);
  let force = false;
  let del = false;
  let tag = false;
  let all = false;
  const positional = [];

  for (let i = 0; i < tokens.length; i++) {
    const arg = tokens[i];
    if (arg === "--") {
      positional.push(...tokens.slice(i + 1));
      break;
    }
    if (arg.startsWith("-") && arg !== "-") {
      if (arg === "--force" || (/^-[A-Za-z]+$/.test(arg) && arg.slice(1).includes("f"))) force = true;
      else if (arg === "--delete" || (/^-[A-Za-z]+$/.test(arg) && arg.slice(1).includes("d"))) del = true;
      else if (ALL_FLAGS.has(arg)) {
        if (arg === "--tags" || arg === "--follow-tags") tag = true;
        else all = true;
      }
      if (VALUE_OPTS.has(arg)) i++;
      continue;
    }
    positional.push(arg);
  }

  if (force) return "git-push-force";
  if (del) return "git-push-delete";
  if (tag) return "git-push-tag";
  if (all) return "git-push-unspecified";
  if (positional.length < 2) return "git-push-unspecified";

  for (const ref of positional.slice(1)) {
    if (ref.startsWith("+")) return "git-push-force";
    if (ref.startsWith(":")) return "git-push-delete";
    if (ref.startsWith("refs/tags/")) return "git-push-tag";
    const dst = ref.includes(":") ? ref.slice(ref.lastIndexOf(":") + 1) : ref;
    const branch = dst.replace(/^refs\/heads\//, "");
    if (branch === "main" || branch === "master") return "git-push-default";
    if (branch === "HEAD" || branch === "@" || branch === "") return "git-push-unspecified";
  }
  return null;
}

function pushApprovals(command) {
  const ids = [];
  for (const segment of segments(command)) {
    const match = /\bgit\s+(?:-[Cc]\s+\S+\s+)*push\b(.*)$/i.exec(segment);
    if (!match) continue;
    ids.push(classifyPushArgs(match[1]) ?? "branch-push");
  }
  return ids;
}

function approvals(command) {
  const ids = pushApprovals(command);
  for (const rule of APPROVALS) {
    if (rule.test.test(command)) ids.push(rule.id);
  }
  if (rmAbsolute(command)) ids.push("rm-absolute");
  return ids;
}

function result(action, rule, reason) {
  return { action, rule, reason };
}

export function decide(event = {}) {
  const tool = String(event.tool ?? "").toLowerCase();
  const input = event.input ?? {};
  const cwd = String(event.cwd ?? process.cwd());
  const ui = event.ui === true;
  const profile = event.profile === "auto" ? "auto" : "normal";

  if (["read", "write", "edit", "glob", "grep"].includes(tool)) {
    const target = inputPath(input);
    if (SECRETS.test(target)) {
      return result("deny", "secret-path", `guard: secret file blocked: ${target || "(path)"} (rule: secret-path)`);
    }
  }

  if (tool === "bash" || tool === "eval") {
    const command = String(tool === "eval" ? (input.code ?? input.script ?? input.command ?? "") : (input.command ?? ""));

    if (tool === "eval" && EVAL_SHELL.test(command) && profile === "normal") {
      return result("deny", "eval-shell", `guard: eval shell helper blocked: ${command} (rule: eval-shell)`);
    }

    if (SECRET_COMMAND.test(command)) {
      return result("deny", "env-access", `guard: .env access blocked: ${command} (rule: env-access)`);
    }

    const approvalIds = approvals(command);
    if (approvalIds.length > 0) {
      const blockedId = profile === "auto" ? approvalIds.find((id) => AUTO_BLOCK.has(id)) : null;
      if (blockedId) {
        const label = LABELS[blockedId] ?? "command";
        return result("deny", blockedId, `guard: ${label} blocked in auto: ${command} (rule: ${blockedId})`);
      }
      if (profile === "auto" && approvalIds.every((id) => AUTO_ALLOW.has(id))) {
        return result("allow", "allow", "");
      }
      const approvalId = approvalIds[0];
      const action = ui ? "ask" : "deny";
      const label = LABELS[approvalId] ?? "command";
      return result(action, approvalId, `guard: ${label} needs approval: ${command} (rule: ${approvalId})`);
    }

    // The profile only decides the local destructive case now.
    if (profile === "normal" && LOCAL_DESTRUCTIVE.test(command)) {
      return result("deny", "destructive", `guard: destructive command blocked: ${command} (rule: destructive)`);
    }

    if (profile === "auto" && destructiveOutside(command, cwd)) {
      const action = ui ? "ask" : "deny";
      return result(
        action,
        "destructive-outside",
        `guard: destructive command outside project needs approval: ${command} (rule: destructive-outside)`,
      );
    }
  }

  if (["write", "edit"].includes(tool)) {
    const target = inputPath(input);
    if (outsideProject(target, cwd)) {
      const action = ui ? "ask" : "deny";
      return result(
        action,
        "outside-project",
        `guard: write outside project needs approval: ${target} (rule: outside-project)`,
      );
    }
  }

  return result("allow", "allow", "");
}
