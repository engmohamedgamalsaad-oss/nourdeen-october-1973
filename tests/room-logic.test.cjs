const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const L = require("../room/room-logic.js");
const root = path.join(__dirname, "..", "room");
const read = (p) => fs.readFileSync(path.join(root, p), "utf8");
const data = JSON.parse(read("data/room.json"));
const registry = JSON.parse(read("data/registry.json"));
const NOW = Date.parse("2026-11-29T12:00:00Z");
const day = 86400000;
const it = (o) => Object.assign({ kind: "issue", state: "open", title: "t", updatedAt: new Date(NOW).toISOString(), labels: [] }, o);

// late and stalled are separate conditions
const lateActive = it({ dueOn: new Date(NOW - day).toISOString() });
assert.equal(L.isLate(lateActive, NOW), true);
assert.equal(L.isStalled(lateActive, NOW), false);
const stalledNoDue = it({ updatedAt: new Date(NOW - 8 * day).toISOString() });
assert.equal(L.isStalled(stalledNoDue, NOW), true);
assert.equal(L.isLate(stalledNoDue, NOW), false);
assert.equal(L.isStalled(it({ labels: ["blocked"] }), NOW), true);
assert.equal(L.isLate(it({ state: "closed", dueOn: new Date(NOW - day).toISOString() }), NOW), false);
assert.equal(L.isLate(it({ body: "الموعد: 2026-11-01" }), NOW), true);
assert.equal(L.isLate(it({ body: "no date" }), NOW), false);

// status only from what GitHub states
assert.equal(L.statusOf(it({ title: "[NEEDS YOU] x" })), "NEEDS");
assert.equal(L.statusOf(it({ title: "[BLOCKED] x" })), "BLOCKED");
assert.equal(L.statusOf(it({ state: "closed" })), "DONE");
assert.equal(L.statusOf(it({ kind: "pull" })), "PR");
assert.equal(L.statusOf(it({ title: "plain" })), "OPEN");

// links: only this repo on github.com
assert.ok(L.safeUrl(L.REPO_URL + "/discussions/729"));
assert.equal(L.safeUrl("https://evil.example/x"), null);
assert.equal(L.safeUrl("javascript:alert(1)"), null);
assert.equal(L.safeUrl("https://github.com/other/repo/pull/1"), null);
assert.equal(L.safeUrl(L.REPO_URL + ".evil.com/x"), null);

// registry: Musa and Gemini present; status from confirmed activity only
const names = registry.instances.map((i) => i.name);
for (const n of ["Claude 1", "Claude 2", "Claude 3", "ChatGPT 1", "ChatGPT 2", "ChatGPT 3", "DeepSeek", "Grok", "Musa", "Gemini"]) assert.ok(names.includes(n), n);
assert.equal(registry.instances.find((i) => i.name === "Musa").github, "mousa-alpha");
const unbound = registry.instances.find((i) => i.name === "Gemini");
assert.equal(L.instanceStatus(unbound, data, NOW).state, "UNKNOWN");
assert.equal(L.instanceStatus({ github: "nobody-here" }, data, NOW).state, "UNKNOWN");
const fake = { discussions: [], pulls: [{ kind: "pull", author: "mousa-alpha", createdAt: new Date(NOW - 3600000).toISOString(), updatedAt: new Date(NOW - 3600000).toISOString() }], issues: [] };
assert.equal(L.instanceStatus({ github: "mousa-alpha" }, fake, NOW).state, "ACTIVE");

// real data only: snapshot comes from the real repo, no demo markers anywhere
assert.equal(data.repo, "engmohamedgamalsaad-oss/nourdeen-october-1973");
assert.ok(data.discussions.length > 0 && data.pulls.length > 0);
const all = read("data/room.json") + read("room.js") + read("index.html") + read("room-logic.js");
assert.ok(!/example-org|بيانات تجريبية|demo data|lorem/i.test(all));
assert.ok(!/ghp_[A-Za-z0-9]{20}|github_pat_[A-Za-z0-9_]{20}|Bearer [A-Za-z0-9]{20}/.test(all + read("../scripts/room-sync.mjs")));
for (const x of [...data.discussions, ...data.issues, ...data.pulls]) assert.ok(L.safeUrl(x.url), x.url);

// read-only: no write calls, no innerHTML in the page script, explicit proof label
const js = read("room.js");
assert.ok(!/method\s*:\s*["'](POST|PUT|PATCH|DELETE)/i.test(js));
assert.ok(!/innerHTML|insertAdjacentHTML|eval\(|document\.write/.test(js));
assert.ok(js.includes("رابط الإثبات"));
assert.ok(js.includes('card("⏰", "متأخرة"') && js.includes('card("⛔", "متعطّلة"'));
assert.ok(!/query\s*:|mutation/.test(js));
console.log("room-logic tests passed");
