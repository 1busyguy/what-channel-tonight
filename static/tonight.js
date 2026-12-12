/* What Channel Tonight: /tonight/ page. Day tabs, "My services" filter (localStorage), and live/final tags with
   unofficial scores from ESPN's public scoreboard JSON (CORS-enabled), refreshed every 90s while the tab is visible. */
(function () {
  "use strict";
  var cfgEl = document.getElementById("tn-cfg");
  if (!cfgEl || !window.fetch) return;
  var cfg = JSON.parse(cfgEl.textContent);
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var tools = $("#tn-tools"); tools.hidden = false;

  function etDate(d) {
    try {
      return new Intl.DateTimeFormat("en-CA", {timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit"}).format(d || new Date());
    } catch (e) { return cfg.built; }
  }
  function store(k, v) { try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }

  // ---- day tabs
  var tabs = $$(".tabs [role=tab]"), cur = null;
  function select(date, focus) {
    cur = date;
    tabs.forEach(function (t) {
      var on = t.getAttribute("data-date") === date;
      t.setAttribute("aria-selected", on ? "true" : "false"); t.tabIndex = on ? 0 : -1;
      if (on && focus) t.focus();
    });
    $$("section.day").forEach(function (p) { p.hidden = p.getAttribute("data-date") !== date; });
    applyFilter(); tick();
  }
  tabs.forEach(function (t, i) {
    t.addEventListener("click", function () { select(t.getAttribute("data-date")); });
    t.addEventListener("keydown", function (ev) {
      var d = ev.key === "ArrowRight" ? 1 : ev.key === "ArrowLeft" ? -1 : 0;
      if (d) { var n = tabs[(i + d + tabs.length) % tabs.length]; select(n.getAttribute("data-date"), true); }
    });
  });
  var today = etDate();
  // Relabel tabs if the clock has rolled past midnight ET since this page was built.
  var rels = {}; rels[today] = "Today";
  tabs.forEach(function (t) {
    var d = t.getAttribute("data-date"), ms = (Date.parse(d) - Date.parse(today)) / 864e5;
    $(".rel", t).textContent = ms === 0 ? "Today" : ms === -1 ? "Yesterday" : ms === 1 ? "Tomorrow" : t.querySelector("small").textContent;
  });
  if (today !== cfg.built) {
    var note = $("#stale-note");
    note.textContent = "It's a new day in Eastern Time. This list is rebuilt overnight (by about 2:30 AM ET), so some listings may still be on yesterday's update.";
    note.hidden = false;
  }

  // ---- My services filter
  var boxes = $$("input[name=svc]"), sel = [];
  try { sel = JSON.parse(store("wct-svc") || "[]"); } catch (e) { sel = []; }
  var showAll = store("wct-showall") === "1";
  boxes.forEach(function (b) {
    b.checked = sel.indexOf(b.value) > -1;
    b.addEventListener("change", function () {
      sel = boxes.filter(function (x) { return x.checked; }).map(function (x) { return x.value; });
      store("wct-svc", JSON.stringify(sel)); showAll = false; store("wct-showall", "0"); applyFilter();
    });
  });
  $("#svc-clear").addEventListener("click", function () { boxes.forEach(function (b) { b.checked = false; }); sel = []; store("wct-svc", "[]"); applyFilter(); });
  $("#show-all").addEventListener("click", function () { showAll = !showAll; store("wct-showall", showAll ? "1" : "0"); applyFilter(); });
  if (!sel.length) { /* first visit: leave the panel closed but discoverable */ } else { $("#svc-count").textContent = "(" + sel.length + ")"; }

  function hit(li, attr) {
    var v = (li.getAttribute(attr) || "").split(" ");
    for (var i = 0; i < sel.length; i++) if (v.indexOf(sel[i]) > -1) return true;
    return false;
  }
  function applyFilter() {
    var panel = $("section.day:not([hidden])"); if (!panel) return;
    var on = sel.length > 0, total = 0, shown = 0, check = 0;
    $("#svc-count").textContent = on ? "(" + sel.length + " selected)" : "";
    $$("li.tg", document).forEach(function (li) {
      var badge = $(".badge", li), vis = true, txt = "";
      if (on) {
        if (hit(li, "data-y")) { txt = "✓ On your services"; }
        else if (hit(li, "data-m")) { txt = "Check your provider"; }
        else { vis = false; }
      }
      badge.hidden = !txt; badge.textContent = txt; badge.className = "badge" + (txt.charAt(0) === "✓" ? " ok" : "");
      li.hidden = on && !showAll && !vis;
      if (panel.contains(li)) { total++; if (vis) shown++; }
    });
    $$("section.lgroup").forEach(function (g) { g.hidden = !$$("li.tg", g).some(function (li) { return !li.hidden; }); });
    var bar = $("#filterbar"); bar.hidden = !on;
    if (on) {
      $("#filter-msg").textContent = showAll ? "Showing all " + total + " games (" + shown + " on your services)." :
        "Showing " + shown + " of " + total + " games you can likely watch.";
      $("#show-all").textContent = showAll ? "Only my services" : "Show all games";
      $("#show-all").setAttribute("aria-pressed", showAll ? "true" : "false");
    }
  }

  // ---- live / final tags + unofficial scores
  var busy = false;
  function wanted(panel) {
    var soon = Date.now() + 10 * 60e3;
    return $$("li.tg", panel).filter(function (li) {
      return !li.classList.contains("is-final") && Date.parse(li.getAttribute("data-start")) <= soon;
    });
  }
  function update(li, ev) {
    var st = (ev.status || {}).type || {}, comp = (ev.competitions || [])[0] || {};
    var state = st.state, detail = st.shortDetail || st.detail || "";
    if (!state) return;
    li.classList.toggle("is-live", state === "in");
    li.classList.toggle("is-final", state === "post");
    var s = $(".st", li); s.textContent = "";
    if (state === "in" || state === "post") {
      var b = document.createElement("b");
      b.className = "tag " + (state === "in" ? "live" : "final");
      b.textContent = state === "in" ? "LIVE" : (detail || "Final");
      s.appendChild(b);
      if (state === "in") s.appendChild(document.createTextNode(" " + detail));
      (comp.competitors || []).forEach(function (c) {
        var el = $('.sc[data-s="' + c.homeAway + '"]', li);
        if (el && c.score != null) el.textContent = c.score;
      });
    }
  }
  function tick() {
    if (busy || document.visibilityState === "hidden") return;
    var panel = $('section.day[data-date="' + today + '"]');
    if (!panel || panel.hidden) return;
    var need = wanted(panel), lgs = {};
    need.forEach(function (li) { lgs[li.getAttribute("data-lg")] = 1; });
    var keys = Object.keys(lgs).filter(function (k) { return cfg.leagues[k]; });
    if (!keys.length) return;
    busy = true;
    var ymd = today.replace(/-/g, "");
    Promise.all(keys.map(function (k) {
      var L = cfg.leagues[k], q = "dates=" + ymd + "&limit=400";
      for (var p in L.q) q += "&" + encodeURIComponent(p) + "=" + encodeURIComponent(L.q[p]);
      return fetch("https://site.api.espn.com/apis/site/v2/sports/" + L.p + "/scoreboard?" + q, {credentials: "omit"})
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (j) {
          ((j && j.events) || []).forEach(function (ev) {
            var li = panel.querySelector('li.tg[data-id="' + ev.id + '"]');
            if (li) update(li, ev);
          });
        }).catch(function () {});
    })).then(function () { busy = false; }, function () { busy = false; });
  }

  // Pick the panel for "today" in ET (handles a page built before midnight).
  var start = tabs.some(function (t) { return t.getAttribute("data-date") === today; }) ? today : cfg.built;
  select(start);
  setInterval(tick, 90e3);
  document.addEventListener("visibilitychange", function () { if (document.visibilityState === "visible") tick(); });
})();
