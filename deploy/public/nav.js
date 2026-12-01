// Shared site menu — included by every page with <script src="nav.js"></script> right after <body>.
(function () {
  var items = [
    ["index.html", "🎬 The Render"],
    ["prerequisites.html", "🧰 Prerequisites"],
    ["template.html", "📋 Use as Template"],
    ["media/template-demo.mp4", "▶ Template demo"],
    ["https://github.com/rifaterdemsahin/hand-drawn-animations", "GitHub ↗"]
  ];
  var here = location.pathname.split("/").pop() || "index.html";
  var html = '<nav class="site"><div class="wrap"><a class="brand" href="index.html">✏️ Hand-Drawn Shorts</a>';
  items.forEach(function (it) {
    html += '<a class="item' + (it[0] === here ? ' active' : '') + '" href="' + it[0] + '">' + it[1] + '</a>';
  });
  document.write(html + "</div></nav>");
})();
