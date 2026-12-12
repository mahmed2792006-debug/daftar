(function () {
  "use strict";

  var AR_DIGITS = "٠١٢٣٤٥٦٧٨٩";

  function norm(s) {
    return (s || "")
      .toLowerCase()
      .replace(/[\u064B-\u0652\u0670\u0640\u06D6-\u06ED]/g, "")
      .replace(/[أإآٱ]/g, "ا")
      .replace(/ى/g, "ي")
      .replace(/ة/g, "ه")
      .replace(/[٠-٩]/g, function (d) { return String(AR_DIGITS.indexOf(d)); })
      .replace(/[ًٌٍَُِّْ]/g, "")
      .replace(/\s+/g, " ")
      .trim();
  }

  function arNum(n) {
    return String(n).replace(/[0-9]/g, function (d) { return AR_DIGITS[+d]; });
  }

  var input = document.getElementById("q");
  var grid = document.getElementById("grid");
  var nores = document.getElementById("noresults");
  var count = document.getElementById("count");

  if (input && grid) {
    var cards = Array.prototype.slice.call(grid.querySelectorAll("[data-s]"));
    var label = grid.getAttribute("data-label") || "منتج";

    var apply = function (raw, push) {
      var q = norm(raw);
      var shown = 0;
      cards.forEach(function (card) {
        var hit = !q || norm(card.getAttribute("data-s")).indexOf(q) !== -1;
        card.hidden = !hit;
        if (hit) shown++;
      });
      if (nores) nores.hidden = !(q && shown === 0);
      if (count) {
        if (!q) count.textContent = "";
        else if (shown === 0) count.textContent = "مفيش نتائج";
        else count.textContent = arNum(shown) + (shown === 1 ? " نتيجة" : " نتائج");
      }
      if (push && window.history && history.replaceState) {
        var url = location.pathname + (q ? "?q=" + encodeURIComponent(raw) : "") + location.hash;
        history.replaceState(null, "", url);
      }
    };

    var initial = new URLSearchParams(location.search).get("q") || "";
    if (initial) {
      input.value = initial;
      apply(initial, false);
    }

    var timer = null;
    input.addEventListener("input", function () {
      clearTimeout(timer);
      var v = input.value;
      timer = setTimeout(function () { apply(v, true); }, 110);
    });

    var form = input.form;
    if (form) {
      form.addEventListener("submit", function (ev) {
        ev.preventDefault();
        apply(input.value, true);
        input.blur();
      });
    }
    var clearBtn = document.getElementById("qclear");
    if (clearBtn) {
      clearBtn.addEventListener("click", function () {
        input.value = "";
        apply("", true);
        input.focus();
      });
    }
  }

  // keep the current section's chip in view on narrow screens
  var activeChip = document.querySelector(".chips .chip.on");
  if (activeChip && activeChip.scrollIntoView) {
    activeChip.scrollIntoView({ block: "nearest", inline: "center" });
  }

  // product gallery
  document.querySelectorAll("[data-gallery]").forEach(function (g) {
    var main = g.querySelector(".mainimg img");
    if (!main) return;
    g.querySelectorAll(".thumbs button").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var img = btn.querySelector("img");
        if (!img) return;
        main.src = img.getAttribute("data-full") || img.src;
        main.alt = img.alt;
        g.querySelectorAll(".thumbs button").forEach(function (b) { b.classList.remove("on"); });
        btn.classList.add("on");
      });
    });
  });

  // copy the vodafone number
  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var text = btn.getAttribute("data-copy");
      var done = function () {
        var old = btn.textContent;
        btn.textContent = "اتنسخ ✓";
        setTimeout(function () { btn.textContent = old; }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, done);
      } else {
        var ta = document.createElement("textarea");
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        try { document.execCommand("copy"); } catch (e) {}
        document.body.removeChild(ta);
        done();
      }
    });
  });
})();
