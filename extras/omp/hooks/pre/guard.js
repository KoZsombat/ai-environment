// Optional omp guard. Not installed by install.sh.
// Copy to ~/.omp/agent/hooks/pre/guard.js and restart omp.
//
// Blocks secret reads, writes outside the project, and (outside auto mode)
// destructive shell commands. In auto mode a destructive command that targets
// a path outside the project asks when a UI exists, and blocks when it does not.

const SECRETS = /(^|[\\/])(\.env(\..*)?|[^\\/]*\.(pem|key)|id_rsa[^\\/]*|\.npmrc|\.netrc|credentials[^\\/]*)$/i;
const SECRET_COMMAND = /(^|[\s"'=<>|;&(])\.env(\.[\w.-]+)?(?=$|[\s"'<>|;&)])/i;
const DESTRUCTIVE =
  /(rm\s+-rf\s+[\/~]|git\s+push\s+--force|git\s+reset\s+--hard|drop\s+database|truncate\s+table|shutdown|format\s+[a-z]:)/i;
const DESTRUCTIVE_CMD = /\b(rm|rmdir|del|erase|mv|dd|truncate|shred|format|mkfs|diskpart|Remove-Item)\b/i;
const ABS_PATH = /(?:[A-Za-z]:[\\/][^\s"'|;&)]+|~[\\/][^\s"'|;&)]+|\/[^\s"'|;&)]+)/g;
const isAuto = () => process.env.OMP_GUARD_PROFILE === "auto";

function inputPath(input) {
  return String(input.path ?? input.file_path ?? input.pattern ?? "");
}

function outsideProject(value, cwd) {
  if (!value) return false;
  const absolute = /^([a-zA-Z]:[\\/]|\/)/.test(value);
  if (!absolute) return false;
  const normalized = value.replaceAll("\\", "/").replace(/\/+$/, "");
  const root = String(cwd).replaceAll("\\", "/").replace(/\/+$/, "");
  return normalized !== root && !normalized.startsWith(`${root}/`);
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

export default function guard(pi) {
  pi.on("tool_call", async (event, ctx) => {
    const input = event.input || {};
    const name = event.toolName;

    if (["read", "write", "edit", "glob", "grep"].includes(name)) {
      if (SECRETS.test(inputPath(input))) {
        return { block: true, reason: "guard: secret file blocked" };
      }
    }

    if (name === "bash") {
      const command = String(input.command ?? "");
      if (SECRET_COMMAND.test(command)) {
        return { block: true, reason: "guard: .env access blocked" };
      }
      if (isAuto()) {
        if (destructiveOutside(command, ctx.cwd)) {
          if (!ctx.hasUI) {
            return { block: true, reason: "guard: destructive command outside project blocked" };
          }
          const allowed = await ctx.ui.confirm("Destructive command outside project", command);
          if (!allowed) {
            return { block: true, reason: "guard: user denied destructive command outside project" };
          }
        }
      } else if (DESTRUCTIVE.test(command)) {
        return { block: true, reason: "guard: destructive command blocked" };
      }
    }

    if (["write", "edit"].includes(name)) {
      const target = inputPath(input);
      if (outsideProject(target, ctx.cwd)) {
        if (!ctx.hasUI) {
          return { block: true, reason: "guard: write outside project blocked" };
        }
        const allowed = await ctx.ui.confirm("Write outside project", target);
        if (!allowed) {
          return { block: true, reason: "guard: user denied write outside project" };
        }
      }
    }
  });
}
