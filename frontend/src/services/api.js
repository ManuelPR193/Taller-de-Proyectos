const API_BASE_URL = import.meta.env?.VITE_API_URL || '/api/v1';

export const authHeaders = () => {
  const token = typeof localStorage !== 'undefined' ? localStorage.getItem('token') : null;
  return token ? { Authorization: `Bearer ${token}` } : {};
};
const headers = authHeaders;
const responseErrorDetail = data => {
  if (typeof data?.detail === 'string' && data.detail.trim()) return data.detail;
  if (Array.isArray(data?.detail)) {
    return data.detail
      .map(item => typeof item?.msg === 'string' ? item.msg : '')
      .filter(Boolean)
      .join('; ');
  }
  if (typeof data?.message === 'string' && data.message.trim()) return data.message;
  return '';
};

async function parseResponse(response, fallbackMessage) {
  const text = await response.text();
  let data = null;
  if (text.trim()) {
    try {
      data = JSON.parse(text);
    } catch {
      const bodySummary = text
        .replace(/<[^>]*>/g, ' ')
        .replace(/\s+/g, ' ')
        .trim()
        .slice(0, 240);
      const suffix = bodySummary ? `: ${bodySummary}` : '';
      throw new Error(
        `La API respondió con un formato no JSON (HTTP ${response.status})${suffix}`
      );
    }
  }

  if (!response.ok) {
    const detail = responseErrorDetail(data);
    const status = `HTTP ${response.status}${response.statusText ? ` ${response.statusText}` : ''}`;
    throw new Error(detail || `${fallbackMessage} (${status})`);
  }
  return data;
}

async function read(path) {
  const response = await fetch(`${API_BASE_URL}${path}`, { headers: headers() });
  return parseResponse(response, 'No se pudo cargar la información');
}
export const today = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Lima', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
export const api = {
  // Auth
  login: async (email, password) => {
    const res = await fetch(`${API_BASE_URL}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...headers() },
      body: JSON.stringify({ email, password })
    });
    const data = await parseResponse(res, "Error en el inicio de sesión");
    if (!data || typeof data !== 'object' || !data.access_token) {
      throw new Error('La respuesta de inicio de sesión no incluye un token de acceso.');
    }
    return data;
  },
  register: async (email, password, rol, nombre_completo) => {
    const res = await fetch(`${API_BASE_URL}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...headers() },
      body: JSON.stringify({ email, password, rol, nombre_completo })
    });
    return parseResponse(res, "Error en el registro de cuenta");
  },

  // Vehicles (RF-001)
  getVehicles: (estado = 'ACTIVOS') =>
    read(`/vehicles/?estado=${encodeURIComponent(estado)}`),
  createVehicle: async (vehData) => {
    const res = await fetch(`${API_BASE_URL}/vehicles/`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...headers() },
      body: JSON.stringify(vehData)
    });
    return parseResponse(res, "Error al guardar vehículo");
  },
  updateVehicle: async (id, vehData) => {
    const response = await fetch(`${API_BASE_URL}/vehicles/${id}`, {
      method: 'PATCH',
      headers: { ...headers(), 'Content-Type': 'application/json' },
      body: JSON.stringify(vehData)
    });
    return parseResponse(response, 'Error al actualizar vehículo');
  },
  deleteVehicle: async (id, motivo) => {
    const response = await fetch(`${API_BASE_URL}/vehicles/${id}`, {
      method: 'DELETE',
      headers: { ...headers(), 'Content-Type': 'application/json' },
      body: JSON.stringify({ motivo })
    });
    return parseResponse(response, 'No se pudo eliminar o dar de baja el vehículo');
  },
  updateVehicleStatus: async (id, estado) => {
    const res = await fetch(`${API_BASE_URL}/vehicles/${id}/status`, {
      method: 'PATCH', headers: {...headers(), 'Content-Type':'application/json'},
      body: JSON.stringify({estado})
    });
    return parseResponse(res, 'No se pudo actualizar el vehículo');
  },

  // Drivers (RF-008)
  getDrivers: (estado = 'ACTIVOS') =>
    read(`/drivers/?estado=${encodeURIComponent(estado)}`),
  updateDriverHours: async (id, hours) => {
    const response = await fetch(`${API_BASE_URL}/drivers/${id}/hours`, {
      method: 'PATCH',
      headers: { ...headers(), 'Content-Type': 'application/json' },
      body: JSON.stringify(hours)
    });
    return parseResponse(response, 'No se pudieron actualizar las horas del conductor');
  },
  deactivateDriver: async (id, motivo) => {
    const response = await fetch(`${API_BASE_URL}/drivers/${id}/deactivate`, {
      method: 'PATCH',
      headers: { ...headers(), 'Content-Type': 'application/json' },
      body: JSON.stringify({ motivo })
    });
    return parseResponse(response, 'No se pudo dar de baja al conductor');
  },
  restoreDriver: async id => {
    const response = await fetch(`${API_BASE_URL}/drivers/${id}/restore`, {
      method: 'PATCH',
      headers: headers()
    });
    return parseResponse(response, 'No se pudo restaurar al conductor');
  },
  permanentlyDeleteDriver: async (id, motivo) => {
    const response = await fetch(`${API_BASE_URL}/drivers/${id}/permanent`, {
      method: 'DELETE',
      headers: { ...headers(), 'Content-Type': 'application/json' },
      body: JSON.stringify({ motivo })
    });
    return parseResponse(response, 'No se pudo eliminar permanentemente al conductor');
  },
  getDriverHoursAudit: id => read(`/drivers/${id}/hours-audit`),
  getDriverHoursAuditReport: () => read('/drivers/audit/hours'),
  createDriver: async (drvData) => {
    const res = await fetch(`${API_BASE_URL}/drivers/`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...headers() },
      body: JSON.stringify(drvData)
    });
    return parseResponse(res, "Error al guardar conductor");
  },

  // Clients
  getClients: () => read('/clients/'),
  createClient: async (cliData) => {
    const res = await fetch(`${API_BASE_URL}/clients/`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...headers() },
      body: JSON.stringify(cliData)
    });
    return parseResponse(res, "Error al guardar cliente");
  },

  // Orders (RF-002)
  getOrders: () => read('/orders/'),
  createOrder: async (ordData) => {
    const res = await fetch(`${API_BASE_URL}/orders/`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...headers() },
      body: JSON.stringify(ordData)
    });
    return parseResponse(res, "Error al registrar pedido");
  },
  deleteOrder: async (id, motivo) => {
    const response = await fetch(`${API_BASE_URL}/orders/${id}`, {
      method: 'DELETE',
      headers: { ...headers(), 'Content-Type': 'application/json' },
      body: JSON.stringify({ motivo })
    });
    return parseResponse(response, 'No se pudo eliminar o anular el pedido');
  },

  // Routes (RF-003, RF-004, RF-007)
  getRoutes: (fecha) => read(`/routes/${fecha ? `?fecha=${fecha}` : ''}`),
  getManualAssignmentOptions: ({ fecha, pedidoIds = [], excluirRutaId } = {}) => {
    const params = new URLSearchParams({ fecha });
    pedidoIds.forEach(id => params.append('pedido_ids', id));
    if (excluirRutaId) params.set('excluir_ruta_id', excluirRutaId);
    return read(`/routes/assignment-options?${params.toString()}`);
  },
  getOperationalAudit: () => read('/audit/operations'),
  createManualAssignment: async assignment => {
    const response = await fetch(`${API_BASE_URL}/routes/manual`, {
      method: 'POST',
      headers: { ...headers(), 'Content-Type': 'application/json' },
      body: JSON.stringify(assignment)
    });
    return parseResponse(response, 'No se pudo crear la asignación manual');
  },
  updateManualAssignment: async (routeId, assignment) => {
    const response = await fetch(`${API_BASE_URL}/routes/${routeId}/manual-assignment`, {
      method: 'PATCH',
      headers: { ...headers(), 'Content-Type': 'application/json' },
      body: JSON.stringify(assignment)
    });
    return parseResponse(response, 'No se pudo modificar la asignación');
  },
  releaseManualAssignment: async routeId => {
    const response = await fetch(`${API_BASE_URL}/routes/${routeId}/release`, {
      method: 'POST',
      headers: headers()
    });
    return parseResponse(response, 'No se pudo liberar la asignación');
  },
  getTraffic: (id) => read(`/routes/${id}/traffic`),
  setTraffic: async (id, segment, nivel, fuente) => {
    const r = await fetch(`${API_BASE_URL}/routes/${id}/traffic/${segment}`, {
      method: 'PUT', headers: {...headers(), 'Content-Type':'application/json'}, body: JSON.stringify({nivel, fuente}) });
    return parseResponse(r, 'No se pudo guardar');
  },
  linkDriver: async (id, email) => {
    const r = await fetch(`${API_BASE_URL}/drivers/${id}/account`, {
      method: 'PUT', headers: {...headers(), 'Content-Type':'application/json'}, body: JSON.stringify({email}) });
    return parseResponse(r, 'No se pudo vincular');
  },
  generateRoutes: async (fecha = today()) => {
    const res = await fetch(`${API_BASE_URL}/routes/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...headers() },
      body: JSON.stringify({ fecha })
    });
    return parseResponse(res, "Error al generar rutas");
  },
  confirmDelivery: async (ruta_detalle_id, latitud, longitud) => {
    const res = await fetch(`${API_BASE_URL}/routes/deliver-confirm`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...headers() },
      body: JSON.stringify({ ruta_detalle_id, latitud, longitud })
    });
    return parseResponse(res, "Error al confirmar entrega");
  },
  insertExpressOrder: async (pedido_id) => {
    const res = await fetch(`${API_BASE_URL}/routes/reoptimize-express`, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...headers() },
      body: JSON.stringify({ pedido_id })
    });
    return parseResponse(res, "Error al insertar pedido express");
  },

  // Dashboard (RF-005)
  getDashboardMetrics: (start, end) => read(`/dashboard/metrics?${new URLSearchParams({...(start ? {fecha_inicio:start}:{}), ...(end ? {fecha_fin:end}:{})})}`),
  getPDFReportUrl: () => `${API_BASE_URL}/reports/sostenibilidad/pdf`,
  downloadPDF: async (start, end) => {
    const r = await fetch(`${API_BASE_URL}/reports/sostenibilidad/pdf?${new URLSearchParams({fecha_inicio:start, fecha_fin:end})}`, {headers: headers()});
    if (!r.ok) await parseResponse(r, 'Error al generar PDF');
    if (!r.headers.get('content-type')?.includes('application/pdf')) throw new Error('El servidor no devolvi? un PDF');
    const url = URL.createObjectURL(await r.blob());
    const link = document.createElement('a'); link.href = url;
    link.download = `Sostenibilidad_${start}_${end}.pdf`; document.body.appendChild(link); link.click(); link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  }
};
