/**
 * PetCare Cloud - Frontend Desacoplado
 * Evaluación Parcial N°4: Arquitectura en la Nube y Microservicios (AWS)
 * Manejo de JWT, Integración RESTful, Throttling y Persistencia en PostgreSQL
 */

let state = {
  baseUrl: 'http://127.0.0.1:8000',
  accessToken: localStorage.getItem('petcare_access_token') || '',
  refreshToken: localStorage.getItem('petcare_refresh_token') || '',
  user: JSON.parse(localStorage.getItem('petcare_user') || 'null'),
};

// ============================================================================
// 1. INICIALIZACIÓN Y CONFIGURACIÓN DE ENDPOINTS
// ============================================================================
document.addEventListener('DOMContentLoaded', () => {
  inicializarEndpoint();
  verificarSesion();
});

function inicializarEndpoint() {
  const savedUrl = localStorage.getItem('petcare_api_url');
  const selector = document.getElementById('apiBaseUrl');
  const customInput = document.getElementById('customApiUrl');

  if (savedUrl) {
    state.baseUrl = savedUrl;
    if (savedUrl.includes('127.0.0.1:8000')) {
      selector.value = 'http://127.0.0.1:8000';
    } else if (savedUrl.includes('localhost:8000')) {
      selector.value = 'http://localhost:8000';
    } else {
      selector.value = 'custom';
      customInput.value = savedUrl;
      customInput.classList.remove('hidden');
    }
  } else {
    state.baseUrl = selector.value;
  }

  customInput.addEventListener('input', (e) => {
    state.baseUrl = e.target.value.trim();
    localStorage.setItem('petcare_api_url', state.baseUrl);
  });
}

function cambiarEndpoint() {
  const selector = document.getElementById('apiBaseUrl');
  const customInput = document.getElementById('customApiUrl');

  if (selector.value === 'custom') {
    customInput.classList.remove('hidden');
    customInput.focus();
    if (customInput.value) {
      state.baseUrl = customInput.value.trim();
    }
  } else {
    customInput.classList.add('hidden');
    state.baseUrl = selector.value;
  }
  localStorage.setItem('petcare_api_url', state.baseUrl);
  logTraffic('CONFIG', `${state.baseUrl}`, {}, null, 200, { message: `Endpoint actualizado a: ${state.baseUrl}` }, 0);
}

// ============================================================================
// 2. CLIENTE HTTP CON LOGGING Y GESTIÓN DE TOKEN BEARER
// ============================================================================
async function apiRequest(endpoint, options = {}) {
  const url = `${state.baseUrl.replace(/\/$/, '')}${endpoint}`;
  const startTime = performance.now();

  const headers = {
    'Accept': 'application/json',
    ...(options.headers || {}),
  };

  if (state.accessToken && !headers['Authorization']) {
    headers['Authorization'] = `Bearer ${state.accessToken}`;
  }

  if (options.body && typeof options.body === 'object' && !(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(options.body);
  }

  const method = options.method || 'GET';
  let status = 0;
  let responseData = null;

  try {
    const response = await fetch(url, { ...options, headers });
    status = response.status;
    const duration = Math.round(performance.now() - startTime);

    const contentType = response.headers.get('content-type') || '';
    if (contentType.includes('application/json')) {
      responseData = await response.json();
    } else {
      responseData = { text: await response.text() };
    }

    logTraffic(method, url, headers, options.body ? JSON.parse(options.body) : null, status, responseData, duration);

    if (status === 401 && state.refreshToken && !endpoint.includes('/auth/token/refresh/')) {
      // Intento automático de refresh
      const refreshed = await renovarToken();
      if (refreshed) {
        return apiRequest(endpoint, options);
      }
    }

    return { ok: response.ok, status, data: responseData };
  } catch (err) {
    const duration = Math.round(performance.now() - startTime);
    logTraffic(method, url, headers, options.body || null, 0, { error: err.message }, duration);
    return { ok: false, status: 0, data: { error: err.message } };
  }
}

function logTraffic(method, url, headers, reqBody, status, resBody, latency) {
  document.getElementById('lastHttpMethod').textContent = method;
  document.getElementById('lastHttpMethod').className = `badge ${getMethodBadge(method)}`;

  const statusEl = document.getElementById('lastHttpStatus');
  statusEl.textContent = status ? `${status}` : 'ERR';
  statusEl.className = `badge ${getStatusBadge(status)}`;

  document.getElementById('lastLatency').textContent = `${latency} ms`;

  const headersSummary = {
    URL: url,
    'Authorization': headers['Authorization'] ? `${headers['Authorization'].substring(0, 25)}...` : 'None',
    'Content-Type': headers['Content-Type'] || 'application/json',
  };
  document.getElementById('trafficHeaders').textContent = JSON.stringify(headersSummary, null, 2);
  document.getElementById('trafficRequestPayload').textContent = reqBody ? JSON.stringify(reqBody, null, 2) : '{}';
  document.getElementById('trafficResponsePayload').textContent = resBody ? JSON.stringify(resBody, null, 2) : '{}';
}

function getMethodBadge(method) {
  switch (method) {
    case 'GET': return 'badge-info';
    case 'POST': return 'badge-success';
    case 'PUT':
    case 'PATCH': return 'badge-warning';
    case 'DELETE': return 'badge-danger';
    default: return 'badge-secondary';
  }
}

function getStatusBadge(status) {
  if (status >= 200 && status < 300) return 'badge-success';
  if (status === 429) return 'badge-danger';
  if (status >= 400 && status < 500) return 'badge-warning';
  if (status >= 500) return 'badge-danger';
  return 'badge-secondary';
}

function limpiarConsola() {
  document.getElementById('lastHttpMethod').textContent = '-';
  document.getElementById('lastHttpStatus').textContent = '-';
  document.getElementById('lastLatency').textContent = '0 ms';
  document.getElementById('trafficHeaders').textContent = 'Consola limpia. Esperando solicitud...';
  document.getElementById('trafficRequestPayload').textContent = '{}';
  document.getElementById('trafficResponsePayload').textContent = '{}';
}

// ============================================================================
// 3. AUTENTICACIÓN JWT (LOGIN / LOGOUT / REFRESH)
// ============================================================================
function cargarCredenciales(user, pass) {
  document.getElementById('loginUser').value = user;
  document.getElementById('loginPass').value = pass;
}

async function handleLogin(event) {
  event.preventDefault();
  const username = document.getElementById('loginUser').value.trim();
  const password = document.getElementById('loginPass').value;
  const btn = document.getElementById('btnLogin');

  btn.disabled = true;
  btn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Autenticando...';

  const res = await apiRequest('/api/auth/login/', {
    method: 'POST',
    body: { username, password },
  });

  btn.disabled = false;
  btn.innerHTML = '<i class="fa-solid fa-right-to-bracket"></i> Obtener Token JWT (/api/auth/login/)';

  if (res.ok && res.data.access) {
    state.accessToken = res.data.access;
    state.refreshToken = res.data.refresh;
    state.user = res.data.user || { username, rol: 'ADMIN' };

    localStorage.setItem('petcare_access_token', state.accessToken);
    localStorage.setItem('petcare_refresh_token', state.refreshToken);
    localStorage.setItem('petcare_user', JSON.stringify(state.user));

    mostrarSesionActiva();
    mostrarToken(state.accessToken);
    cargarTutores(); // Carga automática de datos para la defensa
  } else {
    alert(`Error de autenticación (${res.status}): ${JSON.stringify(res.data)}`);
  }
}

async function renovarToken() {
  if (!state.refreshToken) return false;
  try {
    const res = await fetch(`${state.baseUrl}/api/auth/token/refresh/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh: state.refreshToken }),
    });
    if (res.ok) {
      const data = await res.json();
      state.accessToken = data.access;
      localStorage.setItem('petcare_access_token', state.accessToken);
      mostrarToken(state.accessToken);
      return true;
    }
  } catch (e) {
    console.error('Fallo al renovar token JWT', e);
  }
  logout();
  return false;
}

function logout() {
  state.accessToken = '';
  state.refreshToken = '';
  state.user = null;
  localStorage.removeItem('petcare_access_token');
  localStorage.removeItem('petcare_refresh_token');
  localStorage.removeItem('petcare_user');

  document.getElementById('userInfo').classList.add('hidden');
  document.getElementById('noAuthInfo').classList.remove('hidden');
  document.getElementById('tokenDetails').classList.add('hidden');
  document.getElementById('tbodyTutores').innerHTML = `
    <tr>
      <td colspan="6" class="text-center text-muted">Inicia sesión con JWT para visualizar los datos.</td>
    </tr>
  `;
}

function verificarSesion() {
  if (state.accessToken && state.user) {
    mostrarSesionActiva();
    mostrarToken(state.accessToken);
    cargarTutores();
  }
}

function mostrarSesionActiva() {
  document.getElementById('userInfo').classList.remove('hidden');
  document.getElementById('noAuthInfo').classList.add('hidden');
  document.getElementById('userName').textContent = state.user.nombre_completo || state.user.username;
  document.getElementById('userRoleBadge').textContent = state.user.rol || 'USUARIO';
}

function mostrarToken(token) {
  const tokenBox = document.getElementById('tokenDetails');
  tokenBox.classList.remove('hidden');
  document.getElementById('accessTokenDisplay').textContent = token;

  try {
    const parts = token.split('.');
    if (parts.length === 3) {
      const payload = JSON.parse(atob(parts[1]));
      const expDate = new Date(payload.exp * 1000).toLocaleTimeString();
      document.getElementById('tokenPayloadDisplay').innerHTML = `
        <strong>Claims:</strong> Usuario: <code>${payload.username}</code> | Rol: <code>${payload.rol}</code> | Expira: <code>${expDate}</code> | Algoritmo: <code>HS256</code>
      `;
    }
  } catch (e) {
    document.getElementById('tokenPayloadDisplay').textContent = '';
  }
}

function copiarToken() {
  navigator.clipboard.writeText(state.accessToken).then(() => {
    alert('Token JWT copiado al portapapeles');
  });
}

// ============================================================================
// 4. DEMOSTRACIÓN OPERACIONES CRUD (TUTORES EN POSTGRESQL)
// ============================================================================
async function cargarTutores() {
  const tbody = document.getElementById('tbodyTutores');
  tbody.innerHTML = `<tr><td colspan="6" class="text-center"><i class="fa-solid fa-spinner fa-spin"></i> Consultando Amazon RDS PostgreSQL...</td></tr>`;

  const res = await apiRequest('/api/tutores/');
  if (!res.ok) {
    tbody.innerHTML = `<tr><td colspan="6" class="text-center text-danger">Error al cargar datos (${res.status}): ${JSON.stringify(res.data)}</td></tr>`;
    return;
  }

  const lista = Array.isArray(res.data) ? res.data : (res.data.results || []);
  if (lista.length === 0) {
    tbody.innerHTML = `<tr><td colspan="6" class="text-center text-muted">No hay tutores registrados en la base de datos.</td></tr>`;
    return;
  }

  tbody.innerHTML = lista.map(t => `
    <tr>
      <td><strong>#${t.id}</strong></td>
      <td><span class="badge badge-secondary">${t.rut}</span></td>
      <td><strong>${t.nombre_completo || `${t.nombres} ${t.apellidos}`}</strong></td>
      <td>${t.correo}</td>
      <td>${t.telefono_principal}</td>
      <td>
        <button class="btn btn-xs btn-outline-danger" onclick="eliminarTutor(${t.id}, '${t.nombre_completo}')">
          <i class="fa-solid fa-trash"></i> Borrar
        </button>
      </td>
    </tr>
  `).join('');
}

async function handleCrearTutor(event) {
  event.preventDefault();
  const nombres = document.getElementById('tutorNombres').value.trim();
  const apellidos = document.getElementById('tutorApellidos').value.trim();
  const rut = document.getElementById('tutorRut').value.trim();
  const correo = document.getElementById('tutorCorreo').value.trim();
  const telefono_principal = document.getElementById('tutorTelefono').value.trim();
  const comuna = document.getElementById('tutorComuna').value.trim() || 'Providencia';

  const payload = {
    nombres,
    apellidos,
    rut,
    correo,
    telefono_principal,
    direccion: 'Av. Siempre Viva 742',
    comuna,
    activo: true,
  };

  const res = await apiRequest('/api/tutores/', {
    method: 'POST',
    body: payload,
  });

  if (res.ok && (res.status === 201 || res.status === 200)) {
    alert(`✅ Tutor registrado con éxito en PostgreSQL con ID #${res.data.id}!`);
    document.getElementById('formTutor').reset();
    document.getElementById('tutorRut').value = '14.234.567-6'; // Reset con RUT válido
    cargarTutores();
  } else {
    alert(`❌ Error al crear tutor (${res.status}):\n${JSON.stringify(res.data, null, 2)}`);
  }
}

async function eliminarTutor(id, nombre) {
  if (!confirm(`¿Deseas eliminar al tutor #${id} (${nombre}) de la base de datos PostgreSQL?`)) return;

  const res = await apiRequest(`/api/tutores/${id}/`, {
    method: 'DELETE',
  });

  if (res.ok || res.status === 204) {
    alert(`Tutor #${id} eliminado con éxito.`);
    cargarTutores();
  } else {
    alert(`Error al eliminar (${res.status}): ${JSON.stringify(res.data)}`);
  }
}

// ============================================================================
// 5. COMPROBACIÓN DE RATE LIMITING (AMAZON API GATEWAY THROTTLING)
// ============================================================================
async function probarRateLimit() {
  const resultsBox = document.getElementById('rateLimitResults');
  resultsBox.innerHTML = `<strong>⚡ Disparando ráfaga concurrente de 8 solicitudes hacia ${state.baseUrl}...</strong><br>`;

  const totalReqs = 8;
  const promises = [];

  for (let i = 1; i <= totalReqs; i++) {
    const reqPromise = (async (index) => {
      const start = performance.now();
      try {
        const res = await fetch(`${state.baseUrl}/api/health/`, {
          headers: {
            'Accept': 'application/json',
            ...(state.accessToken ? { 'Authorization': `Bearer ${state.accessToken}` } : {})
          }
        });
        const duration = Math.round(performance.now() - start);
        return { index, status: res.status, duration };
      } catch (e) {
        const duration = Math.round(performance.now() - start);
        return { index, status: 'ERROR', error: e.message, duration };
      }
    })(i);
    promises.push(reqPromise);
  }

  const results = await Promise.all(promises);

  let hay429 = false;
  let html = `<div style="margin-top: 8px;">`;

  results.forEach(r => {
    let badgeClass = 'badge-success';
    if (r.status === 429) {
      badgeClass = 'badge-danger';
      hay429 = true;
    } else if (r.status >= 400 || r.status === 'ERROR') {
      badgeClass = 'badge-warning';
    }

    html += `
      <div class="rate-item">
        <span>Solicitud #${r.index} → /api/health/</span>
        <span>
          <span class="badge ${badgeClass}">HTTP ${r.status} ${r.status === 429 ? '(THROTTLED - RATE LIMIT)' : ''}</span>
          <small class="text-muted">${r.duration} ms</small>
        </span>
      </div>
    `;
  });

  html += `</div>`;

  if (hay429) {
    html += `
      <div style="margin-top: 10px; color: #15803d; font-weight: bold;">
        🎯 ¡ÉXITO! Se detectó rechazo por Throttling (HTTP 429 Too Many Requests) desde Amazon API Gateway.
      </div>
    `;
  } else {
    html += `
      <div style="margin-top: 10px; color: #b45309;">
        ℹ️ Todas las solicitudes respondieron con 200 OK. Recuerda que para visualizar el código 429 en vivo debes apuntar al endpoint de Amazon API Gateway configurado con Rate Limit (tasa 2 req/s, ráfaga 5).
      </div>
    `;
  }

  resultsBox.innerHTML = html;
}

