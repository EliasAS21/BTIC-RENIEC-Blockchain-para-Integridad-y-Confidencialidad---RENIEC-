// js/api.js
(function() {
  const BASE_URL = 'http://127.0.0.1:5000';

  async function apiRequest(path, method = 'GET', data = null) {
    const options = {
      method,
      headers: {
        'Content-Type': 'application/json'
      },
      credentials: 'include'
    };

    if (data) {
      options.body = JSON.stringify(data);
    }

    const res = await fetch(`${BASE_URL}${path}`, options);
    let payload = null;
    try {
      payload = await res.json();
    } catch (_) {
      // respuesta no JSON
    }

    if (!res.ok) {
      const message = (payload && (payload.mensaje || payload.error)) || `Error HTTP ${res.status}`;
      throw new Error(message);
    }

    return payload;
  }

  function setUsuario(usuario) {
    localStorage.setItem('usuario', JSON.stringify(usuario));
  }

  function getUsuario() {
    try {
      return JSON.parse(localStorage.getItem('usuario'));
    } catch (_) {
      return null;
    }
  }

  async function logout() {
    try {
      await apiRequest('/api/auth/logout', 'POST');
    } catch (_) {
      // ignorar errores de logout
    }
    localStorage.removeItem('usuario');
    window.location.href = 'index.html';
  }

  // Exponer globalmente
  window.apiRequest = apiRequest;
  window.setUsuario = setUsuario;
  window.getUsuario = getUsuario;
  window.logout = logout;
})();
