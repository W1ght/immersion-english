(function () {
  "use strict";
  var root = document.documentElement;

  /* ---------- 主题：浅色 / 深色 / 跟随系统 ---------- */
  var mq = matchMedia("(prefers-color-scheme: dark)");
  function applyTheme(mode) {
    root.dataset.themeMode = mode;
    var dark = mode === "dark" || (mode === "system" && mq.matches);
    root.dataset.theme = dark ? "dark" : "light";
    document.querySelectorAll("#theme-list [data-mode]").forEach(function (b) {
      b.setAttribute("aria-checked", b.dataset.mode === mode ? "true" : "false");
    });
  }
  applyTheme(localStorage.getItem("theme") || "system");
  mq.addEventListener("change", function () {
    if ((localStorage.getItem("theme") || "system") === "system") applyTheme("system");
  });

  var themeBtn = document.getElementById("theme-btn");
  var themeList = document.getElementById("theme-list");
  function closeMenu() {
    themeList.hidden = true;
    themeBtn.setAttribute("aria-expanded", "false");
  }
  themeBtn.addEventListener("click", function (e) {
    e.stopPropagation();
    var open = themeList.hidden;
    themeList.hidden = !open;
    themeBtn.setAttribute("aria-expanded", String(open));
  });
  themeList.addEventListener("click", function (e) {
    var b = e.target.closest("[data-mode]");
    if (!b) return;
    localStorage.setItem("theme", b.dataset.mode);
    root.classList.add("theme-anim");
    applyTheme(b.dataset.mode);
    setTimeout(function () { root.classList.remove("theme-anim"); }, 400);
    closeMenu();
  });
  document.addEventListener("click", function (e) {
    if (!themeList.hidden && !e.target.closest(".theme-menu")) closeMenu();
  });

  /* ---------- 顶栏滚动阴影 ---------- */
  var topbar = document.querySelector(".topbar");
  function onScroll() { topbar.classList.toggle("scrolled", scrollY > 8); }
  addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- 目录高亮 ---------- */
  var tocLinks = Array.prototype.slice.call(document.querySelectorAll(".toc-link"));
  if (tocLinks.length) {
    var targets = tocLinks.map(function (a) { return document.getElementById(decodeURIComponent(a.hash.slice(1))); });
    var current = null;
    function updateToc() {
      var y = 120, active = 0;
      for (var i = 0; i < targets.length; i++) {
        if (targets[i] && targets[i].getBoundingClientRect().top <= y) active = i;
      }
      if (current === active) return;
      current = active;
      tocLinks.forEach(function (a, i) { a.classList.toggle("is-active", i === active); });
      var box = document.querySelector(".toc-links");
      var link = tocLinks[active];
      if (box && link && box.scrollHeight > box.clientHeight) {
        var top = link.offsetTop - box.clientHeight / 2;
        box.scrollTo({ top: top, behavior: "smooth" });
      }
    }
    addEventListener("scroll", updateToc, { passive: true });
    updateToc();
    // 窄屏：点击目录项后收起
    tocLinks.forEach(function (a) {
      a.addEventListener("click", function () {
        if (innerWidth < 1000) { var d = document.querySelector(".toc-box"); if (d) d.open = false; }
      });
    });
    if (innerWidth < 1000) { var d = document.querySelector(".toc-box"); if (d) d.open = false; }
  }

  /* ---------- 搜索 ---------- */
  var dialog = document.getElementById("search");
  var input = document.getElementById("search-q");
  var results = document.getElementById("search-results");
  var activeIdx = 0;

  function openSearch() {
    dialog.hidden = false;
    document.body.classList.add("no-scroll");
    requestAnimationFrame(function () { dialog.classList.add("open"); input.focus(); input.select(); });
    runSearch();
  }
  function closeSearch() {
    dialog.classList.remove("open");
    document.body.classList.remove("no-scroll");
    setTimeout(function () { dialog.hidden = true; }, 180);
  }
  document.querySelectorAll("[data-open-search]").forEach(function (b) { b.addEventListener("click", openSearch); });
  document.querySelectorAll("[data-close-search]").forEach(function (b) { b.addEventListener("click", closeSearch); });

  document.addEventListener("keydown", function (e) {
    var typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName);
    if (dialog.hidden) {
      if ((e.key === "/" && !typing) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k")) {
        e.preventDefault();
        openSearch();
      }
      return;
    }
    if (e.key === "Escape") closeSearch();
    var items = results.querySelectorAll(".result");
    if (!items.length) return;
    if (e.key === "ArrowDown" || e.key === "ArrowUp") {
      e.preventDefault();
      activeIdx = (activeIdx + (e.key === "ArrowDown" ? 1 : -1) + items.length) % items.length;
      markActive(items);
    } else if (e.key === "Enter") {
      e.preventDefault();
      items[activeIdx].click();
    }
  });

  function markActive(items) {
    items.forEach(function (el, i) { el.classList.toggle("is-active", i === activeIdx); });
    if (items[activeIdx]) items[activeIdx].scrollIntoView({ block: "nearest" });
  }

  function esc(s) {
    return s.replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; });
  }
  function highlight(text, terms) {
    var out = esc(text);
    terms.forEach(function (t) {
      if (!t) return;
      var re = new RegExp("(" + esc(t).replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")", "gi");
      out = out.replace(re, "<mark>$1</mark>");
    });
    return out;
  }
  function snippet(text, terms) {
    var lower = text.toLowerCase(), pos = -1;
    for (var i = 0; i < terms.length && pos < 0; i++) pos = lower.indexOf(terms[i]);
    if (pos < 0) return text.slice(0, 90);
    var start = Math.max(0, pos - 30);
    return (start > 0 ? "…" : "") + text.slice(start, start + 100) + (start + 100 < text.length ? "…" : "");
  }

  function runSearch() {
    var idx = window.SEARCH_INDEX || [];
    var q = input.value.trim().toLowerCase();
    activeIdx = 0;
    if (!q) {
      var seen = {};
      var chapters = idx.filter(function (e) { if (seen[e.p]) return false; seen[e.p] = 1; return e.u.indexOf("#") < 0; });
      results.innerHTML = '<p class="result-hint">章节</p>' + chapters.map(function (e) {
        return '<a class="result" href="' + e.u + '"><strong>' + esc(e.t) + '</strong><span>' + esc(e.x.slice(0, 60)) + '</span></a>';
      }).join("");
      markActive(results.querySelectorAll(".result"));
      return;
    }
    var terms = q.split(/\s+/).filter(Boolean);
    var scored = [];
    idx.forEach(function (e) {
      var t = e.t.toLowerCase(), x = e.x.toLowerCase(), score = 0;
      for (var i = 0; i < terms.length; i++) {
        var inT = t.indexOf(terms[i]) >= 0, inX = x.indexOf(terms[i]) >= 0;
        if (!inT && !inX) return;
        score += (inT ? 10 : 0) + (inX ? 1 : 0);
      }
      scored.push([score, e]);
    });
    scored.sort(function (a, b) { return b[0] - a[0]; });
    if (!scored.length) {
      results.innerHTML = '<p class="result-empty">没有找到“' + esc(input.value) + '”相关内容</p>';
      return;
    }
    results.innerHTML = scored.slice(0, 20).map(function (s) {
      var e = s[1];
      return '<a class="result" href="' + e.u + '"><small>' + esc(e.p) + '</small><strong>' + highlight(e.t, terms) +
        '</strong><span>' + highlight(snippet(e.x, terms), terms) + "</span></a>";
    }).join("");
    markActive(results.querySelectorAll(".result"));
  }
  input.addEventListener("input", runSearch);
  results.addEventListener("click", function (e) {
    if (e.target.closest(".result")) closeSearch();
  });
})();
