import React, { useEffect, useState } from 'react';
import { api, today } from '../services/api';
import { Package, Plus, MapPin, Clock, AlertCircle, Search, X, Trash2 } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { ChangeRouteDriver } from '../components/ChangeRouteDriver';

const districts = {
  'Huancayo Centro': { latitud: -12.0682, longitud: -75.2078 },
  'El Tambo': { latitud: -12.0528, longitud: -75.2104 },
  Chilca: { latitud: -12.0841, longitud: -75.2012 },
  Pilcomayo: { latitud: -12.0490, longitud: -75.2420 }
};

const clientLabel = client => `${client.nombre_negocio} (${client.distrito})`;

export const Pedidos = () => {
  const { user } = useAuth();
  const canManageAssignments = ['ADMINISTRADOR', 'OPERADOR'].includes(user?.rol);
  const canDeleteOrders = ['ADMINISTRADOR', 'OPERADOR'].includes(user?.rol);
  const [orders, setOrders] = useState([]);
  const [routes, setRoutes] = useState([]);
  const [clients, setClients] = useState([]);
  const [loading, setLoading] = useState(true);
  const [clientsLoading, setClientsLoading] = useState(true);
  const [ordersError, setOrdersError] = useState(null);
  const [routesError, setRoutesError] = useState(null);
  const [clientsError, setClientsError] = useState(null);
  const [priorityFilter, setPriorityFilter] = useState('ALL');
  const [statusFilter, setStatusFilter] = useState('PENDIENTE');
  const [showModal, setShowModal] = useState(false);
  const [showAssignmentModal, setShowAssignmentModal] = useState(false);
  const [selectedOrderIds, setSelectedOrderIds] = useState([]);
  const [assignmentOrderIds, setAssignmentOrderIds] = useState([]);
  const [assignmentRoute, setAssignmentRoute] = useState(null);
  const [assignmentDate, setAssignmentDate] = useState('');
  const [assignmentOptions, setAssignmentOptions] = useState({
    conductores: [],
    conductores_no_disponibles: [],
    vehiculos: [],
    vehiculos_no_disponibles: []
  });
  const [assignmentForm, setAssignmentForm] = useState({ conductor_id: '', vehiculo_id: '' });
  const [assignmentError, setAssignmentError] = useState(null);
  const [assignmentLoading, setAssignmentLoading] = useState(false);
  const [assignmentSaving, setAssignmentSaving] = useState(false);
  const [error, setError] = useState(null);
  const [clientError, setClientError] = useState(null);
  const [clientSearch, setClientSearch] = useState('');
  const [clientOptionsOpen, setClientOptionsOpen] = useState(false);
  const [showClientForm, setShowClientForm] = useState(false);
  const [savingClient, setSavingClient] = useState(false);
  const [savingOrder, setSavingOrder] = useState(false);
  const [deletingOrderId, setDeletingOrderId] = useState(null);
  const [orderActionMessage, setOrderActionMessage] = useState('');
  const [orderActionError, setOrderActionError] = useState('');

  const [form, setForm] = useState({
    cliente_id: '',
    latitud: -12.0528,
    longitud: -75.2104,
    punto_referencia: '',
    peso_kg: 150.0,
    volumen_m3: 0.8,
    prioridad: 'ESTANDAR',
    tipo_producto: 'NO_PERECEDERO',
    ventana_inicio: '09:00',
    ventana_fin: '13:00'
  });

  const [clientForm, setClientForm] = useState({
    nombre_negocio: '',
    distrito: 'El Tambo',
    contacto: '',
    direccion_referencia: '',
    latitud: districts['El Tambo'].latitud,
    longitud: districts['El Tambo'].longitud
  });

  const selectClient = client => {
    setForm(current => ({
      ...current,
      cliente_id: client.cliente_id,
      latitud: client.latitud,
      longitud: client.longitud,
      punto_referencia: client.direccion_referencia || ''
    }));
    setClientSearch(clientLabel(client));
    setClientOptionsOpen(false);
    setError(null);
  };

  const loadData = async () => {
    setLoading(true);
    setClientsLoading(true);
    const [ordersResult, clientsResult, routesResult] = await Promise.allSettled([
      api.getOrders(),
      api.getClients(),
      api.getRoutes()
    ]);

    if (ordersResult.status === 'fulfilled' && Array.isArray(ordersResult.value)) {
      setOrders(ordersResult.value);
      setOrdersError(null);
    } else {
      setOrdersError(
        ordersResult.status === 'rejected'
          ? ordersResult.reason?.message || 'No se pudieron cargar los pedidos.'
          : 'La respuesta de pedidos no tiene un formato válido.'
      );
    }

    if (routesResult.status === 'fulfilled' && Array.isArray(routesResult.value)) {
      setRoutes(routesResult.value);
      setRoutesError(null);
    } else {
      setRoutesError(
        routesResult.status === 'rejected'
          ? routesResult.reason?.message || 'No se pudieron cargar las asignaciones.'
          : 'La respuesta de rutas no tiene un formato válido.'
      );
    }

    if (clientsResult.status === 'fulfilled' && Array.isArray(clientsResult.value)) {
      const loadedClients = clientsResult.value;
      setClients(loadedClients);
      setClientsError(null);

      const selected = loadedClients.find(client => client.cliente_id === form.cliente_id)
        || (!form.cliente_id ? loadedClients[0] : null);
      if (selected) {
        selectClient(selected);
      } else if (loadedClients.length === 0) {
        setForm(current => ({ ...current, cliente_id: '' }));
        setClientSearch('');
      }
    } else {
      setClientsError(
        clientsResult.status === 'rejected'
          ? clientsResult.reason?.message || 'No se pudieron cargar los clientes.'
          : 'La respuesta de clientes no tiene un formato válido.'
      );
    }

    setLoading(false);
    setClientsLoading(false);
  };

  useEffect(() => {
    void loadData();
  }, []);

  const openAssignment = async (pedidoIds, route = null) => {
    const uniqueIds = [...new Set(pedidoIds)];
    const matchingOrders = orders.filter(order => uniqueIds.includes(order.pedido_id));
    const orderDates = new Set(
      matchingOrders.map(order => String(order.ventana_inicio).slice(0, 10))
    );
    const targetDate = route?.fecha || [...orderDates][0];
    if (uniqueIds.length === 0 || (!route && orderDates.size !== 1)) {
      setAssignmentError('Selecciona uno o más pedidos pendientes de la misma fecha.');
      return;
    }

    setAssignmentRoute(route);
    setAssignmentOrderIds(uniqueIds);
    setAssignmentDate(targetDate);
    setAssignmentError(null);
    setShowAssignmentModal(true);
    await refreshAssignmentOptions(targetDate, uniqueIds, route);
  };

  const refreshAssignmentOptions = async (targetDate, orderIds, route = null) => {
    setAssignmentDate(targetDate);
    setAssignmentError(null);
    setAssignmentLoading(true);
    try {
      const options = await api.getManualAssignmentOptions({
        fecha: targetDate,
        pedidoIds: orderIds,
        excluirRutaId: route?.ruta_id
      });
      setAssignmentOptions(options);
      setAssignmentForm(current => ({
        conductor_id: options.conductores.some(
          driver => driver.conductor_id === route?.conductor_id
        )
          ? route.conductor_id
          : options.conductores.some(
            driver => driver.conductor_id === current.conductor_id
          )
            ? current.conductor_id
            : options.conductores[0]?.conductor_id || '',
        vehiculo_id: options.vehiculos.some(
          vehicle => vehicle.vehiculo_id === route?.vehiculo_id
        )
          ? route.vehiculo_id
          : options.vehiculos.some(
            vehicle => vehicle.vehiculo_id === current.vehiculo_id
          )
            ? current.vehiculo_id
            : options.vehiculos[0]?.vehiculo_id || ''
      }));
    } catch (optionsError) {
      setAssignmentError(optionsError.message || 'No se pudo consultar la disponibilidad.');
      setAssignmentOptions({
        conductores: [],
        conductores_no_disponibles: [],
        vehiculos: [],
        vehiculos_no_disponibles: []
      });
    } finally {
      setAssignmentLoading(false);
    }
  };

  const handleSaveAssignment = async event => {
    event.preventDefault();
    setAssignmentError(null);
    setAssignmentSaving(true);
    try {
      if (assignmentRoute) {
        await api.updateManualAssignment(assignmentRoute.ruta_id, assignmentForm);
      } else {
        await api.createManualAssignment({
          ...assignmentForm,
          fecha: assignmentDate,
          pedido_ids: assignmentOrderIds
        });
      }
      setShowAssignmentModal(false);
      setSelectedOrderIds([]);
      setAssignmentRoute(null);
      await loadData();
    } catch (saveError) {
      setAssignmentError(saveError.message || 'No se pudo guardar la asignación.');
    } finally {
      setAssignmentSaving(false);
    }
  };

  const handleClientSearch = value => {
    setClientSearch(value);
    setClientOptionsOpen(true);
    const selected = clients.find(
      client => clientLabel(client).toLocaleLowerCase() === value.trim().toLocaleLowerCase()
    );
    if (selected) {
      selectClient(selected);
    } else {
      setForm(current => ({ ...current, cliente_id: '' }));
    }
  };

  const handleClientDistrictChange = district => {
    const coordinates = districts[district];
    setClientForm(current => ({
      ...current,
      distrito: district,
      ...(coordinates || {})
    }));
  };

  const handleCreateClient = async event => {
    event.preventDefault();
    setClientError(null);
    setClientsError(null);
    setSavingClient(true);
    try {
      const createdClient = await api.createClient({
        ...clientForm,
        nombre_negocio: clientForm.nombre_negocio.trim(),
        contacto: clientForm.contacto.trim(),
        direccion_referencia: clientForm.direccion_referencia.trim(),
        latitud: Number(clientForm.latitud),
        longitud: Number(clientForm.longitud)
      });
      if (!createdClient?.cliente_id) {
        throw new Error('El servidor no devolvió el cliente registrado.');
      }
      setClients(current => (
        current.some(client => client.cliente_id === createdClient.cliente_id)
          ? current
          : [...current, createdClient]
      ));
      selectClient(createdClient);
      setShowClientForm(false);
      setClientForm({
        nombre_negocio: '',
        distrito: 'El Tambo',
        contacto: '',
        direccion_referencia: '',
        latitud: districts['El Tambo'].latitud,
        longitud: districts['El Tambo'].longitud
      });

      setClientsLoading(true);
      try {
        const refreshedClients = await api.getClients();
        if (!Array.isArray(refreshedClients)) {
          throw new Error('La respuesta del servidor no contiene una lista de clientes válida.');
        }
        const savedClient = refreshedClients.find(
          client => client.cliente_id === createdClient.cliente_id
        );
        if (!savedClient) {
          throw new Error('El cliente se guardó, pero no aparece en la lista devuelta por el servidor.');
        }
        setClients(refreshedClients);
        selectClient(savedClient);
        setClientsError(null);
      } catch (refreshError) {
        setClients(current => (
          current.some(client => client.cliente_id === createdClient.cliente_id)
            ? current
            : [...current, createdClient]
        ));
        selectClient(createdClient);
        setClientsError(
          `El cliente se registró, pero no se pudo actualizar la lista: ${
            refreshError.message || 'error de conexión'
          }`
        );
      } finally {
        setClientsLoading(false);
      }
    } catch (err) {
      setClientError(err.message || 'No se pudo registrar el cliente. Verifica la conexión e inténtalo nuevamente.');
    } finally {
      setSavingClient(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    if (!clients.some(client => client.cliente_id === form.cliente_id)) {
      setError('Selecciona un cliente registrado o crea uno nuevo antes de guardar el pedido.');
      return;
    }
    if (form.ventana_fin <= form.ventana_inicio) {
      setError('La hora fin de la ventana debe ser posterior a la hora de inicio.');
      return;
    }

    const latitude = Number(form.latitud);
    const longitude = Number(form.longitud);
    const weight = Number(form.peso_kg);
    if (!Number.isFinite(latitude) || latitude < -12.3 || latitude > -11.8
        || !Number.isFinite(longitude) || longitude < -75.5 || longitude > -75.0) {
      setError('Las coordenadas deben estar dentro del área de Huancayo y el Valle del Mantaro.');
      return;
    }
    if (!Number.isFinite(weight) || weight <= 0) {
      setError('El peso del pedido debe ser mayor que cero.');
      return;
    }

    setSavingOrder(true);
    try {
      const todayStr = today();
      const inicioDt = `${todayStr}T${form.ventana_inicio}:00`;
      const finDt = `${todayStr}T${form.ventana_fin}:00`;


      await api.createOrder({
        cliente_id: form.cliente_id,
        latitud: latitude,
        longitud: longitude,
        punto_referencia: form.punto_referencia,
        peso_kg: weight,
        volumen_m3: parseFloat(form.volumen_m3),
        prioridad: form.prioridad,
        tipo_producto: form.tipo_producto,
        ventana_inicio: inicioDt,
        ventana_fin: finDt
      });
      setShowModal(false);
      await loadData();
    } catch (err) {
      setError(err.message || 'No se pudo registrar el pedido. Verifica la conexión e inténtalo nuevamente.');
    } finally {
      setSavingOrder(false);
    }
  };

  const filteredClients = clients.filter(client => {
    const query = clientSearch.trim().toLocaleLowerCase();
    const searchableText = `${client.nombre_negocio} ${client.distrito} ${clientLabel(client)}`
      .toLocaleLowerCase();
    return !query || searchableText.includes(query);
  });

  const routesByOrder = new Map();
  routes
    .filter(route => route.estado !== 'CANCELADA')
    .forEach(route => route.detalles?.forEach(detail => {
      routesByOrder.set(detail.pedido_id, route);
    }));

  const handleDeleteOrder = async order => {
    const hasRouteHistory = routes.some(route => (
      route.detalles?.some(detail => detail.pedido_id === order.pedido_id)
    ));
    const action = order.estado === 'PENDIENTE' && !hasRouteHistory
      ? 'eliminar definitivamente este pedido pendiente'
      : 'anular este pedido conservando su historial operativo';
    if (!window.confirm(`¿Confirma ${action}? Si la ruta sigue activa, el servidor bloqueará la operación.`)) {
      return;
    }

    setDeletingOrderId(order.pedido_id);
    setOrderActionError('');
    setOrderActionMessage('');
    try {
      const result = await api.deleteOrder(
        order.pedido_id,
        'Solicitud del operador desde el módulo Pedidos'
      );
      setSelectedOrderIds(current => current.filter(id => id !== order.pedido_id));
      setOrderActionMessage(
        result.resultado === 'ANULADO'
          ? 'Pedido anulado; se conservó su historial operativo.'
          : 'Pedido pendiente eliminado.'
      );
      await loadData();
    } catch (deleteError) {
      setOrderActionError(deleteError.message || 'No se pudo eliminar o anular el pedido.');
    } finally {
      setDeletingOrderId(null);
    }
  };

  const filteredOrders = orders.filter(order => (
    (statusFilter === 'ALL' || order.estado === statusFilter)
    && (priorityFilter === 'ALL' || order.prioridad === priorityFilter)
  ));
  const assignmentScheduleOrders = assignmentOrderIds
    .map(orderId => orders.find(order => order.pedido_id === orderId))
    .filter(Boolean);

  return (
    <div className="space-y-6 pb-12 operations-detail-page orders-page">
      
      {/* Header Banner */}
      <div className="glass-panel p-6 border-slate-800 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white flex items-center gap-2.5">
            <Package className="w-6 h-6 text-amber-400" /> Registro de Pedidos Georreferenciados (RF-002)
          </h2>
          <p className="text-slate-400 text-sm mt-1">
            Pedidos para bodegas y mercados de Huancayo, El Tambo, Chilca y Pilcomayo con ventanas de tiempo.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          {canManageAssignments && !routesError && selectedOrderIds.length > 0 && (
            <button
              type="button"
              onClick={() => void openAssignment(selectedOrderIds)}
              className="btn-secondary shrink-0"
            >
              Asignar seleccionados ({selectedOrderIds.length})
            </button>
          )}
          <button onClick={() => setShowModal(true)} className="btn-primary shrink-0">
            <Plus className="w-4 h-4" /> Nuevo Pedido
          </button>
        </div>
      </div>

      {(ordersError || routesError || clientsError) && (
        <div role="alert" className="p-4 rounded-xl bg-red-500/10 border border-red-500/30 text-red-200 text-sm">
          {ordersError && <p>Error al cargar pedidos: {ordersError}</p>}
          {routesError && <p>Error al cargar asignaciones: {routesError}</p>}
          {clientsError && <p>Error al cargar clientes: {clientsError}</p>}
          <button type="button" className="btn-secondary mt-3" onClick={() => void loadData()}>
            Reintentar carga
          </button>
        </div>
      )}
      {orderActionMessage && (
        <p role="status" className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-3 text-sm text-emerald-200">
          {orderActionMessage}
        </p>
      )}
      {orderActionError && (
        <p role="alert" className="rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-200">
          {orderActionError}
        </p>
      )}

      {loading && <p role="status" className="text-sm text-slate-400">Cargando pedidos y clientes...</p>}

      <div className="flex items-center gap-2 overflow-x-auto pb-1">
        {[
          { value: 'PENDIENTE', label: 'Pendientes' },
          { value: 'ALL', label: 'Todos los estados' }
        ].map(filter => (
          <button
            key={filter.value}
            type="button"
            onClick={() => setStatusFilter(filter.value)}
            className={`px-4 py-2 rounded-xl text-xs font-semibold transition ${
              statusFilter === filter.value
                ? 'bg-amber-500/20 text-amber-300 border border-amber-500/40'
                : 'bg-slate-900/60 text-slate-400 border border-slate-800'
            }`}
          >
            {filter.label}
          </button>
        ))}
      </div>

      {/* Priority Filter Bar */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1">
        {['ALL', 'EXPRESS', 'ESTANDAR', 'ECONOMICO'].map(p => (
          <button
            key={p}
            onClick={() => setPriorityFilter(p)}
            className={`px-4 py-2 rounded-xl text-xs font-semibold transition ${
              priorityFilter === p
                ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/40 shadow-sm'
                : 'bg-slate-900/60 text-slate-400 hover:text-white border border-slate-800'
            }`}
          >
            {p === 'ALL' ? 'Todos los Pedidos' : p}
          </button>
        ))}
      </div>

      {/* Orders Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredOrders.map(o => {
          const assignedRoute = routesByOrder.get(o.pedido_id);
          const canEditAssignment = assignedRoute?.estado === 'PLANIFICADA'
            && !assignedRoute.detalles?.some(detail => detail.hora_real_entrega);
          return (
          <div key={o.pedido_id} className="glass-card p-5 space-y-3.5 relative overflow-hidden">
            <div className="flex items-start justify-between gap-2">
              <div className="flex items-start gap-2">
                {o.estado === 'PENDIENTE' && (
                  <input
                    type="checkbox"
                    aria-label={`Seleccionar pedido de ${o.cliente?.nombre_negocio || 'bodega'}`}
                    checked={selectedOrderIds.includes(o.pedido_id)}
                    onChange={event => setSelectedOrderIds(current => (
                      event.target.checked
                        ? [...current, o.pedido_id]
                        : current.filter(id => id !== o.pedido_id)
                    ))}
                    className="mt-1 accent-emerald-500"
                  />
                )}
                <h3 className="font-bold text-white text-base leading-tight">
                  {o.cliente?.nombre_negocio || 'Bodega'}
                </h3>
              </div>
              <span className={`text-[10px] font-extrabold px-2.5 py-1 rounded-full border shrink-0 ${
                o.prioridad === 'EXPRESS'
                  ? 'bg-red-500/20 text-red-300 border-red-500/40 animate-pulse'
                  : 'bg-blue-500/20 text-blue-300 border-blue-500/40'
              }`}>
                {o.prioridad}
              </span>
            </div>

            <div className="text-xs text-slate-300 space-y-2 bg-slate-950/60 p-3 rounded-xl border border-slate-800">
              <div className="flex items-start gap-1.5 text-slate-300">
                <MapPin className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                <span className="truncate">{o.punto_referencia || 'Sin referencia registrada'}</span>
              </div>
              <div className="flex justify-between text-slate-400 text-[11px] pt-1 border-t border-slate-800/80">
                <span>Distrito: <strong className="text-white font-semibold">{o.cliente?.distrito || 'Huancayo'}</strong></span>
                <span>Peso: <strong className="text-white font-semibold">{o.peso_kg} kg</strong></span>
              </div>
            </div>

            <div className="flex items-center justify-between text-xs pt-1">
              <span className="text-slate-400 flex items-center gap-1">
                <Clock className="w-3.5 h-3.5 text-amber-400" /> Ventana:
              </span>
              <span className="font-mono text-emerald-400 font-bold bg-emerald-500/10 px-2.5 py-0.5 rounded-md border border-emerald-500/30">
                {new Date(o.ventana_inicio).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })} - {new Date(o.ventana_fin).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
              </span>
            </div>
            <div className="order-state-row">
              <span>Estado del pedido</span>
              <strong className={`order-state order-state--${String(o.estado || 'PENDIENTE').toLowerCase()}`}>{o.estado || 'PENDIENTE'}</strong>
            </div>
            {assignedRoute && (
              <div className="rounded-lg border border-slate-700 bg-slate-950/60 p-3 text-xs space-y-1">
                <p className="text-slate-300">
                  Conductor: <strong className="text-white">{assignedRoute.conductor?.nombre || 'Sin conductor'}</strong>
                </p>
                <p className="text-slate-300">
                  Vehículo: <strong className="text-white">{assignedRoute.vehiculo?.placa || 'Sin vehículo'}</strong>
                </p>
                <p className="text-slate-300">
                  Asignación: <strong className="text-emerald-300">
                    {assignedRoute.origen === 'MANUAL' ? 'Manual' : 'Optimizador'} · {assignedRoute.estado}
                  </strong>
                </p>
                {canEditAssignment && (
                  <>
                    <ChangeRouteDriver route={assignedRoute} onChanged={loadData} />
                    <button
                      type="button"
                      className="btn-secondary mt-2 w-full"
                      onClick={() => void openAssignment(
                        assignedRoute.detalles.map(detail => detail.pedido_id),
                        assignedRoute
                      )}
                    >
                      Cambiar conductor o vehículo
                    </button>
                  </>
                )}
              </div>
            )}
            {canManageAssignments && o.estado === 'PENDIENTE' && (
              <button
                type="button"
                className="btn-primary w-full"
                disabled={Boolean(routesError)}
                onClick={() => void openAssignment([o.pedido_id])}
              >
                Asignar a flota
              </button>
            )}
            {canDeleteOrders && (
              <button
                type="button"
                className="btn-secondary w-full border-red-500/30 text-red-200 hover:bg-red-500/10"
                disabled={deletingOrderId === o.pedido_id}
                onClick={() => void handleDeleteOrder(o)}
              >
                <Trash2 className="mr-1 inline h-4 w-4" />
                {deletingOrderId === o.pedido_id ? 'Procesando...' : 'Eliminar pedido'}
              </button>
            )}
          </div>
          );
        })}
      </div>

      {showAssignmentModal && (
        <div className="fixed inset-0 z-[55] overflow-y-auto bg-slate-950/85 backdrop-blur-md">
          <div className="flex min-h-full items-center justify-center p-3 sm:p-4">
            <div
              role="dialog"
              aria-modal="true"
              aria-labelledby="manual-assignment-title"
              className="glass-panel w-full max-w-lg max-h-[calc(100vh-2rem)] overflow-y-auto p-5 sm:p-6 border-slate-700 shadow-2xl"
              style={{ maxHeight: 'calc(100dvh - 2rem)' }}
            >
              <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
                <div>
                  <h3 id="manual-assignment-title" className="text-lg font-bold text-white">
                    {assignmentRoute ? 'Cambiar asignación manual' : 'Asignar pedidos'}
                  </h3>
                  <p className="text-xs text-slate-400 mt-1">
                    {assignmentOrderIds.length} pedido(s) · {assignmentOptions.peso_total_kg || 0} kg · {assignmentDate}
                  </p>
                </div>
                <button
                  type="button"
                  aria-label="Cerrar asignación"
                  onClick={() => setShowAssignmentModal(false)}
                  className="text-slate-400 hover:text-white"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              <div className="mb-4 rounded-lg border border-slate-800 bg-slate-950/60 p-3">
                <label className="block text-xs font-semibold text-slate-300">
                  Fecha de reparto
                  <input
                    type="date"
                    required
                    className="form-input mt-1 bg-slate-900"
                    value={assignmentDate}
                    onChange={event => {
                      void refreshAssignmentOptions(
                        event.target.value,
                        assignmentOrderIds,
                        assignmentRoute
                      );
                    }}
                  />
                </label>
                <ul className="mt-2 space-y-1">
                  {assignmentScheduleOrders.map(order => (
                    <li key={order.pedido_id} className="flex justify-between gap-3 text-xs text-slate-400">
                      <span className="truncate">{order.cliente?.nombre_negocio || 'Pedido'}</span>
                      <span className="shrink-0 font-mono">
                        {new Date(order.ventana_inicio).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                        {' - '}
                        {new Date(order.ventana_fin).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                      </span>
                    </li>
                  ))}
                </ul>
                <p className="mt-2 text-[11px] text-slate-500">
                  La ruta debe coincidir con la fecha y las ventanas horarias registradas para cada pedido.
                </p>
              </div>

              {assignmentError && (
                <p role="alert" className="mb-4 p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-200 text-sm">
                  {assignmentError}
                </p>
              )}
              {assignmentLoading ? (
                <p role="status" className="text-slate-300">Consultando conductores y vehículos disponibles...</p>
              ) : (
                <form onSubmit={handleSaveAssignment} className="space-y-4">
                  <label className="block text-xs text-slate-300 font-semibold">
                    Conductor operativo
                    <select
                      required
                      className="form-input mt-1 bg-slate-900"
                      value={assignmentForm.conductor_id}
                      onChange={event => setAssignmentForm(current => ({
                        ...current,
                        conductor_id: event.target.value
                      }))}
                    >
                      <option value="">Seleccione un conductor disponible</option>
                      {assignmentOptions.conductores.map(driver => (
                        <option key={driver.conductor_id} value={driver.conductor_id}>
                          {driver.nombre} · {driver.horas_conducidas_dia} h conducidas
                        </option>
                      ))}
                    </select>
                  </label>

                  <label className="block text-xs text-slate-300 font-semibold">
                    Vehículo compatible
                    <select
                      required
                      className="form-input mt-1 bg-slate-900"
                      value={assignmentForm.vehiculo_id}
                      onChange={event => setAssignmentForm(current => ({
                        ...current,
                        vehiculo_id: event.target.value
                      }))}
                    >
                      <option value="">Seleccione un vehículo disponible</option>
                      {assignmentOptions.vehiculos.map(vehicle => (
                        <option key={vehicle.vehiculo_id} value={vehicle.vehiculo_id}>
                          {vehicle.placa} · capacidad {vehicle.capacidad_kg} kg
                        </option>
                      ))}
                    </select>
                  </label>

                  {!assignmentOptions.conductores.length && (
                    <div role="status" className="rounded-lg border border-amber-500/30 bg-amber-500/10 p-3 text-sm text-amber-100">
                      <p className="font-semibold">No hay conductores disponibles para esa fecha.</p>
                      {assignmentOptions.conductores_no_disponibles?.length > 0 && (
                        <ul className="mt-2 space-y-1 text-xs text-amber-200">
                          {assignmentOptions.conductores_no_disponibles.map(driver => (
                            <li key={driver.conductor_id}>
                              <strong>{driver.nombre}:</strong> {driver.motivo}
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  )}
                  {!assignmentOptions.vehiculos.length && (
                    <div role="status" className="rounded-lg border border-amber-500/30 bg-amber-500/10 p-3 text-sm text-amber-100">
                      <p className="font-semibold">No hay vehículos disponibles con capacidad suficiente.</p>
                      {assignmentOptions.vehiculos_no_disponibles?.length > 0 && (
                        <ul className="mt-2 space-y-1 text-xs text-amber-200">
                          {assignmentOptions.vehiculos_no_disponibles.map(vehicle => (
                            <li key={vehicle.vehiculo_id}>
                              <strong>{vehicle.placa}:</strong> {vehicle.motivo}
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  )}
                  <p className="text-xs text-slate-400">
                    La compatibilidad final de ventanas horarias y RN-003 se valida en el servidor antes de guardar.
                  </p>

                  <div className="flex justify-end gap-2 pt-3 border-t border-slate-800">
                    <button
                      type="button"
                      className="btn-secondary"
                      onClick={() => setShowAssignmentModal(false)}
                    >
                      Cancelar
                    </button>
                    <button
                      type="submit"
                      className="btn-primary"
                      disabled={assignmentSaving || !assignmentOptions.conductores.length || !assignmentOptions.vehiculos.length}
                    >
                      {assignmentSaving ? 'Validando y guardando...' : assignmentRoute ? 'Guardar cambios' : 'Crear asignación'}
                    </button>
                  </div>
                </form>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Registration Modal */}
      {showModal && !showClientForm && (
        <div className="fixed inset-0 z-50 overflow-y-auto bg-slate-950/80 backdrop-blur-md animate-fade-in">
          <div className="flex min-h-full items-center justify-center p-3 sm:p-4">
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="new-order-title"
            className="glass-panel w-full max-w-lg max-h-[calc(100vh-2rem)] overflow-y-auto p-5 sm:p-6 border-slate-700 space-y-4 shadow-2xl relative"
            style={{ maxHeight: 'calc(100dvh - 2rem)' }}
          >
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 id="new-order-title" className="text-lg font-bold text-white flex items-center gap-2">
                <Package className="w-5 h-5 text-amber-400" /> Nuevo Pedido Georreferenciado
              </h3>
              <button type="button" aria-label="Cerrar formulario" onClick={() => setShowModal(false)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            {clientsError && (
              <div role="alert" className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-200 text-sm">
                No se pudieron cargar los clientes: {clientsError}
              </div>
            )}

            {error && (
              <div role="alert" className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-xs flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-3.5 text-xs">
              <div>
                <label htmlFor="client-search" className="block text-slate-300 mb-1 font-semibold">Cliente / Bodega Destino</label>
                <div className="relative">
                  <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400 pointer-events-none" />
                  <input
                    id="client-search"
                    type="text"
                    role="combobox"
                    aria-autocomplete="list"
                    aria-expanded={clientOptionsOpen}
                    aria-controls="client-options"
                    aria-required="true"
                    autoComplete="off"
                    placeholder="Buscar por nombre de negocio o bodega"
                    value={clientSearch}
                    onFocus={() => setClientOptionsOpen(true)}
                    onChange={event => handleClientSearch(event.target.value)}
                    onKeyDown={event => {
                      if (event.key === 'Escape') setClientOptionsOpen(false);
                    }}
                    className="form-input bg-slate-900 pl-10"
                  />
                  {clientOptionsOpen && (
                    <div id="client-options" role="listbox" className="absolute z-20 mt-1 max-h-56 w-full overflow-y-auto rounded-lg border border-slate-700 bg-slate-900 shadow-xl">
                      {clientsLoading ? (
                        <p role="status" className="p-3 text-slate-300">Cargando clientes...</p>
                      ) : clients.length === 0 ? (
                        <p className="p-3 text-amber-200">No hay clientes registrados</p>
                      ) : filteredClients.length === 0 ? (
                        <p className="p-3 text-slate-300">No se encontraron clientes con ese nombre o distrito.</p>
                      ) : filteredClients.map(client => (
                        <button
                          key={client.cliente_id}
                          type="button"
                          role="option"
                          aria-selected={form.cliente_id === client.cliente_id}
                          onMouseDown={event => event.preventDefault()}
                          onClick={() => selectClient(client)}
                          className="block w-full px-3 py-2 text-left text-slate-200 hover:bg-slate-800"
                        >
                          <span className="block font-semibold">{client.nombre_negocio}</span>
                          <span className="block text-xs text-slate-400">{client.distrito}</span>
                        </button>
                      ))}
                    </div>
                  )}
                </div>
                {!clientsLoading && clients.length === 0 && !clientsError && (
                  <p role="status" className="mt-2 text-amber-200">No hay clientes registrados</p>
                )}
                <button
                  type="button"
                  className="mt-2 text-emerald-300 hover:text-emerald-200 underline underline-offset-2"
                  onClick={() => {
                    setShowClientForm(true);
                    setClientError(null);
                  }}
                >
                  Registrar nuevo cliente
                </button>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Latitud GPS</label>
                  <input
                    type="number"
                    step="0.0001"
                    min="-12.3"
                    max="-11.8"
                    required
                    value={form.latitud}
                    onChange={e => setForm(current => ({ ...current, latitud: e.target.value }))}
                    className="form-input font-mono"
                  />
                </div>
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Longitud GPS</label>
                  <input
                    type="number"
                    step="0.0001"
                    min="-75.5"
                    max="-75.0"
                    required
                    value={form.longitud}
                    onChange={e => setForm(current => ({ ...current, longitud: e.target.value }))}
                    className="form-input font-mono"
                  />
                </div>
              </div>

              <div>
                <label className="block text-slate-300 mb-1 font-semibold">Punto de Referencia (Dirección Local)</label>
                <input
                  type="text"
                  placeholder="Ej. Frente al Mercado Mayorista, paradero Molinos"
                  value={form.punto_referencia}
                  onChange={e => setForm(current => ({ ...current, punto_referencia: e.target.value }))}
                  className="form-input"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Peso (kg)</label>
                  <input
                    type="number"
                    step="0.1"
                    min="0.1"
                    required
                    value={form.peso_kg}
                    onChange={e => setForm(current => ({ ...current, peso_kg: e.target.value }))}
                    className="form-input"
                  />
                </div>
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Prioridad</label>
                  <select
                    value={form.prioridad}
                    onChange={e => setForm(current => ({ ...current, prioridad: e.target.value }))}
                    className="form-input bg-slate-900"
                  >
                    <option value="EXPRESS">EXPRESS (Urgente)</option>
                    <option value="ESTANDAR">ESTÁNDAR</option>
                    <option value="ECONOMICO">ECONÓMICO</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Hora Inicio Ventana</label>
                  <input
                    type="time"
                    required
                    value={form.ventana_inicio}
                    onChange={e => setForm(current => ({ ...current, ventana_inicio: e.target.value }))}
                    className="form-input"
                  />
                </div>
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Hora Fin Ventana</label>
                  <input
                    type="time"
                    required
                    value={form.ventana_fin}
                    onChange={e => setForm(current => ({ ...current, ventana_fin: e.target.value }))}
                    className="form-input"
                  />
                </div>
              </div>

              <div className="flex justify-end gap-2 pt-4 border-t border-slate-800">
                <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
                <button type="submit" className="btn-primary" disabled={savingOrder}>
                  {savingOrder ? 'Guardando pedido...' : 'Guardar Pedido'}
                </button>
              </div>
            </form>
          </div>
          </div>
        </div>
      )}

      {showClientForm && (
        <div className="fixed inset-0 z-[60] overflow-y-auto bg-slate-950/85 backdrop-blur-md animate-fade-in">
          <div className="flex min-h-full items-center justify-center p-3 sm:p-4">
            <div
              role="dialog"
              aria-modal="true"
              aria-labelledby="new-client-title"
              className="glass-panel w-full max-w-lg max-h-[calc(100vh-2rem)] overflow-y-auto p-5 sm:p-6 border-slate-700 shadow-2xl relative"
              style={{ maxHeight: 'calc(100dvh - 2rem)' }}
            >
              <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
                <h3 id="new-client-title" className="text-lg font-bold text-white">Registrar nuevo cliente</h3>
                <button
                  type="button"
                  aria-label="Cerrar registro de cliente"
                  onClick={() => {
                    setShowClientForm(false);
                    setClientError(null);
                  }}
                  className="text-slate-400 hover:text-white"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              {clientError && (
                <p role="alert" className="mb-4 p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-200 text-sm">
                  {clientError}
                </p>
              )}

              <form onSubmit={handleCreateClient} className="space-y-3">
                <div>
                  <label htmlFor="new-client-name" className="block text-slate-300 mb-1 font-semibold">Nombre del negocio o bodega</label>
                  <input
                    id="new-client-name"
                    type="text"
                    required
                    maxLength="150"
                    value={clientForm.nombre_negocio}
                    onChange={event => setClientForm(current => ({ ...current, nombre_negocio: event.target.value }))}
                    className="form-input"
                  />
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label htmlFor="new-client-district" className="block text-slate-300 mb-1 font-semibold">Distrito</label>
                    <select
                      id="new-client-district"
                      value={clientForm.distrito}
                      onChange={event => handleClientDistrictChange(event.target.value)}
                      className="form-input bg-slate-900"
                    >
                      {Object.keys(districts).map(district => (
                        <option key={district} value={district}>{district}</option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label htmlFor="new-client-contact" className="block text-slate-300 mb-1 font-semibold">Contacto</label>
                    <input
                      id="new-client-contact"
                      type="tel"
                      value={clientForm.contacto}
                      onChange={event => setClientForm(current => ({ ...current, contacto: event.target.value }))}
                      className="form-input"
                    />
                  </div>
                </div>
                <div>
                  <label htmlFor="new-client-address" className="block text-slate-300 mb-1 font-semibold">Dirección de referencia</label>
                  <input
                    id="new-client-address"
                    type="text"
                    value={clientForm.direccion_referencia}
                    onChange={event => setClientForm(current => ({ ...current, direccion_referencia: event.target.value }))}
                    className="form-input"
                  />
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label htmlFor="new-client-latitude" className="block text-slate-300 mb-1 font-semibold">Latitud GPS</label>
                    <input
                      id="new-client-latitude"
                      type="number"
                      step="0.0001"
                      min="-12.3"
                      max="-11.8"
                      required
                      value={clientForm.latitud}
                      onChange={event => setClientForm(current => ({ ...current, latitud: event.target.value }))}
                      className="form-input font-mono"
                    />
                  </div>
                  <div>
                    <label htmlFor="new-client-longitude" className="block text-slate-300 mb-1 font-semibold">Longitud GPS</label>
                    <input
                      id="new-client-longitude"
                      type="number"
                      step="0.0001"
                      min="-75.5"
                      max="-75.0"
                      required
                      value={clientForm.longitud}
                      onChange={event => setClientForm(current => ({ ...current, longitud: event.target.value }))}
                      className="form-input font-mono"
                    />
                  </div>
                </div>
                <div className="flex justify-end gap-2 pt-3 border-t border-slate-800">
                  <button
                    type="button"
                    className="btn-secondary"
                    onClick={() => {
                      setShowClientForm(false);
                      setClientError(null);
                    }}
                  >
                    Cancelar
                  </button>
                  <button type="submit" className="btn-primary" disabled={savingClient}>
                    {savingClient ? 'Guardando cliente...' : 'Guardar cliente'}
                  </button>
                </div>
              </form>
            </div>
          </div>
        </div>
      )}

    </div>
  );
};
