#!/usr/bin/env node
import { spawnSync } from "node:child_process";
import os from "node:os";
import path from "node:path";

// Compatibility shim: the canonical Feiyudo implementation now belongs to
// the global video-material skill. Keep this entry for older direct callers.
const target =
  process.env.VIDEO_MATERIAL_FEIYUDO_SCRIPT ||
  path.join(
    process.env.CODEX_HOME || path.join(os.homedir(), ".codex"),
    "skills",
    "video-material",
    "scripts",
    "feiyudo_subtitle_extract.mjs",
  );

const result = spawnSync(process.execPath, [target, ...process.argv.slice(2)], {
  stdio: "inherit",
});

if (result.error) {
  console.error(result.error.message);
  process.exit(1);
}
process.exit(result.status ?? 1);
