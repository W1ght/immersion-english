(function () {
  "use strict";
  var root = document.documentElement;

  /* ---------- 打开时跳到 #锚点 ---------- */
  // 浏览器自带的跳转可能被字体加载等布局变化打断，这里显式再跳一次
  var userScrolled = false;
  function jumpToHash() {
    if (!location.hash || userScrolled) return;
    var el = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (el) el.scrollIntoView({ block: "start", behavior: "instant" });
  }
  jumpToHash();
  addEventListener("load", jumpToHash);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(jumpToHash);
  ["wheel", "touchmove", "keydown"].forEach(function (t) {
    addEventListener(t, function () { userScrolled = true; }, { passive: true, once: true });
  });
  // 首次定位完成后再开平滑滚动
  setTimeout(function () { root.classList.add("smooth"); }, 600);

  /* ---------- 主题：浅色 / 深色 / 跟随系统 ---------- */
  var mq = matchMedia("(prefers-color-scheme: dark)");
  var modeBtns = document.querySelectorAll(".segmented [data-mode]");
  function applyTheme(mode) {
    root.dataset.themeMode = mode;
    var dark = mode === "dark" || (mode === "system" && mq.matches);
    root.dataset.theme = dark ? "dark" : "light";
    modeBtns.forEach(function (b) { b.setAttribute("aria-checked", b.dataset.mode === mode ? "true" : "false"); });
  }
  applyTheme(localStorage.getItem("theme") || "system");
  mq.addEventListener("change", function () {
    if ((localStorage.getItem("theme") || "system") === "system") applyTheme("system");
  });
  modeBtns.forEach(function (b) {
    b.addEventListener("click", function () {
      localStorage.setItem("theme", b.dataset.mode);
      root.classList.add("theme-anim");
      applyTheme(b.dataset.mode);
      setTimeout(function () { root.classList.remove("theme-anim"); }, 400);
    });
  });

  /* ---------- 窄屏抽屉 ---------- */
  var drawerBtn = document.getElementById("drawer-btn");
  function setDrawer(open) {
    document.body.classList.toggle("drawer-open", open);
    drawerBtn.setAttribute("aria-expanded", String(open));
  }
  drawerBtn.addEventListener("click", function () { setDrawer(!document.body.classList.contains("drawer-open")); });
  document.querySelectorAll("[data-close-drawer]").forEach(function (el) { el.addEventListener("click", function () { setDrawer(false); }); });
  document.getElementById("drawer-nav").addEventListener("click", function (e) {
    if (e.target.closest("a") && innerWidth < 1000) setDrawer(false);
  });

  /* ---------- 树状目录：展开 / 折叠 + 跟随滚动 ---------- */
  var nav = document.getElementById("drawer-nav");
  function setOpen(node, open) {
    node.classList.toggle("open", open);
    var t = node.querySelector(":scope > .row > .twisty");
    if (t) t.setAttribute("aria-expanded", String(open));
  }
  // 手动展开的节点记为“固定”，滚动离开时不会被自动收起
  nav.addEventListener("click", function (e) {
    var t = e.target.closest(".twisty");
    if (!t) return;
    var node = t.closest(".node");
    var open = !node.classList.contains("open");
    setOpen(node, open);
    node.dataset.pinned = open ? "1" : "";
    if (!open) autoOpened.delete(node);
  });

  var links = Array.prototype.slice.call(nav.querySelectorAll(".row > a"));
  var targets = links.map(function (a) { return document.getElementById(decodeURIComponent(a.hash.slice(1))); });
  var autoOpened = new Set();
  var current = -1;
  function ancestors(el) {
    var out = [], n = el.closest(".node");
    while (n) { out.push(n); n = n.parentElement.closest(".node"); }
    return out;
  }
  function updateNav() {
    var line = 32, active = 0;
    for (var i = 0; i < targets.length; i++) {
      if (targets[i] && targets[i].getBoundingClientRect().top <= line) active = i;
    }
    if (active === current) return;
    current = active;
    var link = links[active];
    var path = ancestors(link);
    nav.querySelectorAll(".row.is-active").forEach(function (r) { r.classList.remove("is-active"); });
    nav.querySelectorAll(".node.in-path").forEach(function (n) { n.classList.remove("in-path"); });
    link.parentElement.classList.add("is-active");
    path.forEach(function (n) { n.classList.add("in-path"); });
    // 展开当前位置的上级，收起之前自动展开、现在已离开的节点
    var keep = new Set(path.slice(1));
    autoOpened.forEach(function (n) {
      if (!keep.has(n) && !n.dataset.pinned) { setOpen(n, false); autoOpened.delete(n); }
    });
    keep.forEach(function (n) {
      if (!n.classList.contains("open")) { setOpen(n, true); autoOpened.add(n); }
    });
    // 让当前项保持在侧边栏可视范围内
    setTimeout(function () {
      var r = link.getBoundingClientRect(), nr = nav.getBoundingClientRect();
      if (r.top < nr.top + 32 || r.bottom > nr.bottom - 32) {
        nav.scrollTo({ top: nav.scrollTop + (r.top - nr.top) - nr.height / 3, behavior: "smooth" });
      }
    }, 380);
  }
  addEventListener("scroll", updateNav, { passive: true });
  updateNav();

  /* ---------- 搜索 ---------- */
  var dialog = document.getElementById("search");
  var input = document.getElementById("search-q");
  var results = document.getElementById("search-results");
  var activeIdx = 0;

  function openSearch() {
    setDrawer(false);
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
      } else if (e.key === "Escape") {
        setDrawer(false);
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
      var chapters = idx.filter(function (e) { return e.t === e.p; });
      results.innerHTML = '<p class="result-hint">章节</p>' + chapters.map(function (e) {
        return '<a class="result" href="' + e.u + '"><strong>' + esc(e.t) + "</strong><span>" + esc(e.x.slice(0, 60)) + "</span></a>";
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
      results.innerHTML = '<p class="result-empty">没有找到“' + esc(input.value) + "”相关内容</p>";
      return;
    }
    results.innerHTML = scored.slice(0, 20).map(function (s) {
      var e = s[1];
      return '<a class="result" href="' + e.u + '"><small>' + esc(e.p) + "</small><strong>" + highlight(e.t, terms) +
        "</strong><span>" + highlight(snippet(e.x, terms), terms) + "</span></a>";
    }).join("");
    markActive(results.querySelectorAll(".result"));
  }
  input.addEventListener("input", runSearch);
  results.addEventListener("click", function (e) {
    if (e.target.closest(".result")) closeSearch();
  });
})();
