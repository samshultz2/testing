// Practice paper score trend: one line per subject (out of 100), one paper type at a time.
// Used on the student's practice paper page and the staff Student activity page.
(function(){
  var src = document.getElementById('ppTrendData'), el = document.getElementById('ppTrend'), bar = document.getElementById('ppTrendKinds');
  if (!src || !el || !window.Chart) return;
  var rows = JSON.parse(src.textContent), who = el.getAttribute('data-who') || 'your', NAMES = {'full': 'Full UTME', 'half': '1 hour', 'quick': '35 min'};
  var COLS = ['#4f46e5', '#0d9488', '#d97706', '#db2777', '#2563eb', '#16a34a'], chart = null;
  var kinds = ['full', 'half', 'quick'].filter(function(k){ return rows.filter(function(r){ return r.kind === k; }).length; });
  var cur = kinds.slice().sort(function(a, b){ return rows.filter(function(r){ return r.kind === b; }).length - rows.filter(function(r){ return r.kind === a; }).length; })[0];
  function draw(){
    var rs = rows.filter(function(r){ return r.kind === cur; }), subs = [];
    rs.forEach(function(r){ Object.keys(r.subjects).forEach(function(n){ if (subs.indexOf(n) < 0) subs.push(n); }); });
    bar.innerHTML = kinds.map(function(k){ return '<button type="button" role="tab" aria-selected="' + (k === cur) + '" data-k="' + k + '" class="' + (k === cur ? 'on' : '') + '">' + NAMES[k] + ' (' + rows.filter(function(r){ return r.kind === k; }).length + ')</button>'; }).join('');
    if (chart) chart.destroy();
    chart = new Chart(el, {type: 'line', data: {labels: rs.map(function(r){ return r.label; }),
      datasets: subs.map(function(n, i){ return {label: n, data: rs.map(function(r){ return n in r.subjects ? r.subjects[n] : null; }), borderColor: COLS[i % COLS.length], backgroundColor: COLS[i % COLS.length], tension: 0, spanGaps: true, pointRadius: 3}; })},
      options: {maintainAspectRatio: false, scales: {y: {min: 0, max: 100, ticks: {stepSize: 25}}}, plugins: {legend: {position: 'bottom', labels: {boxWidth: 10, font: {size: 11}}}}}});
    document.getElementById('ppTrendNote').textContent = rs.length < 2 ? (who === 'your' ? 'Sit another ' + NAMES[cur] + ' paper to see a line.' : 'Only one ' + NAMES[cur] + ' paper so far.') : 'Each subject out of 100. One paper type at a time, so a 35-minute score isn\'t compared with a 2-hour one.';
  }
  bar.addEventListener('click', function(e){ var b = e.target.closest('[data-k]'); if (b) { cur = b.getAttribute('data-k'); draw(); } });
  draw();
})();
