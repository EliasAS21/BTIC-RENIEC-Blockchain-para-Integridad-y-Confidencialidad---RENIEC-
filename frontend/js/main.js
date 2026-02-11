// js/main.js
(function() {
  const form = document.getElementById('loginForm');
  if (!form) return;

  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;
    const btn = form.querySelector('button[type="submit"]');
    const errorDiv = document.getElementById('errorMessage');

    errorDiv.style.display = 'none';

    const originalHTML = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = '<span class="loading"></span> Iniciando...';

    try {
      const res = await apiRequest('/api/auth/login', 'POST', { email, password });
      if (res && res.success) {
        setUsuario({
          id: res.usuario.id,
          nombre: res.usuario.nombre,
          email: res.usuario.email,
          rol: res.rol
        });
        if (res.rol === 'ciudadano') {
          window.location.href = 'ciudadano.html';
        } else if (res.rol === 'entidad') {
          window.location.href = 'entidad.html';
        } else if (res.rol === 'auditor') {
          window.location.href = 'auditor.html';
        } else {
          throw new Error('Rol no soportado');
        }
      } else {
        throw new Error((res && res.mensaje) || 'Credenciales inválidas');
      }
    } catch (err) {
      errorDiv.textContent = err.message || 'Error al iniciar sesión';
      errorDiv.style.display = 'block';
    } finally {
      btn.disabled = false;
      btn.innerHTML = originalHTML;
    }
  });
})();
