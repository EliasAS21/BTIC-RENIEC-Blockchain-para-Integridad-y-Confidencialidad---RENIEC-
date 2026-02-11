// js/blockchain.js
(function() {
  function renderBlockchain(cadena) {
    const container = document.getElementById('blockchainViewer');
    if (!container) return;

    if (!Array.isArray(cadena) || cadena.length === 0) {
      container.innerHTML = '<p class="no-data">No hay bloques en la cadena</p>';
      return;
    }

    container.innerHTML = cadena.map(b => `
      <div class="block">
        <div class="block-header">
          <span class="block-index">#${b.index}</span>
          <span class="block-timestamp">${new Date(b.timestamp).toLocaleString('es-PE')}</span>
        </div>
        <div class="block-data">
          <pre>${escapeHTML(JSON.stringify(b.data, null, 2))}</pre>
        </div>
        <div class="block-hash"><strong>Prev:</strong> ${b.hash_anterior}</div>
        <div class="block-hash"><strong>Hash:</strong> ${b.hash}</div>
      </div>
    `).join('');
  }

  function escapeHTML(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  window.renderBlockchain = renderBlockchain;
})();
