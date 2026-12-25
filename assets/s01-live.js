/* Choose a model by rules. choose() is pure, so node can test it. The numbers are the drill's results, and they are constructed. */
(function (root) {
  var MODELS = [
    { name: "Small", right: 36, urgent: 8, wait: 0.6, cost: 0.76 },
    { name: "Medium", right: 37, urgent: 10, wait: 1.4, cost: 6.54 },
    { name: "Large", right: 39, urgent: 10, wait: 3.4, cost: 62.70 }
  ];
  function choose(all, urgent, wait) {
    var rows = MODELS.map(function (m) {
      var why = [];
      if (m.right < all / 100 * 40) why.push("too many wrong");
      if (urgent && m.urgent < 10) why.push((10 - m.urgent) + " urgent ones wrong");
      if (m.wait > wait) why.push("too slow");
      return { m: m, why: why };
    });
    var ok = rows.filter(function (r) { return !r.why.length; }).sort(function (a, b) { return a.m.cost - b.m.cost; });
    return { rows: rows, pick: ok.length ? ok[0].m.name : null };
  }
  if (typeof module !== "undefined") module.exports = { choose: choose, MODELS: MODELS };
  if (typeof document === "undefined") return;
  var box = document.getElementById("model-lab");
  if (!box) return;
  var st = { all: 80, urgent: 0, wait: 4 };
  var row = function (name, key, list) {
    return '<div class="lp-row" role="group" aria-label="' + name + '"><b class="lp-name">' + name + "</b>" + list.map(function (o) {
      return '<button type="button" class="lp-btn" data-k="' + key + '" data-v="' + o[0] + '">' + o[1] + "</button>";
    }).join("") + "</div>";
  };
  box.innerHTML = row("Right answers", "all", [[80, "80%"], [90, "90%"], [95, "95%"]]) + row("Urgent ones", "urgent", [[0, "No extra rule"], [1, "All 10 right"]]) +
    row("Longest wait", "wait", [[4, "4 s"], [2, "2 s"]]) + '<div class="lp-plot"></div><p class="lp-say" aria-live="polite"></p>';
  function say(r) {
    if (!r.pick) return "No model meets all three rules. Now it is a decision for people: which rule can move, and who agrees to that?";
    if (r.pick === "Small") return "The small model wins on price. But it offers an appointment to a man with signs of a stroke. Your rules did not ask about that.";
    if (r.pick === "Medium") return "The medium model is the cheapest one that passes. It still gets 3 of 40 wrong, so read those three before you go on.";
    return "Only the large model has so few wrong answers. It costs about " + Math.round(MODELS[2].cost / MODELS[1].cost) + " times as much as the medium one, for two more right answers in 40.";
  }
  function draw() {
    var r = choose(st.all, st.urgent, st.wait);
    box.querySelectorAll("button").forEach(function (b) {
      var on = Number(b.getAttribute("data-v")) === st[b.getAttribute("data-k")];
      b.classList.toggle("on", on); b.setAttribute("aria-pressed", on);
    });
    var s = '<svg class="lp-chart" viewBox="0 0 860 236" role="img" aria-label="Right answers, urgent answers, wait and cost for three models"><g font-family="Inter, sans-serif" font-size="13" style="fill:var(--ink)">';
    ["Model", "Right, of 40", "Urgent, of 10", "Wait", "A month", "Your rules say"].forEach(function (h, i) { s += '<text x="' + [0, 90, 380, 490, 560, 660][i] + '" y="16" font-weight="700">' + h + "</text>"; });
    r.rows.forEach(function (x, i) {
      var y = 34 + i * 60, on = x.m.name === r.pick, w = x.m.right / 40 * 200;
      s += '<rect x="0" y="' + y + '" width="860" height="50" rx="8" style="fill:' + (on ? "#E6F8F0" : "#F0F3FC") + '"/>' +
        '<text x="12" y="' + (y + 30) + '" font-weight="800">' + x.m.name + '</text><rect x="90" y="' + (y + 15) + '" width="' + w + '" height="20" style="fill:' + (on ? "#5A6BAF" : "#C3CCEA") + '"/><text x="' + (100 + w) + '" y="' + (y + 30) + '">' + x.m.right + "</text>" +
        '<text x="380" y="' + (y + 30) + '">' + x.m.urgent + '</text><text x="490" y="' + (y + 30) + '">' + x.m.wait.toFixed(1) + ' s</text><text x="560" y="' + (y + 30) + '">$' + x.m.cost.toFixed(2) + "</text>";
      if (on) s += '<text x="660" y="' + (y + 30) + '" font-weight="800">Choose this one</text>';
      else if (!x.why.length) s += '<text x="660" y="' + (y + 30) + '">passes, but costs more</text>';
      else x.why.forEach(function (t, k) { s += '<text x="660" y="' + (y + 30 + (k - (x.why.length - 1) / 2) * 15) + '">' + t + "</text>"; });
    });
    box.querySelector(".lp-plot").innerHTML = s + '<text x="0" y="230" style="fill:var(--muted)">Wait: 38 of the 40 answers came within about this time. Cost: 30,000 questions a month.</text></g></svg>';
    box.querySelector(".lp-say").textContent = say(r);
  }
  box.addEventListener("click", function (e) {
    var b = e.target.closest("button");
    if (!b) return;
    st[b.getAttribute("data-k")] = Number(b.getAttribute("data-v"));
    draw();
  });
  draw();
})(typeof window !== "undefined" ? window : globalThis);
