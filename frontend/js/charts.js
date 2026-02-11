// js/charts.js
(function() {
  function drawBarChart(canvas, labels, values, options = {}) {
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const dpr = window.devicePixelRatio || 1;
    const width = canvas.clientWidth || 600;
    const height = canvas.clientHeight || 300;
    canvas.width = width * dpr;
    canvas.height = height * dpr;
    ctx.scale(dpr, dpr);

    ctx.clearRect(0, 0, width, height);

    const padding = 40;
    const chartW = width - padding * 2;
    const chartH = height - padding * 2;
    const maxVal = Math.max(1, Math.max(...values));
    const barCount = values.length;
    const gap = 12;
    const barW = Math.max(10, (chartW - gap * (barCount - 1)) / barCount);

    // axes
    ctx.strokeStyle = '#e5e7eb';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(padding, padding);
    ctx.lineTo(padding, height - padding);
    ctx.lineTo(width - padding, height - padding);
    ctx.stroke();

    // bars
    const baseX = padding;
    const baseY = height - padding;
    const colors = options.colors || ['#3b82f6'];
    ctx.fillStyle = colors[0];

    labels.forEach((label, i) => {
      const val = values[i];
      const barH = (val / maxVal) * chartH;
      const x = baseX + i * (barW + gap);
      const y = baseY - barH;
      ctx.fillRect(x, y, barW, barH);

      // label
      ctx.fillStyle = '#374151';
      ctx.font = '12px system-ui, -apple-system, Segoe UI, Roboto, Arial';
      ctx.textAlign = 'center';
      ctx.fillText(String(label).slice(0, 12), x + barW / 2, baseY + 16);

      // value
      ctx.fillStyle = '#1f2937';
      ctx.fillText(val, x + barW / 2, y - 6);
      ctx.fillStyle = colors[0];
    });

    // title
    if (options.title) {
      ctx.fillStyle = '#1f2937';
      ctx.font = '14px 600 system-ui, -apple-system, Segoe UI, Roboto, Arial';
      ctx.textAlign = 'left';
      ctx.fillText(options.title, padding, padding - 10);
    }
  }

  function renderChart(accesosPorEntidad) {
    // ciudadano.html -> #chartAccesos
    const canvas = document.getElementById('chartAccesos');
    if (!canvas || !accesosPorEntidad) return;
    const labels = Object.keys(accesosPorEntidad);
    const values = Object.values(accesosPorEntidad);
    drawBarChart(canvas, labels, values, { colors: ['#1e40af'] });
  }

  function renderChartEntidades(accesosPorEntidad) {
    // auditor.html -> #chartEntidades
    const canvas = document.getElementById('chartEntidades');
    if (!canvas || !accesosPorEntidad) return;
    const labels = Object.keys(accesosPorEntidad);
    const values = Object.values(accesosPorEntidad);
    drawBarChart(canvas, labels, values, { colors: ['#10b981'] });
  }

  window.renderChart = renderChart;
  window.renderChartEntidades = renderChartEntidades;
})();
