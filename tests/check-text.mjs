// Fails while a text is missing or not checked by Talha yet, or an em dash is in the site.
// Run from the site folder: node tests/check-text.mjs
import { readdirSync, readFileSync } from "node:fs";
import { extname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("..", import.meta.url));
const TEXT_FILES = new Set([".html", ".css", ".js", ".mjs", ".json", ".md", ".txt", ".svg", ".py"]);
const MISSING = "[" + "TALHA:"; // split, so that this file does not find itself
const UNCHECKED = "data-" + "draft=";
const EM_DASH = "\u2014";

function* files(folder) {
  for (const entry of readdirSync(folder, { withFileTypes: true })) {
    if (entry.name === ".git") continue;
    const path = join(folder, entry.name);
    if (entry.isDirectory()) yield* files(path);
    else if (TEXT_FILES.has(extname(entry.name))) yield path;
  }
}

const problems = [];
for (const path of files(root)) {
  readFileSync(path, "utf8").split("\n").forEach((line, i) => {
    const place = `${relative(root, path)}:${i + 1}`;
    if (line.includes(MISSING)) problems.push(`${place}  missing text: ${line.slice(line.indexOf(MISSING)).split("]")[0]}]`);
    if (line.includes(UNCHECKED)) problems.push(`${place}  not checked yet: ${line.split(UNCHECKED)[1].split('"')[1]}`);
    if (line.includes(EM_DASH)) problems.push(`${place}  em dash`);
  });
}

if (problems.length) {
  console.error(`Not ready to publish:\n${problems.join("\n")}`);
  process.exit(1);
}
console.log("No missing or unchecked texts and no em dashes.");
