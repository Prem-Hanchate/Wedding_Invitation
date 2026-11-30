import { existsSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { resolve } from "node:path";

const workbookPath = resolve(
  "Guest-Best-Wishes",
  "data",
  "Best wedding wishes form all.xlsx",
);
const pythonScript = resolve(
  "Guest-Best-Wishes",
  "scripts",
  "sync_wishes.py",
);
const args = process.argv.slice(2);

if (!existsSync(workbookPath)) {
  if (args.includes("--watch")) {
    console.error(
      "Cannot watch for workbook changes: the local Excel workbook is not present.",
    );
    process.exitCode = 1;
  } else {
    console.log("Local Excel workbook not found; using committed wishes.json.");
  }
} else {
  const command = process.platform === "win32" ? "python" : "python3";
  const result = spawnSync(command, [pythonScript, ...args], { stdio: "inherit" });

  if (result.error) {
    console.error(`Could not start ${command}: ${result.error.message}`);
    process.exitCode = 1;
  } else {
    process.exitCode = result.status ?? 1;
  }
}
