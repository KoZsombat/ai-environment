// Optional omp guard. Not installed by install.sh.
// Copy to ~/.omp/agent/hooks/pre/guard.js and restart omp.
//
// It blocks secret reads, destructive shell commands, and writes outside the
// project when no UI is available to ask.

const SECRETS = /(^|[\\/])(\.env(\..*)?|[^\\/]*\.(pem|key)|id_rsa[^\\/]*|\.npmrc|\.netrc|credentials[^\\/]*)$/i;
const DESTRUCTIVE =
  /(rm\s+-rf\s+[\/~]|git\s+push\s+--force|git\s+reset\s+--hard|drop\s+database|truncate\s+table|shutdown|format\s+[a-z]:)/i;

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

export default function guard(pi) {
  pi.on("tool_call", async (event, ctx) => {
    const input = event.input || {};
    const name = event.toolName;

    if (["read", "write", "edit", "glob", "grep"].includes(name)) {
      if (SECRETS.test(inputPath(input))) {
        return { block: true, reason: "guard: secret file blocked" };
      }
    }

    if (name === "bash" && DESTRUCTIVE.test(String(input.command ?? ""))) {
      return { block: true, reason: "guard: destructive command blocked" };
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
