import { test } from 'node:test';
import assert from 'node:assert/strict';
import { api } from './api.js';

const jsonResponse = (data, status = 200, statusText = '') => ({
  ok: status >= 200 && status < 300,
  status,
  statusText,
  text: async () => data === undefined ? '' : JSON.stringify(data)
});

test('manual assignment options encode the date, selected orders, and excluded route', async t => {
  let requestedUrl;
  t.mock.method(globalThis, 'fetch', async url => {
    requestedUrl = url;
    return jsonResponse({ conductores: [], vehiculos: [] });
  });

  await api.getManualAssignmentOptions({
    fecha: '2099-01-01',
    pedidoIds: ['order-1', 'order-2'],
    excluirRutaId: 'route-1'
  });

  const parsed = new URL(requestedUrl, 'http://localhost');
  assert.equal(parsed.pathname, '/api/v1/routes/assignment-options');
  assert.deepEqual(parsed.searchParams.getAll('pedido_ids'), ['order-1', 'order-2']);
  assert.equal(parsed.searchParams.get('fecha'), '2099-01-01');
  assert.equal(parsed.searchParams.get('excluir_ruta_id'), 'route-1');
});

test('driver and vehicle registry requests encode the selected status filter', async t => {
  const requestedUrls = [];
  t.mock.method(globalThis, 'fetch', async url => {
    requestedUrls.push(url);
    return jsonResponse([]);
  });

  await api.getDrivers('INACTIVOS');
  await api.getVehicles('INACTIVOS');

  assert.equal(
    new URL(requestedUrls[0], 'http://localhost').searchParams.get('estado'),
    'INACTIVOS'
  );
  assert.equal(
    new URL(requestedUrls[1], 'http://localhost').searchParams.get('estado'),
    'INACTIVOS'
  );
});

test('manual assignment writes use the expected methods and payloads', async t => {
  const requests = [];
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    requests.push({ url, options });
    return jsonResponse({ ruta_id: 'route-1' });
  });

  const assignment = {
    fecha: '2099-01-01',
    conductor_id: 'driver-1',
    vehiculo_id: 'vehicle-1',
    pedido_ids: ['order-1']
  };
  await api.createManualAssignment(assignment);
  await api.updateManualAssignment('route-1', {
    conductor_id: 'driver-2',
    vehiculo_id: 'vehicle-2'
  });
  await api.releaseManualAssignment('route-1');

  assert.equal(requests[0].options.method, 'POST');
  assert.deepEqual(JSON.parse(requests[0].options.body), assignment);
  assert.equal(requests[1].options.method, 'PATCH');
  assert.equal(new URL(requests[1].url, 'http://localhost').pathname,
    '/api/v1/routes/route-1/manual-assignment');
  assert.equal(requests[2].options.method, 'POST');
  assert.equal(new URL(requests[2].url, 'http://localhost').pathname,
    '/api/v1/routes/route-1/release');
});

test('driver hours updates send the manual value through the protected API', async t => {
  let request;
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    request = { url, options };
    return jsonResponse({
      conductor_id: 'driver-1',
      horas_conducidas_manual: 2,
      horas_conducidas_ruta: 1,
      horas_conducidas_dia: 3
    });
  });

  const result = await api.updateDriverHours(
    'driver-1',
    { horas_conducidas_manual: 2 }
  );
  assert.equal(request.options.method, 'PATCH');
  assert.equal(
    new URL(request.url, 'http://localhost').pathname,
    '/api/v1/drivers/driver-1/hours'
  );
  assert.deepEqual(JSON.parse(request.options.body), { horas_conducidas_manual: 2 });
  assert.equal(result.horas_conducidas_ruta, 1);
});

test('order deletion, driver deactivation, and operational audit use protected endpoints', async t => {
  const requests = [];
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    requests.push({ url, options });
    return jsonResponse({ result: 'ok' });
  });

  await api.deleteOrder('order-1', 'Operator request');
  await api.deactivateDriver('driver-1', 'End of contract');
  await api.getOperationalAudit();

  assert.equal(requests[0].options.method, 'DELETE');
  assert.equal(
    new URL(requests[0].url, 'http://localhost').pathname,
    '/api/v1/orders/order-1'
  );
  assert.deepEqual(JSON.parse(requests[0].options.body), {
    motivo: 'Operator request'
  });
  assert.equal(requests[1].options.method, 'PATCH');
  assert.equal(
    new URL(requests[1].url, 'http://localhost').pathname,
    '/api/v1/drivers/driver-1/deactivate'
  );
  assert.deepEqual(JSON.parse(requests[1].options.body), {
    motivo: 'End of contract'
  });
  assert.equal(
    new URL(requests[2].url, 'http://localhost').pathname,
    '/api/v1/audit/operations'
  );
});

test('driver restore and permanent deletion use their protected endpoints', async t => {
  const requests = [];
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    requests.push({ url, options });
    return jsonResponse({ conductor_id: 'driver-1', estado: 'DISPONIBLE' });
  });

  await api.restoreDriver('driver-1');
  await api.permanentlyDeleteDriver('driver-1', 'Fin de relación laboral');

  assert.equal(requests[0].options.method, 'PATCH');
  assert.equal(
    new URL(requests[0].url, 'http://localhost').pathname,
    '/api/v1/drivers/driver-1/restore'
  );
  assert.equal(requests[1].options.method, 'DELETE');
  assert.equal(
    new URL(requests[1].url, 'http://localhost').pathname,
    '/api/v1/drivers/driver-1/permanent'
  );
  assert.deepEqual(JSON.parse(requests[1].options.body), {
    motivo: 'Fin de relación laboral'
  });
});

test('vehicle edits use PATCH with the selected vehicle id', async t => {
  let request;
  const payload = {
    placa: 'TST-2026',
    tipo: 'FURGON',
    capacidad_kg: 950,
    consumo_km_l: 11,
    factor_emision_co2: 0.2,
    anio_fabricacion: 2024
  };
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    request = { url, options };
    return jsonResponse({ vehiculo_id: 'vehicle-1', ...payload });
  });

  await api.updateVehicle('vehicle-1', payload);
  assert.equal(request.options.method, 'PATCH');
  assert.equal(
    new URL(request.url, 'http://localhost').pathname,
    '/api/v1/vehicles/vehicle-1'
  );
  assert.deepEqual(JSON.parse(request.options.body), payload);
});

test('vehicle deletion sends the audit reason through the protected endpoint', async t => {
  let request;
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    request = { url, options };
    return jsonResponse({
      vehiculo_id: 'vehicle-1',
      placa: 'TST-2026',
      resultado: 'DADO_DE_BAJA',
      estado: 'INACTIVO'
    });
  });

  const result = await api.deleteVehicle('vehicle-1', 'Fin de operación');
  assert.equal(request.options.method, 'DELETE');
  assert.equal(
    new URL(request.url, 'http://localhost').pathname,
    '/api/v1/vehicles/vehicle-1'
  );
  assert.deepEqual(JSON.parse(request.options.body), { motivo: 'Fin de operación' });
  assert.equal(result.estado, 'INACTIVO');
});

test('login accepts the JSON token response for an operator account', async t => {
  t.mock.method(globalThis, 'fetch', async () => jsonResponse({
    access_token: 'test-access-token',
    token_type: 'bearer',
    usuario_id: 'operator-1',
    email: 'operator@example.invalid',
    rol: 'OPERADOR',
    nombre_completo: 'Operador de prueba'
  }));

  const result = await api.login('operator@example.invalid', 'test-only');
  assert.equal(result.rol, 'OPERADOR');
  assert.equal(result.access_token, 'test-access-token');
});

test('login reports the backend JSON error detail', async t => {
  t.mock.method(globalThis, 'fetch', async () => (
    jsonResponse({ detail: 'Credenciales inválidas.' }, 401, 'Unauthorized')
  ));

  await assert.rejects(
    api.login('operator@example.invalid', 'test-only'),
    /Credenciales inválidas\./
  );
});

test('login handles empty and non-JSON responses without a JSON parser exception', async t => {
  t.mock.method(globalThis, 'fetch', async () => jsonResponse(undefined));
  await assert.rejects(
    api.login('operator@example.invalid', 'test-only'),
    /no incluye un token de acceso/
  );

  t.mock.method(globalThis, 'fetch', async () => ({
    ok: false,
    status: 502,
    statusText: 'Bad Gateway',
    text: async () => 'Bad Gateway'
  }));
  await assert.rejects(
    api.login('operator@example.invalid', 'test-only'),
    /HTTP 502.*Bad Gateway/
  );
});
