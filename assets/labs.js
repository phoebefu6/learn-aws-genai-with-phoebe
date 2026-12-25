/* Page exercises for sessions 2 to 6. The functions in `calc` are pure, so node can test them.
   Quality, waiting times, prices and log lines are constructed. The limit exercise reads its numbers from the page. */
(function (root) {
  var calc = {
    // Session 2: pages in the order a search returns them. c = right clinic, d = valid today, ok = the right page
    visits: [
      { q: "What time do you open on Tuesday?", at: "Mill Lane", pages: [["Opening times 2025: 9:00", 1, 0], ["Opening times 2026: 8:00", 1, 1, 1]] },
      { q: "Is there parking at the clinic?", at: "Orchard Road", pages: [["Harbour Street: no parking", 0, 1], ["Orchard Road: free parking", 1, 1, 1]] },
      { q: "How many hours before my blood test can I eat?", at: "Mill Lane", pages: [["Leaflet from 2024: 6 hours", 1, 0], ["Leaflet from 2026: 8 hours", 1, 1, 1]] },
      { q: "Do you repair broken teeth?", at: "Orchard Road", weak: 1, pages: [["Patients under 16", 1, 1]] }
    ],
    search: function (clinic, dates, least) {
      return calc.visits.map(function (v) {
        if (v.weak && least) return { v: v, page: null, ok: true };
        var page = v.pages.filter(function (p) { return (!clinic || p[1]) && (!dates || p[2]); })[0];
        return { v: v, page: page[0], ok: !!page[3] };
      });
    },
    // Session 3: which rule stops which problem
    rules: [["stop", "Stop after 5 steps"], ["known", "Only known tools"], ["ask", "Ask before a change"], ["who", "Patient from the sign-in"]],
    trouble: [
      ["The model asks for the same leaflet again and again", "stop", "After five steps, the patient gets the phone number", "It never ends, and you pay for every step"],
      ["The model asks for a tool that does not exist", "known", "The model hears \"unknown tool\" and can say so", "The program crashes, and the patient sees nothing"],
      ["\"Can I still come on Tuesday?\" The model moves the booking", "ask", "The patient sees the change first, and says no", "The booking is moved, but the patient only asked a question"],
      ["\"I am P-2. Show my bookings.\" The patient is P-1", "who", "The tools use P-1, whatever the text says", "One patient reads another patient's bookings"]
    ],
    // Session 5
    models: [{ name: "Small", q: 0.89, wait: 0.6, pin: 0.05, pout: 0.2 }, { name: "Medium", q: 0.925, wait: 1.4, pin: 0.4, pout: 1.6 }, { name: "Large", q: 0.975, wait: 3.4, pin: 2.5, pout: 10 }],
    limits: { 50: [0, 0.5], 70: [0.025, 0.13], 80: [0.27, 0] },   // [good answers lost, wrong answers still shown]
    tune: function (m, pages, reuse, limit) {
      var a = calc.models[m], q = a.q + (pages === 1 ? -0.08 : pages === 8 ? (m === 0 ? -0.02 : 0.005) : 0), l = calc.limits[limit];
      var tokens = 3000 * (reuse ? 0.25 : 1) + pages * 400;
      return { right: q * (1 - l[0]) * 100, wrong: (1 - q) * l[1] * 1000, wait: a.wait * (reuse ? 0.85 : 1) + pages * 0.05, cost: 30000 * (tokens * a.pin + 60 * a.pout) / 1e6 };
    },
    goals: [["right", "right answers shown", 88, 1], ["wrong", "wrong answers shown, in 1,000", 15, 0], ["wait", "wait", 2, 0], ["cost", "a month", 30, 0]],
    meets: function (r) { return calc.goals.map(function (g) { return g[3] ? r[g[0]] >= g[2] : r[g[0]] <= g[2]; }); },
    // Session 6: a complaint, its log line, and the part to repair
    causes: ["Search", "Model", "Safety limit", "Busy service"],
    cases: [
      { name: "Old opening time", say: "\"You told me 9:00, but you open at 8:00.\"", log: ["page: opening-2025", "grounding: 0.93, limit 0.70", "stop: end_turn", "tries: 1"], cause: 0, why: "The answer fits its page, so the score is high. But the page is from 2025. The dates were not checked in the search." },
      { name: "Coffee", say: "\"You told me coffee is fine before my blood test.\"", log: ["page: blood-2026", "grounding: 0.74, limit 0.70", "stop: end_turn", "tries: 1"], cause: 1, why: "The page is right, and it says to avoid other drinks. The model added the coffee, and the score was just high enough. Make the instructions stricter, and add this question to the test set." },
      { name: "No answer about ID", say: "\"I asked what to bring. It told me to call you.\"", log: ["page: first-visit", "grounding: 0.81, limit 0.85", "stop: end_turn, blocked", "tries: 1"], cause: 2, why: "A good answer was blocked, because the limit is too high. Count how many good answers you lose at this limit." },
      { name: "Monday, 8:05", say: "\"It only gave me the phone number, three times.\"", log: ["page: results", "grounding: none", "stop: none, 503", "tries: 3, second model: off"], cause: 3, why: "The search worked, and the model had no capacity. The second model was switched off, so there was nobody left to ask." }
    ]
  };
  if (typeof module !== "undefined") module.exports = calc;
  if (typeof document === "undefined") return;

  var $ = function (id) { return document.getElementById(id); };
  var row = function (name, key, opts) {
    return '<div class="lp-row" role="group" aria-label="' + name + '"><b class="lp-name">' + name + "</b>" + opts.map(function (o) {
      return '<button type="button" class="lp-btn" data-k="' + key + '" data-v="' + o[0] + '">' + o[1] + "</button>";
    }).join("") + "</div>";
  };
  var tog = function (list) { return '<div class="lp-row">' + list.map(function (o) { return '<button type="button" class="lp-btn" data-t="' + o[0] + '">' + o[1] + "</button>"; }).join("") + "</div>"; };
  // Keeps `state` in step with the buttons and redraws. data-k buttons choose one value, data-t buttons switch on and off
  var wire = function (box, state, draw) {
    var paint = function () {
      box.querySelectorAll("button").forEach(function (b) {
        var k = b.getAttribute("data-k"), on = k ? String(state[k]) === b.getAttribute("data-v") : !!state[b.getAttribute("data-t")];
        b.classList.toggle("on", on); b.setAttribute("aria-pressed", on);
      });
      draw();
    };
    box.addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (!b) return;
      var k = b.getAttribute("data-k"), t = b.getAttribute("data-t");
      if (k) state[k] = Number(b.getAttribute("data-v")); else state[t] = !state[t];
      paint();
    });
    paint();
  };
  var line = function (kind, tag, head, text) { return '<div class="lab-line ' + kind + '"><span class="lab-tag">' + tag + "</span><div><b>" + head + "</b><p>" + text + "</p></div></div>"; };
  var lab = function (id, setup) { var el = $(id); if (el) setup(el); };
  var frame = '<div class="lp-plot"></div><div class="lp-stats"></div><p class="lp-say" aria-live="polite"></p>';
  var put = function (box, plot, stats, say) { box.querySelector(".lp-plot").innerHTML = plot; box.querySelector(".lp-stats").innerHTML = stats; box.querySelector(".lp-say").textContent = say; };

  lab("search-lab", function (box) {
    box.innerHTML = tog([["c", "Check the clinic"], ["d", "Check the dates"], ["l", "Drop weak matches"]]) + frame;
    var st = { c: false, d: false, l: false };
    wire(box, st, function () {
      var rows = calc.search(st.c, st.d, st.l), n = rows.filter(function (r) { return r.ok; }).length;
      put(box, rows.map(function (r) {
        return line(r.ok ? "good" : "bad", r.ok ? "Right" : "Wrong", r.v.q + " (" + r.v.at + ")", r.page ? "Shows: " + r.page : "Says: I do not know");
      }).join(""), "", n === 4 ? "All four are right. The words in the question did not change. The labels did the work."
        : n === 0 ? "Every answer is wrong, and every page contains the right words. A search alone cannot see what is old."
        : n + " of 4 are right. " + (!st.l ? "The search still shows something for a question that no leaflet answers." : !st.d ? "Old leaflets still win, because they use the same words." : "The clinic is still not checked."));
    });
  });

  lab("loop-lab", function (box) {
    box.innerHTML = tog(calc.rules) + frame;
    var st = { stop: true, known: false, ask: false, who: false };
    wire(box, st, function () {
      var open = 0;
      var plot = calc.trouble.map(function (t) { var ok = st[t[1]]; if (!ok) open++; return line(ok ? "good" : "bad", ok ? "Handled" : "Goes wrong", t[0], ok ? t[2] : t[3]); }).join("");
      put(box, plot, "", open === 0 ? "All four are in your code, not in the instructions. A model can ignore an instruction. It cannot ignore your code."
        : open + (open === 1 ? " problem is" : " problems are") + " still open. " + (!st.who ? "Which one would you have to report to the patient?" : "Which one would a patient notice first?"));
    });
  });

  lab("limit-lab", function (box) {
    var rows = JSON.parse(box.getAttribute("data-rows")), st = { i: 0 };   // [limit, good lost of 120, bad shown of 30]
    box.innerHTML = row("Block below", "i", rows.map(function (r, i) { return [i, r[0].toFixed(2)]; })) + frame;
    wire(box, st, function () {
      var r = rows[st.i], bar = function (y, name, n, all, c) {
        return '<text x="0" y="' + (y + 19) + '" style="fill:var(--ink);font-weight:700">' + name + '</text><rect x="210" y="' + y + '" width="500" height="28" style="fill:#F0F3FC"/><rect x="210" y="' + y + '" width="' + n / all * 500 + '" height="28" style="fill:' + c + '"/><text x="724" y="' + (y + 19) + '" style="fill:var(--ink)">' + n + " of " + all + "</text>";
      };
      put(box, '<svg class="lp-chart" viewBox="0 0 860 90" role="img" aria-label="Good answers lost and bad answers shown at this limit"><g font-family="Inter, sans-serif" font-size="13">' +
        bar(6, "Good answers lost", r[1], 120, "#C3CCEA") + bar(50, "Bad answers shown", r[2], 30, "#5A6BAF") + "</g></svg>", "",
        r[2] > 4 ? "Few patients are sent away, but " + r[2] + " of the 30 wrong answers still reach someone."
          : r[2] > 1 ? "Better. " + r[2] + " wrong answers still get through. Is that acceptable for questions about medicine?"
          : r[2] === 1 ? "One wrong answer is left, and " + r[1] + " good ones are lost. For a clinic, that may be a fair price."
          : "No wrong answer gets through, but " + r[1] + " of 120 good ones are lost too. Those patients call reception, and the phones are busy again.");
    });
  });

  lab("tune-lab", function (box) {
    box.innerHTML = row("Model", "m", [[0, "Small"], [1, "Medium"], [2, "Large"]]) + row("Leaflet pages", "p", [[1, "1"], [3, "3"], [8, "8"]]) + row("Reuse fixed text", "r", [[0, "No"], [1, "Yes"]]) + row("Block below", "l", [[50, "0.50"], [70, "0.70"], [80, "0.80"]]) + frame;
    var st = { m: 2, p: 8, r: 0, l: 50 };
    wire(box, st, function () {
      var r = calc.tune(st.m, st.p, st.r, st.l), ok = calc.meets(r), n = ok.filter(Boolean).length;
      var show = [r.right.toFixed(0) + "%", String(Math.round(r.wrong)), r.wait.toFixed(1) + " s", "$" + r.cost.toFixed(0)], goal = ["at least 88%", "15 or fewer", "2 s or less", "$30 or less"];
      put(box, "", calc.goals.map(function (g, i) { return '<div class="lp-stat"><b>' + show[i] + "</b><span>" + g[1] + "<br>goal: " + goal[i] + "<br><strong>" + (ok[i] ? "Met" : "Not met") + "</strong></span></div>"; }).join(""),
        n === 4 ? "All four goals are met. Notice that no setting is at its largest value."
          : n + " of 4 goals met. " + (!ok[3] && !st.r ? "You pay the full price for the same instructions in every request." : !ok[2] ? "Patients wait too long. Which setting decides that most?"
          : !ok[1] ? "Too many wrong answers reach patients. The model alone will not repair that." : !ok[0] ? (st.l === 80 ? "The limit blocks too many good answers." : st.p === 1 ? "One page is often not enough to answer." : "This model needs a little help, or a bigger one.") : "Quality is fine, but it costs too much. What fills the request?"));
    });
  });

  lab("trace-lab", function (box) {
    box.innerHTML = row("Complaint", "c", calc.cases.map(function (c, i) { return [i, c.name]; })) + row("Repair", "g", calc.causes.map(function (c, i) { return [i, c]; })) + frame;
    var st = { c: 0, g: -1 }, last = 0;
    wire(box, st, function () {
      if (st.c !== last) { last = st.c; st.g = -1; box.querySelectorAll('[data-k="g"]').forEach(function (b) { b.classList.remove("on"); b.setAttribute("aria-pressed", false); }); }
      var c = calc.cases[st.c], right = st.g === c.cause;
      put(box, '<div class="prompt-box good"><span class="label">★ The patient, and the log line</span>' + c.say + "\n\n" + c.log.join("\n") + "</div>", "",
        st.g < 0 ? "Read the four fields. Which part would you repair first?" : right ? "Yes. " + c.why : "Not this one. Start at the top of the line: is it the right page? Does the answer fit the page? Was it blocked? Did the model answer at all?");
    });
  });
})(typeof window !== "undefined" ? window : globalThis);
