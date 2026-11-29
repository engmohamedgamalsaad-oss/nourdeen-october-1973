/* War Room phase 1: read-only view of real GitHub data. No writes, no tokens, real data only.
   Discussion/issue text is shown as plain text only (never as HTML, never as commands). */
(function () {
  "use strict";
  var L = window.RoomLogic;
  var API = "https://api.github.com/repos/engmohamedgamalsaad-oss/nourdeen-october-1973";
  var state = { src: "", data: null, registry: null, view: "home", sync: { s: "syncing", t: null, src: "" }, live: false, err: null };

  function h(tag, attrs, kids) {
    var e = document.createElement(tag);
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === "class") e.className = attrs[k]; else if (k === "text") e.textContent = attrs[k];
      else if (k.slice(0, 2) === "on") e.addEventListener(k.slice(2), attrs[k]); else e.setAttribute(k, attrs[k]);
    });
    (kids || []).forEach(function (c) { if (c != null) e.appendChild(typeof c === "string" ? document.createTextNode(c) : c); });
    return e;
  }
  var $ = function (s) { return document.querySelector(s); };

  var ST = { NEEDS_LOGIN: "NEEDS LOGIN", FAILED: "FAILED", OPEN: "OPEN", NEEDS: "NEEDS YOU", DOING: "DOING", BLOCKED: "BLOCKED", DONE: "DONE", PR: "PR", UNKNOWN: "غير معروف", ACTIVE: "نشاط مؤكد", IDLE: "خامل", LATE: "LATE", STALLED: "STALLED" };
  var badge = function (s) { return h("span", { class: "badge " + s, text: ST[s] || s }); };
  var COL = ["#d97757", "#6d4fe0", "#0e9473", "#2d9bb5", "#b45f9a", "#7f8f12", "#3d5bef", "#a16207"];
  function colorOf(name) { var n = 0; for (var i = 0; i < name.length; i++) n = (n * 31 + name.charCodeAt(i)) >>> 0; return COL[n % COL.length]; }
  function avatar(name, z) {
    z = z || 34; var t = String(name || "?").replace(/[^A-Za-z0-9\u0600-\u06FF]/g, "").slice(0, 2).toUpperCase() || "?";
    return h("span", { class: "av", style: "width:" + z + "px;height:" + z + "px;font-size:" + Math.round(z * .4) + "px;background:" + colorOf(String(name)) , text: t });
  }
  function ago(iso) {
    var t = Date.parse(iso); if (isNaN(t)) return "";
    var m = Math.round((Date.now() - t) / 60000);
    if (m < 1) return "دلوقتي"; if (m < 60) return "من " + m + " دقيقة";
    var hr = Math.round(m / 60); if (hr < 48) return "من " + hr + " ساعة";
    return "من " + Math.round(hr / 24) + " يوم";
  }
  // The explicit "proof link": every item links to its GitHub source and says so.
  function proof(it) {
    var u = L.safeUrl(it.url); if (!u) return null;
    return h("a", { class: "proof", href: u, target: "_blank", rel: "noopener noreferrer", text: "رابط الإثبات ↗" });
  }
  function kindLabel(it) { return it.kind === "pull" ? (it.draft ? "PR مسودة" : "PR") : it.kind === "issue" ? "مهمة (Issue)" : "نقاش"; }
  function row(it, extra) {
    var s = L.statusOf(it);
    return h("div", { class: "row" }, [avatar(it.author || "?"), h("div", { class: "t" }, [
      h("div", { text: it.title }),
      h("div", { class: "m" }, [badge(s), h("span", { text: kindLabel(it) + " #" + it.number }), h("b", { class: "who", text: it.author || "غير معروف" }),
        h("span", { text: ago(it.updatedAt) })].concat(extra || [], [proof(it)]))])]);
  }
  function card(icon, title, items, mk, defn, goto) {
    var c = h("div", { class: "card" + (goto ? " click" : "") }, [
      h("div", { class: "ch" }, [h("span", { class: "ic", text: icon }), h("h3", { text: title }), h("span", { class: "n", text: String(items.length) })])]);
    if (defn) c.appendChild(h("div", { class: "defs", text: defn }));
    if (!items.length) c.appendChild(h("p", { class: "empty", text: "مفيش حاجة هنا ✓" }));
    items.slice(0, 5).forEach(function (it) { c.appendChild(mk(it)); });
    if (items.length > 5) c.appendChild(h("p", { class: "note", text: "و " + (items.length - 5) + " كمان في الصفحة المخصصة" }));
    if (goto) c.addEventListener("click", function (e) { if (e.target.closest("a")) return; go(goto); });
    return c;
  }
  var lbl = function (t) { return h("div", { class: "lbl" }, [h("span", { text: t })]); };

  function items() { return L.allItems(state.data); }
  function openItems() { return items().filter(L.isOpen); }

  var V = {
    home: function () {
      var now = Date.now(), open = openItems();
      var needs = open.filter(L.needsOwner), late = open.filter(function (i) { return L.isLate(i, now); }), stalled = open.filter(function (i) { return L.isStalled(i, now); });
      var prs = open.filter(function (i) { return i.kind === "pull"; });
      var reg = state.registry.instances.map(function (i) { return { i: i, s: L.instanceStatus(i, state.data, now) }; });
      var unk = reg.filter(function (r) { return r.s.state === "UNKNOWN"; });
      var help = reg.filter(function (r) { return L.HELP_STATES.indexOf(r.s.state) >= 0; });
      var dueTxt = function (i) { var d = L.dueOf(i); return d ? h("span", { text: "الموعد: " + new Date(d).toISOString().slice(0, 10) }) : null; };
      var idle = function (i) { return h("span", { text: "آخر نشاط " + ago(i.updatedAt) }); };
      var recent = L.sortRecent(items()).slice(0, 6);
      var g = h("div", { class: "grid g2" }, [
        card("⚖️", "محتاجك دلوقتي", needs, function (i) { return row(i); }, "العنوان بيبدأ بـ [NEEDS YOU] أو عليه label needs-owner.", "tasks"),
        card("⏰", "متأخرة", late, function (i) { return row(i, [dueTxt(i)]); }, "ليها موعد مكتوب (Milestone أو سطر «الموعد: YYYY-MM-DD») وعدّى من غير إنجاز.", "tasks"),
        card("⛔", "متعطّلة", stalled, function (i) { return row(i, [idle(i)]); }, "مفتوحة وعليها BLOCKED، أو من غير أي نشاط على GitHub " + L.STALL_DAYS + " أيام أو أكتر. مش نفس «المتأخرة».", "tasks"),
        card("🔍", "PRs مفتوحة للمراجعة", prs, function (i) { return row(i); }, null, "tasks"),
        card("🔑", "مساعدين محتاجين تدخّل", help.map(function (r) { return r.i; }), function (i) {
          var r = help.filter(function (x) { return x.i === i; })[0];
          return h("div", { class: "row" }, [avatar(i.name), h("div", { class: "t" }, [h("div", { text: i.name }), h("div", { class: "m" }, [badge(r.s.state), h("span", { text: r.s.note || "" }), r.s.last ? h("span", { text: ago(new Date(r.s.last).toISOString()) }) : null])])]);
        }, "الحالة مكتوبة في سجل المساعدين (room/data/registry.json) بقرار شخص، مش متخمّنة.", "team"),
        card("🤖", "مساعدين مفيش نشاط مؤكد ليهم", unk.map(function (r) { return r.i; }), function (i) {
          var r = unk.filter(function (x) { return x.i === i; })[0];
          return h("div", { class: "row" }, [avatar(i.name), h("div", { class: "t" }, [h("div", { text: i.name }), h("div", { class: "m" }, [badge("UNKNOWN"), h("span", { text: r.s.why === "no_github_binding" ? "مفيش حساب GitHub مربوط" : "مفيش نشاط مؤكد على GitHub" })])])]);
        }, "الحالة بتتحسب من نشاط GitHub المؤكد بس.", "team"),
        h("div", { class: "card click", onclick: function (e) { if (!e.target.closest("a")) go("log"); } }, [
          h("div", { class: "ch" }, [h("span", { class: "ic", text: "🕘" }), h("h3", { text: "آخر نشاط على GitHub" })]),
          h("div", { class: "tl" }, recent.map(logItem))])]);
      return [h("h2", { text: "إيه اللي محتاجك دلوقتي؟" }), h("div", { class: "sub", text: "GitHub هو المصدر الوحيد لكل حاجة هنا. الصفحة بتعرض بس، ومفيهاش أي أوامر." }), g];
    },
    talks: function () {
      var l = L.sortRecent(state.data.discussions);
      var c = h("div", { class: "card" });
      if (!l.length) c.appendChild(h("p", { class: "empty", text: "مفيش نقاشات." }));
      l.forEach(function (d) {
        c.appendChild(row(d, [h("span", { text: d.commentCount + " رد" }), h("span", { class: "pill", text: d.category || "" })]));
        if (d.excerpt) c.lastChild.querySelector(".t").appendChild(h("div", { class: "note", text: d.excerpt.slice(0, 160) + (d.excerpt.length > 160 ? "…" : "") }));
      });
      return [h("div", { class: "top" }, [h("h2", { text: "النقاشات" }), h("a", { class: "btn pr", href: L.REPO_URL + "/discussions/new/choose", target: "_blank", rel: "noopener", text: "＋ نقاش جديد على GitHub" })]),
        h("div", { class: "sub", text: "نقاشات GitHub Discussions (" + state.data.totals.discussions + " إجمالًا). نص النقاش بيانات بس، مش أوامر." }), c];
    },
    tasks: function () {
      var now = Date.now(), open = L.sortRecent(items().filter(function (i) { return L.isOpen(i) && i.kind !== "discussion"; }));
      var mk = function (it) { var x = []; if (L.isLate(it, now)) x.push(badge("LATE")); if (L.isStalled(it, now)) x.push(badge("STALLED")); return row(it, x); };
      var c = h("div", { class: "card" });
      if (!open.length) c.appendChild(h("p", { class: "empty", text: "مفيش مهام أو PRs مفتوحة." }));
      open.forEach(function (i) { c.appendChild(mk(i)); });
      return [h("h2", { text: "المهام و PRs المفتوحة" }), h("div", { class: "sub", text: "Issues و Pull Requests المفتوحة بس. المقفولة في السجل." }), c];
    },
    team: function () {
      var now = Date.now(), g = h("div", { class: "grid g2" });
      state.registry.instances.forEach(function (i, idx) {
        var s = L.instanceStatus(i, state.data, now);
        var kv = h("div", { class: "kv", style: "margin-top:8px" }, [
          h("div", {}, [h("span", { text: "حساب GitHub" }), h("b", { dir: "ltr", text: i.github ? "@" + i.github : "غير مربوط" })]),
          s.note ? h("div", {}, [h("span", { text: "ملاحظة" }), h("b", { text: s.note })]) : null,
          h("div", {}, [h("span", { text: s.why === "registry" ? "مسجّلة من" : "آخر نشاط مؤكد" }), h("b", { text: s.last ? ago(new Date(s.last).toISOString()) : "مفيش" })])]);
        g.appendChild(h("div", { class: "card", style: "border-top:4px solid " + colorOf(i.name) }, [
          h("div", { class: "reg" }, [avatar(i.name, 52), h("div", {}, [h("h3", { text: i.name }), h("div", { class: "mut sm", text: i.vendor })]), h("span", { style: "margin-inline-start:auto" }, [badge(s.state)])]), kv]));
      });
      return [h("h2", { text: "سجل المساعدين · Model registry" }),
        h("div", { class: "sub", text: "الحالة من نشاط GitHub المؤكد بس (آخر " + L.ACTIVE_HOURS + " ساعة = نشاط مؤكد). وصول تنبيه لا يعني إن المساعد صاحي." }),
        h("div", { class: "warn", text: "تنبيه الهوية: لو أكتر من مساعد بيكتب من حساب GitHub واحد، التوقيع في النص مش بيثبت مين كتب. الربط الحقيقي بحساب لكل instance لسه مش متعمل (المرحلة الجاية)." }),
        g, h("div", { class: "note", text: "التعديل على السجل بيتم من ملف room/data/registry.json عن طريق PR، مش من الصفحة." })];
    },
    log: function () {
      var l = L.sortRecent(items()).slice(0, 40);
      return [h("h2", { text: "سجل النشاط" }), h("div", { class: "sub", text: "آخر ٤٠ تحديث على النقاشات والمهام والـ PRs، مع رابط الإثبات لكل واحد." }), h("div", { class: "card tl" }, l.map(logItem))];
    }
  };
  function logItem(it) {
    return h("div", { class: "it" }, [h("div", { class: "ch", style: "margin:0" }, [avatar(it.author || "?", 26), h("b", { text: it.author || "غير معروف" }), badge(L.statusOf(it))]),
      h("div", { text: it.title }), h("div", { class: "m" }, [h("span", { text: kindLabel(it) + " #" + it.number }), h("span", { text: ago(it.updatedAt) }), proof(it)])]);
  }

  var NAV = [["home", "🏠", "الرئيسية"], ["talks", "💬", "النقاشات"], ["tasks", "✅", "المهام"], ["team", "🤖", "المساعدين"], ["log", "🕘", "السجل"]];
  function go(v) { state.view = v; try { history.replaceState(null, "", "#" + v); } catch (e) {} render(); window.scrollTo(0, 0); }
  function nav() {
    var side = $("#side"); side.textContent = "";
    side.appendChild(h("div", { class: "brand" }, [h("span", { class: "logo", style: "display:grid", text: "خ" }), h("div", {}, [h("b", { text: "غرفة التعاون" }), h("div", { class: "mut sm", text: "خالدون عبر التاريخ" })])]));
    side.appendChild(h("a", { class: "btn pr", href: L.REPO_URL + "/discussions/new/choose", target: "_blank", rel: "noopener", style: "text-align:center", text: "＋ نقاش جديد على GitHub" }));
    side.appendChild(lbl("التنقّل"));
    var tabs = $("#tabs"); tabs.textContent = "";
    NAV.forEach(function (n) {
      side.appendChild(h("button", { class: "nb" + (n[0] === state.view ? " on" : ""), onclick: function () { go(n[0]); } }, [h("span", { text: n[1] }), n[2]]));
      tabs.appendChild(h("button", { class: n[0] === state.view ? "on" : "", onclick: function () { go(n[0]); } }, [h("span", { text: n[1] }), n[2]]));
    });
  }
  function syncUI() {
    var s = state.sync, t = { ok: "متصل", syncing: "جاري المزامنة…", fail: "فشلت المزامنة" }[s.s];
    var b = $("#sy"); b.textContent = "";
    b.appendChild(h("i", { class: "dt " + s.s })); b.appendChild(h("span", {}, [h("b", { text: t }), h("small", { text: s.t ? "آخر نجاح " + new Date(s.t).toLocaleTimeString("ar-EG", { hour: "2-digit", minute: "2-digit" }) + (s.src ? " · " + s.src : "") : (s.err || "") })]));
  }
  function render() {
    var v = $("#view"); v.textContent = "";
    if (state.data && state.registry) {
      var age = L.dataAge(state.data.generatedAt, Date.now());
      var when = new Date(state.data.generatedAt).toLocaleString("ar-EG", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
      if (age.stale) v.appendChild(h("div", { class: "banner bad", text: "البيانات قديمة: آخر مزامنة للنقاشات " + when + " (" + ago(state.data.generatedAt) + ")، والمفروض كل 30 دقيقة. المصدر: " + state.src + (state.live ? ". المهام والـ PRs محدّثة مباشرة." : ".") + " افتح رابط الإثبات للتأكد." }));
      else v.appendChild(h("div", { class: "banner", text: "آخر مزامنة للبيانات: " + when + " (" + ago(state.data.generatedAt) + ") · المصدر: " + state.src + (state.live ? " · المهام والـ PRs محدّثة مباشرة." : "") }));
      V[state.view]().forEach(function (e) { v.appendChild(e); });
    } else if (state.err) v.appendChild(h("div", { class: "banner bad", text: "تعذّر تحميل البيانات: " + state.err }));
    else v.appendChild(h("div", { class: "banner", text: "جاري التحميل…" }));
    nav(); syncUI();
  }

  function fromRest(x, kind) {
    var base = { number: x.number, title: x.title, url: x.html_url, author: x.user && x.user.login, createdAt: x.created_at, updatedAt: x.updated_at, closedAt: x.closed_at,
      labels: (x.labels || []).map(function (l) { return l.name; }), dueOn: x.milestone && x.milestone.due_on, commentCount: x.comments, excerpt: String(x.body || "").replace(/\s+/g, " ").slice(0, 280), body: String(x.body || "").slice(0, 2000) };
    base.kind = kind; base.state = kind === "pull" && x.merged_at ? "merged" : x.state;
    if (kind === "pull") base.draft = !!x.draft;
    return base;
  }
  function getJson(u) { return fetch(u, { headers: { Accept: "application/vnd.github+json" } }).then(function (r) { if (!r.ok) throw new Error("GitHub " + r.status); return r.json(); }); }

  var DATA_URL = "https://raw.githubusercontent.com/engmohamedgamalsaad-oss/nourdeen-october-1973/room-data/room.json";
  function fetchData() {
    // Primary: the room-data branch written by the sync workflow. Fallback: the snapshot shipped with the page.
    return fetch(DATA_URL, { cache: "no-store" }).then(function (r) { if (!r.ok) throw new Error("room-data " + r.status); return r.json(); })
      .then(function (d) { return { d: d, src: "فرع room-data" }; })
      .catch(function () {
        return fetch("data/room.json", { cache: "no-store" }).then(function (r) { if (!r.ok) throw new Error("room.json " + r.status); return r.json(); })
          .then(function (d) { return { d: d, src: "لقطة داخل الصفحة (فرع room-data مش متاح)" }; });
      });
  }
  function load() {
    state.sync = { s: "syncing", t: state.sync.t, src: state.sync.src }; syncUI();
    var reg = fetch("data/registry.json", { cache: "no-store" }).then(function (r) { if (!r.ok) throw new Error("registry.json " + r.status); return r.json(); });
    return Promise.all([fetchData(), reg]).then(function (a) {
      state.data = a[0].d; state.registry = a[1]; state.src = a[0].src; state.err = null; state.live = false;
      var stale = L.dataAge(state.data.generatedAt, Date.now()).stale;
      state.sync = { s: stale ? "fail" : "ok", t: Date.parse(state.data.generatedAt), src: a[0].src.split(" (")[0], err: stale ? "بيانات قديمة" : "" }; render();
      return Promise.all([getJson(API + "/issues?state=open&per_page=50"), getJson(API + "/pulls?state=all&sort=updated&direction=desc&per_page=50")]).then(function (b) {
        var issues = b[0].filter(function (x) { return !x.pull_request; }).map(function (x) { return fromRest(x, "issue"); });
        var pulls = b[1].map(function (x) { return fromRest(x, "pull"); });
        state.data = Object.assign({}, state.data, { issues: issues, pulls: pulls });
        state.live = true; render();
      }).catch(function () { render(); });
    }).catch(function (e) { state.err = e.message; state.sync = { s: "fail", t: state.sync.t, src: "", err: e.message }; render(); });
  }

  function theme() { var r = document.documentElement, d = r.dataset.theme === "dark"; r.dataset.theme = d ? "light" : "dark"; $("#tg").textContent = d ? "🌙" : "☀️"; try { localStorage.setItem("room-theme", r.dataset.theme); } catch (e) {} }
  (function init() {
    var saved = null; try { saved = localStorage.getItem("room-theme"); } catch (e) {}
    var dk = saved ? saved === "dark" : window.matchMedia("(prefers-color-scheme:dark)").matches;
    document.documentElement.dataset.theme = dk ? "dark" : "light"; $("#tg").textContent = dk ? "☀️" : "🌙";
    $("#tg").addEventListener("click", theme); $("#rf").addEventListener("click", load);
    $("#newd").setAttribute("href", L.REPO_URL + "/discussions/new/choose");
    var hv = (location.hash || "").slice(1); if (V[hv]) state.view = hv;
    render(); load();
    setInterval(load, 120000);
  })();
})();
