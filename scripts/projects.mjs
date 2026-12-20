#!/usr/bin/env node
import { spawnSync } from "node:child_process";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const MANIFEST_PATH = path.join(ROOT, "projects.json");
const INDEX_PATH = path.join(ROOT, "projects", "README.md");
const START = "<!-- BEGIN PROJECTS -->";
const END = "<!-- END PROJECTS -->";
const STATUSES = ["idea", "design", "prototype", "active", "paused", "archived"];
const SLUG_RE = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;
const FIELDS = new Set(["slug", "repo", "description", "status"]);

function usage() {
  console.log(`Usage:
  node scripts/projects.mjs list
  node scripts/projects.mjs check
  node scripts/projects.mjs render
  node scripts/projects.mjs add <slug> <repo-url> [--description TEXT] [--status STATUS]
  node scripts/projects.mjs sync [slug ...] [--dry-run]
  node scripts/projects.mjs status [slug ...]

projects.json stores a full git clone URL in "repo" (https://..., ssh://...,
git@host:path, file://...). "sync" clones missing projects into
projects/<slug>/ and fast-forwards existing clean checkouts.`);
}

function rel(filePath) {
  return path.relative(ROOT, filePath).split(path.sep).join("/") || ".";
}

function fail(message) {
  throw new Error(message);
}

function isCloneUrl(value) {
  if (typeof value !== "string" || value.length === 0 || /\s/.test(value)) return false;
  if (value.startsWith("-")) return false;
  if (/^[a-z][a-z0-9+.-]*:\/\//i.test(value)) return true;
  return /^[^@\s]+@[^\s:]+:.+$/.test(value);
}

function validateManifest(data) {
  if (!data || typeof data !== "object" || Array.isArray(data)) fail("projects.json must be a JSON object");
  if (data.version !== 1) fail("projects.json: version must be 1");
  if (!Array.isArray(data.projects)) fail("projects.json: projects must be an array");
  const seen = new Set();
  data.projects.forEach((entry, index) => {
    const at = "projects[" + index + "]";
    if (!entry || typeof entry !== "object" || Array.isArray(entry)) fail(at + " must be an object");
    for (const key of Object.keys(entry)) {
      if (!FIELDS.has(key)) fail(at + ": unknown field " + JSON.stringify(key));
    }
    if (typeof entry.slug !== "string" || !SLUG_RE.test(entry.slug)) fail(at + ".slug must be kebab-case");
    if (seen.has(entry.slug)) fail("duplicate slug: " + entry.slug);
    seen.add(entry.slug);
    if (!isCloneUrl(entry.repo)) fail(at + ".repo must be a full git clone URL (https://..., ssh://..., git@host:path, file://...)");
    if (entry.status !== undefined && !STATUSES.includes(entry.status)) fail(at + ".status must be one of: " + STATUSES.join(", "));
    if (entry.description !== undefined && typeof entry.description !== "string") fail(at + ".description must be a string");
  });
  return data;
}

function loadManifest() {
  let text;
  try {
    text = readFileSync(MANIFEST_PATH, "utf8");
  } catch {
    fail("cannot read " + rel(MANIFEST_PATH));
  }
  let data;
  try {
    data = JSON.parse(text);
  } catch (error) {
    fail("projects.json is not valid JSON: " + error.message);
  }
  return validateManifest(data);
}

function saveManifest(data) {
  writeFileSync(MANIFEST_PATH, JSON.stringify(data, null, 2) + "\n", "utf8");
}

function cell(value) {
  return String(value).replace(/\|/g, "\\|").replace(/\s+/g, " ").trim();
}

function repoCell(repo) {
  if (/^https?:\/\//i.test(repo)) return "<" + repo + ">";
  return "`" + repo + "`";
}

function renderTable(data) {
  const lines = ["| Slug | Репозиторий | Статус | Описание |", "|---|---|---|---|"];
  if (data.projects.length === 0) {
    lines.push("| — | Пока нет проектов | — | — |");
  }
  for (const project of data.projects) {
    const description = project.description ? cell(project.description) : "—";
    lines.push("| `" + project.slug + "` | " + repoCell(project.repo) + " | `" + (project.status || "idea") + "` | " + description + " |");
  }
  return lines.join("\n");
}

function renderIndexText(text, data) {
  const start = text.indexOf(START);
  const end = text.indexOf(END, start + START.length);
  if (start < 0 || end < 0) fail("projects/README.md must contain the " + START + " and " + END + " markers");
  return text.slice(0, start) + START + "\n" + renderTable(data) + "\n" + END + text.slice(end + END.length);
}

function writeRenderedIndex(data) {
  const text = readFileSync(INDEX_PATH, "utf8");
  writeFileSync(INDEX_PATH, renderIndexText(text, data), "utf8");
}

function selectProjects(data, slugs) {
  if (slugs.length === 0) return data.projects;
  const bySlug = new Map(data.projects.map((project) => [project.slug, project]));
  const selected = [];
  for (const slug of new Set(slugs)) {
    const project = bySlug.get(slug);
    if (!project) fail("unknown project: " + slug);
    selected.push(project);
  }
  return selected;
}

function targetDir(slug) {
  return path.join(ROOT, "projects", slug);
}

function isWorktree(dir) {
  const result = spawnSync("git", ["-C", dir, "rev-parse", "--is-inside-work-tree"], { encoding: "utf8" });
  return result.status === 0 && result.stdout.trim() === "true";
}

function gitOutput(args) {
  const result = spawnSync("git", args, { encoding: "utf8" });
  if (result.status !== 0) fail("git " + args.join(" ") + " failed: " + (result.stderr || "").trim());
  return result.stdout;
}

function cmdList(data) {
  console.log(renderTable(data));
}

function cmdRender() {
  const data = loadManifest();
  writeRenderedIndex(data);
  console.log("Updated " + rel(INDEX_PATH));
}

function cmdCheck() {
  const data = loadManifest();
  const actual = readFileSync(INDEX_PATH, "utf8");
  const expected = renderIndexText(actual, data);
  if (actual !== expected) fail("projects/README.md is out of date; run: node scripts/projects.mjs render");
  console.log("projects.json OK (" + data.projects.length + " projects); projects/README.md is in sync");
}

function cmdAdd(rest, values) {
  const [slug, repo, ...extra] = rest;
  if (!slug || !repo || extra.length > 0) fail("usage: node scripts/projects.mjs add <slug> <repo-url> [--description TEXT] [--status STATUS]");
  if (!SLUG_RE.test(slug)) fail("slug must be kebab-case: " + slug);
  if (!isCloneUrl(repo)) fail("repo must be a full git clone URL (https://..., ssh://..., git@host:path, file://...)");
  const data = loadManifest();
  if (data.projects.some((project) => project.slug === slug)) fail("slug already exists: " + slug);
  const status = values.status || "idea";
  if (!STATUSES.includes(status)) fail("status must be one of: " + STATUSES.join(", "));
  data.projects.push({ slug, repo, description: values.description || "", status });
  saveManifest(data);
  writeRenderedIndex(data);
  console.log("Added " + slug + " to projects.json and projects/README.md");
  console.log("Next: node scripts/projects.mjs sync " + slug);
}

function cmdSync(data, slugs, dryRun) {
  const selected = selectProjects(data, slugs);
  if (selected.length === 0) {
    console.log("No projects in projects.json.");
    return;
  }
  let cloned = 0;
  let updated = 0;
  let skipped = 0;
  let errors = 0;
  for (const project of selected) {
    const dir = targetDir(project.slug);
    console.log("\n" + project.slug + " — " + project.repo);
    if (!existsSync(dir)) {
      console.log((dryRun ? "would clone -> " : "cloning -> ") + rel(dir));
      if (dryRun) continue;
      const result = spawnSync("git", ["clone", "--", project.repo, dir], { stdio: "inherit" });
      if (result.status !== 0) {
        console.error("clone failed: " + project.slug);
        errors += 1;
      } else {
        cloned += 1;
      }
      continue;
    }
    if (!isWorktree(dir)) {
      console.error("exists but is not a git worktree: " + rel(dir));
      errors += 1;
      continue;
    }
    const dirty = gitOutput(["-C", dir, "status", "--porcelain"]).trim();
    if (dirty) {
      console.log("skipped: working tree has changes");
      skipped += 1;
      continue;
    }
    const upstream = spawnSync("git", ["-C", dir, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"], { encoding: "utf8" });
    if (upstream.status !== 0) {
      console.log("skipped: no upstream branch");
      skipped += 1;
      continue;
    }
    if (dryRun) {
      console.log("would pull --ff-only");
      continue;
    }
    const result = spawnSync("git", ["-C", dir, "pull", "--ff-only", "--prune"], { stdio: "inherit" });
    if (result.status !== 0) {
      console.error("pull failed: " + project.slug);
      errors += 1;
    } else {
      updated += 1;
    }
  }
  console.log("\nSummary: cloned " + cloned + ", updated " + updated + ", skipped " + skipped + ", errors " + errors);
  if (errors > 0) process.exitCode = 1;
}

function cmdStatus(data, slugs) {
  const selected = selectProjects(data, slugs);
  for (const project of selected) {
    const dir = targetDir(project.slug);
    console.log("\n" + project.slug + " — " + project.repo);
    if (!existsSync(dir)) {
      console.log("  not cloned (node scripts/projects.mjs sync " + project.slug + ")");
      continue;
    }
    if (!isWorktree(dir)) {
      console.log("  exists but is not a git worktree");
      continue;
    }
    const out = gitOutput(["-C", dir, "status", "--short", "--branch"]).trimEnd();
    console.log(out.split("\n").map((line) => "  " + line).join("\n"));
  }
}

function main() {
  const parsed = parseArgs({
    args: process.argv.slice(2),
    allowPositionals: true,
    options: {
      description: { type: "string" },
      status: { type: "string" },
      "dry-run": { type: "boolean" },
      help: { type: "boolean", short: "h" },
    },
  });
  const { positionals, values } = parsed;
  const [command = "help", ...rest] = positionals;
  if (values.help || command === "help") {
    usage();
    return;
  }
  if (command === "list") return cmdList(loadManifest());
  if (command === "check") return cmdCheck();
  if (command === "render") return cmdRender();
  if (command === "add") return cmdAdd(rest, values);
  if (command === "sync") return cmdSync(loadManifest(), rest, Boolean(values["dry-run"]));
  if (command === "status") return cmdStatus(loadManifest(), rest);
  fail("unknown command: " + command + " (run with --help)");
}

try {
  main();
} catch (error) {
  console.error("projects: " + (error instanceof Error ? error.message : String(error)));
  process.exitCode = 1;
}
