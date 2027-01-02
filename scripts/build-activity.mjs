#!/usr/bin/env node
// Rebuilds assets/v8/activity.svg (the "GitHub Activity" graphic in the profile
// README) from the live contribution calendar, and keeps the README's image
// URL and alt text in step with it.
//
//   GH_TOKEN=... node scripts/build-activity.mjs            # fetch from GitHub
//   node scripts/build-activity.mjs --input calendar.json   # render a saved response
//
// Needs Node 18+ and no dependencies. A token is only required when fetching;
// the workflow's built-in GITHUB_TOKEN is enough for public contributions.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const SVG_PATH = path.join(ROOT, "assets/v8/activity.svg");
const README_PATH = path.join(ROOT, "README.md");
const LOGIN = process.env.GH_LOGIN || "saransh-dev12";

const args = process.argv.slice(2);
const inputIdx = args.indexOf("--input");
const inputFile = inputIdx >= 0 ? args[inputIdx + 1] : null;

const QUERY = `query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel weekday } }
      }
    }
  }
}`;

async function loadCalendar() {
  if (inputFile) {
    const saved = JSON.parse(fs.readFileSync(inputFile, "utf8"));
    return saved.data?.user?.contributionsCollection?.contributionCalendar
      ?? saved.data?.viewer?.contributionsCollection?.contributionCalendar;
  }
  const token = process.env.GH_TOKEN || process.env.GITHUB_TOKEN;
  if (!token) throw new Error("Set GH_TOKEN (or GITHUB_TOKEN), or pass --input <file>.");
  const response = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json", "User-Agent": "profile-activity-graphic" },
    body: JSON.stringify({ query: QUERY, variables: { login: LOGIN } }),
  });
  if (!response.ok) throw new Error(`GitHub API ${response.status}: ${await response.text()}`);
  const body = await response.json();
  if (body.errors) throw new Error(`GitHub API error: ${JSON.stringify(body.errors)}`);
  const calendar = body.data?.user?.contributionsCollection?.contributionCalendar;
  if (!calendar) throw new Error(`No contribution calendar for "${LOGIN}".`);
  return calendar;
}

// ---- statistics -------------------------------------------------------------

function computeStats(weeks) {
  const days = weeks.flatMap((w) => w.contributionDays).sort((a, b) => a.date.localeCompare(b.date));
  const total = days.reduce((sum, d) => sum + d.contributionCount, 0);
  const active = days.filter((d) => d.contributionCount > 0).length;

  let longest = 0;
  let run = 0;
  for (const d of days) {
    run = d.contributionCount > 0 ? run + 1 : 0;
    longest = Math.max(longest, run);
  }

  // Like GitHub, today may still be empty without breaking the streak.
  let i = days.length - 1;
  if (days[i] && days[i].contributionCount === 0) i -= 1;
  let current = 0;
  while (i >= 0 && days[i].contributionCount > 0) { current += 1; i -= 1; }

  return { total, active, longest, current };
}

// ---- rendering --------------------------------------------------------------

const GLYPHS = JSON.parse(fs.readFileSync(path.join(ROOT, "scripts/glyphs.json"), "utf8"));
const LEVELS = { NONE: 0, FIRST_QUARTILE: 1, SECOND_QUARTILE: 2, THIRD_QUARTILE: 3, FOURTH_QUARTILE: 4 };
const FILLS = ["#1d1b2a", "#14523a", "#1b8a5b", "#23b872", "#2be38b"];
const CARDS = ["#d9ff3f", "#35d6ff", "#c4a3ff", "#ff7db8"];
const INK = "#0b0a14";
const DIM = "#a9a8bd";
const X0 = 64;
const Y0 = 270;
const STEP = 20.4;
const MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"];

// Text as outlines (see build-skin.py): an SVG shown as an image cannot load fonts.
function text(set, string, x, y, size, fill) {
  const { upm, glyphs } = GLYPHS[set];
  const scale = size / upm;
  let advance = 0;
  let out = "";
  for (const char of String(string)) {
    const [width, d] = glyphs[char] ?? glyphs["0"];
    if (d) out += `<path transform="translate(${num(x + advance)} ${y}) scale(${scale.toFixed(5)} ${(-scale).toFixed(5)})" d="${d}"/>`;
    advance += width * scale;
  }
  return `<g fill="${fill}">${out}</g>`;
}

const num = (n) => String(Math.round(n * 10) / 10);

function monthLabels(weeks) {
  const labels = [];
  let lastMonth = -1;
  let lastColumn = -99;
  weeks.forEach((week, column) => {
    const first = week.contributionDays[0];
    if (!first) return;
    const month = Number(first.date.slice(5, 7)) - 1;
    if (month === lastMonth) return;
    lastMonth = month;
    // A label closer than three columns to the previous one would overlap it.
    if (column - lastColumn < 3) return;
    lastColumn = column;
    labels.push({ x: X0 + column * STEP, text: MONTHS[month] });
  });
  return labels;
}

function renderSvg(calendar) {
  const weeks = calendar.weeks;
  const stats = computeStats(weeks);
  const aria = `GitHub activity over the last year: ${stats.total} contributions on ${stats.active} active days, longest streak ${stats.longest} days, current streak ${stats.current} days`;

  const card = (i, label, value) => {
    const x = 28 + i * 289;
    return `<rect x="${x}" y="28" width="277" height="170" rx="18" fill="${CARDS[i]}"/>` +
      text("num", value, x + 22, 120, 76, INK) + text("mono", label, x + 22, 170, 18, INK);
  };

  let cells = "";
  let pulse = 0;
  weeks.forEach((week, column) => {
    const x = X0 + column * STEP;
    for (const day of week.contributionDays) {
      const level = LEVELS[day.contributionLevel] ?? 0;
      const y = Y0 + day.weekday * STEP;
      const animation = level === 4
        ? `<animate attributeName="opacity" values="1;0.45;1" dur="${2 + (pulse % 3)}s" begin="-${pulse % 4}s" repeatCount="indefinite"/>`
        : "";
      if (level === 4) pulse += 1;
      cells += `<rect x="${num(x)}" y="${num(y)}" width="15" height="15" rx="3" fill="${FILLS[level]}">` +
        `<title>${day.date}: ${day.contributionCount}</title>${animation}</rect>`;
    }
  });

  const labels = monthLabels(weeks).map((l) => text("mono", l.text, l.x, 250, 16, DIM)).join("");
  const legend =
    text("mono", "LESS", 905, 449, 16, DIM) +
    FILLS.map((fill, i) => `<rect x="${978 + i * 22}" y="434" width="15" height="15" rx="3" fill="${fill}"/>`).join("") +
    text("mono", "MORE", 1096, 449, 16, DIM);

  const svg =
    `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="480" viewBox="0 0 1200 480" role="img" aria-label="${aria}">\n` +
    `<rect width="1200" height="480" rx="24" fill="${INK}"/>` +
    card(0, "CONTRIBUTIONS", stats.total) +
    card(1, "ACTIVE DAYS", stats.active) +
    card(2, "LONGEST STREAK", `${stats.longest}d`) +
    card(3, "CURRENT STREAK", `${stats.current}d`) +
    labels + cells + legend +
    `\n</svg>\n`;

  return { svg, stats };
}

// ---- main -------------------------------------------------------------------

const calendar = await loadCalendar();
const { svg, stats } = renderSvg(calendar);

const previous = fs.existsSync(SVG_PATH) ? fs.readFileSync(SVG_PATH, "utf8") : "";
if (previous === svg) {
  console.log("Activity graphic is already up to date.");
  process.exit(0);
}

fs.writeFileSync(SVG_PATH, svg);

// Keep the README's alt text honest, and change the image URL so GitHub's image
// proxy fetches the new file instead of serving a cached copy.
const stamp = new Date().toISOString().slice(0, 10);
const readme = fs.readFileSync(README_PATH, "utf8");
const updated = readme.replace(
  /<img src="assets\/v8\/activity\.svg[^"]*" alt="[^"]*"/,
  `<img src="assets/v8/activity.svg?v=${stamp}" alt="GitHub activity over the last year: ${stats.total} contributions on ${stats.active} active days, shown as a heat grid"`,
);
if (updated === readme) console.warn("README activity image tag not found; README left unchanged.");
else fs.writeFileSync(README_PATH, updated);

console.log(`Updated: ${stats.total} contributions, ${stats.active} active days, longest streak ${stats.longest}, current streak ${stats.current}.`);
