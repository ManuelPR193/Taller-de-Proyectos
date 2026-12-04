import React, { useEffect, useState } from 'react';
import { api, today } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { Truck, Plus, AlertCircle, ShieldAlert, CheckCircle2, X, Pencil, Trash2 } from 'lucide-react';

export const Vehiculos = () => {
  const { user } = useAuth();
  const canDeleteVehicles = user?.rol === 'ADMINISTRADOR';
  const [vehicles, setVehicles] = useState([]);
  const [routes, setRoutes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [routesError, setRoutesError] = useState(false);
  const [filterType, setFilterType] = useState('ALL');
  const [vehicleStatusFilter, setVehicleStatusFilter] = useState('ACTIVOS');
  const [showModal, setShowModal] = useState(false);
  const [editingVehicle, setEditingVehicle] = useState(null);
  const [showAssignmentModal, setShowAssignmentModal] = useState(false);
  const [assignmentVehicle, setAssignmentVehicle] = useState(null);
  const [assignmentRoute, setAssignmentRoute] = useState(null);
  const [assignmentOptions, setAssignmentOptions] = useState({
    conductores: [],
    conductores_no_disponibles: [],
    vehiculos: []
  });
  const [assignmentForm, setAssignmentForm] = useState({ conductor_id: '', vehiculo_id: '' });
  const [assignmentLoading, setAssignmentLoading] = useState(false);
  const [assignmentSaving, setAssignmentSaving] = useState(false);
  const [deletingVehicle, setDeletingVehicle] = useState(null);
  const [deletionReason, setDeletionReason] = useState('');
  const [deletionError, setDeletionError] = useState('');
  const [deletionSaving, setDeletionSaving] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState(null);

  const [form, setForm] = useState({
    placa: '',
    tipo: 'CAMIONETA',
    capacidad_kg: 800,
    consumo_km_l: 12.5,
    factor_emision_co2: 0.22,
    anio_fabricacion: 2022
  });

  const loadVehicles = async () => {
    setLoading(true);
    const [vehicleResult, routeResult] = await Promise.allSettled([
      api.getVehicles(vehicleStatusFilter),
      api.getRoutes(today())
    ]);
    const failures = [];
    if (vehicleResult.status === 'fulfilled') {
      setVehicles(vehicleResult.value);
    } else {
      failures.push(`Vehículos: ${vehicleResult.reason instanceof Error
        ? vehicleResult.reason.message
        : String(vehicleResult.reason || 'no se pudieron cargar.')}`);
    }
    if (routeResult.status === 'fulfilled') {
      setRoutes(routeResult.value);
      setRoutesError(false);
    } else {
      setRoutesError(true);
      failures.push(`Asignaciones: ${routeResult.reason instanceof Error
        ? routeResult.reason.message
        : String(routeResult.reason || 'no se pudieron cargar.')}`);
    }
    setError(failures.length ? failures.join(' ') : null);
    setLoading(false);
  };

  useEffect(() => {
    loadVehicles();
  }, [vehicleStatusFilter]);

  const openCreateVehicle = () => {
    setEditingVehicle(null);
    setForm({
      placa: '',
      tipo: 'CAMIONETA',
      capacidad_kg: 800,
      consumo_km_l: 12.5,
      factor_emision_co2: 0.22,
      anio_fabricacion: 2022
    });
    setError(null);
    setShowModal(true);
  };

  const openEditVehicle = vehicle => {
    setEditingVehicle(vehicle);
    setForm({
      placa: vehicle.placa,
      tipo: vehicle.tipo,
      capacidad_kg: vehicle.capacidad_kg,
      consumo_km_l: vehicle.consumo_km_l,
      factor_emision_co2: vehicle.factor_emision_co2,
      anio_fabricacion: vehicle.anio_fabricacion
    });
    setError(null);
    setShowModal(true);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      const vehiclePayload = {
        ...form,
        capacidad_kg: parseFloat(form.capacidad_kg),
        consumo_km_l: parseFloat(form.consumo_km_l),
        factor_emision_co2: parseFloat(form.factor_emision_co2),
        anio_fabricacion: parseInt(form.anio_fabricacion, 10)
      };
      if (editingVehicle) {
        await api.updateVehicle(editingVehicle.vehiculo_id, vehiclePayload);
      } else {
        await api.createVehicle(vehiclePayload);
      }
      setShowModal(false);
      setEditingVehicle(null);
      setForm({
        placa: '',
        tipo: 'CAMIONETA',
        capacidad_kg: 800,
        consumo_km_l: 12.5,
        factor_emision_co2: 0.22,
        anio_fabricacion: 2022
      });
      if (vehicleStatusFilter === 'ACTIVOS') await loadVehicles();
      else setVehicleStatusFilter('ACTIVOS');
    } catch (err) {
      setError(err.message);
    }
  };

  const filteredVehicles = vehicles.filter(v => {
    return filterType === 'ALL' || v.tipo === filterType;
  });

  const changeStatus = async (vehicle, estado) => {
    setError(null);
    try {
      const result = await api.updateVehicleStatus(vehicle.vehiculo_id, estado);
      if (result.advertencia) setError(result.advertencia);
      loadVehicles();
    } catch (err) {
      setError(err.message);
    }
  };

  const openVehicleDeletion = vehicle => {
    setDeletingVehicle(vehicle);
    setDeletionReason('');
    setDeletionError('');
  };

  const handleVehicleDeletion = async event => {
    event.preventDefault();
    const reason = deletionReason.trim();
    if (reason.length < 3) {
      setDeletionError('Indique un motivo de al menos 3 caracteres.');
      return;
    }
    if (!window.confirm(
      `¿Confirma eliminar o dar de baja el vehículo ${deletingVehicle.placa}?`
    )) return;

    setDeletionSaving(true);
    setDeletionError('');
    try {
      const result = await api.deleteVehicle(deletingVehicle.vehiculo_id, reason);
      setDeletingVehicle(null);
      setDeletionReason('');
      setMessage(result.resultado === 'DADO_DE_BAJA'
        ? `${result.placa} fue dado de baja; su historial de rutas se conserva.`
        : `${result.placa} fue eliminado.`);
      await loadVehicles();
    } catch (deleteError) {
      setDeletionError(deleteError.message || 'No se pudo eliminar o dar de baja el vehículo.');
    } finally {
      setDeletionSaving(false);
    }
  };

  const openAssignment = async (vehicle, route = null) => {
    setAssignmentVehicle(vehicle);
    setAssignmentRoute(route);
    setAssignmentOptions({
      conductores: [],
      conductores_no_disponibles: [],
      vehiculos: []
    });
    setError(null);
    setAssignmentLoading(true);
    setShowAssignmentModal(true);
    try {
      const options = await api.getManualAssignmentOptions({
        fecha: today(),
        pedidoIds: route?.detalles?.map(detail => detail.pedido_id) || [],
        excluirRutaId: route?.ruta_id
      });
      setAssignmentOptions(options);
      setAssignmentForm({
        conductor_id: route?.conductor_id || options.conductores[0]?.conductor_id || '',
        vehiculo_id: vehicle.vehiculo_id
      });
    } catch (optionsError) {
      setError(optionsError.message || 'No se pudo consultar la disponibilidad.');
    } finally {
      setAssignmentLoading(false);
    }
  };

  const saveAssignment = async event => {
    event.preventDefault();
    setError(null);
    setAssignmentSaving(true);
    try {
      if (assignmentRoute) {
        await api.updateManualAssignment(assignmentRoute.ruta_id, assignmentForm);
      } else {
        await api.createManualAssignment({
          ...assignmentForm,
          fecha: today(),
          pedido_ids: []
        });
      }
      setShowAssignmentModal(false);
      setAssignmentVehicle(null);
      setAssignmentRoute(null);
      await loadVehicles();
    } catch (saveError) {
      setError(saveError.message || 'No se pudo guardar la asignación del vehículo.');
    } finally {
      setAssignmentSaving(false);
    }
  };

  const releaseAssignment = async route => {
    setError(null);
    try {
      await api.releaseManualAssignment(route.ruta_id);
      await loadVehicles();
    } catch (releaseError) {
      setError(releaseError.message || 'No se pudo liberar la asignación.');
    }
  };

  return (
    <div className="space-y-6 pb-12 operations-detail-page fleet-page">

      {/* Header Banner */}
      <div className="glass-panel p-6 border-slate-800 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white flex items-center gap-2.5">
            <Truck className="w-6 h-6 text-emerald-300" /> Gestión de Flota de Vehículos (RF-001)
          </h2>
          <p className="text-slate-400 text-sm mt-1">
            Registro de unidades con factor de emisión de CO₂ y control automático de antigüedad (RN-002).
          </p>
        </div>
        <button onClick={openCreateVehicle} className="btn-primary shrink-0">
          <Plus className="w-4 h-4" /> Registrar Vehículo
        </button>
      </div>

      {/* Filter Tabs */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1">
        {['ALL', 'FURGON', 'CAMIONETA', 'MOTO'].map(t => (
          <button
            key={t}
            onClick={() => setFilterType(t)}
            className={`px-4 py-2 rounded-xl text-xs font-semibold transition ${
              filterType === t
                ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/40 shadow-sm'
                : 'bg-slate-900/60 text-slate-400 hover:text-white border border-slate-800'
            }`}
          >
            {t === 'ALL' ? 'Todos los Vehículos' : t}
          </button>
        ))}
      </div>

      {canDeleteVehicles && (
        <div className="flex items-center gap-2" role="group" aria-label="Filtrar vehículos">
          {[
            ['ACTIVOS', 'Activos'],
            ['INACTIVOS', 'Dados de baja']
          ].map(([value, label]) => (
            <button
              key={value}
              type="button"
              onClick={() => setVehicleStatusFilter(value)}
              aria-pressed={vehicleStatusFilter === value}
              className={`px-4 py-2 rounded-xl text-xs font-semibold transition ${
                vehicleStatusFilter === value
                  ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/40'
                  : 'bg-slate-900/60 text-slate-400 hover:text-white border border-slate-800'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      )}

      {error && (
        <div role="alert" className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-200 text-sm flex items-center justify-between gap-3">
          <span>{error}</span>
          {routesError && (
            <button type="button" className="btn-secondary shrink-0" onClick={() => void loadVehicles()}>
              Reintentar carga
            </button>
          )}
        </div>
      )}
      {message && (
        <p role="status" className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-3 text-sm text-emerald-200">
          {message}
        </p>
      )}
      {loading && <p role="status" className="text-sm text-slate-400">Cargando flota y asignaciones...</p>}

      {/* Vehicles Grid */}
      {!loading && !filteredVehicles.length && (
        <p role="status" className="text-sm text-slate-400">
          No hay vehículos {vehicleStatusFilter === 'INACTIVOS' ? 'dados de baja' : 'activos'} para este filtro.
        </p>
      )}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredVehicles.map(v => {
          const assignedRoute = routes.find(route => (
            v.estado !== 'INACTIVO'
            && route.vehiculo_id === v.vehiculo_id
            && ['PLANIFICADA', 'EN_PROGRESO'].includes(route.estado)
            && route.conductor
            && route.conductor.estado !== 'INACTIVO'
          ));
          const canManageAssignment = assignedRoute?.estado === 'PLANIFICADA'
            && !assignedRoute.detalles?.some(detail => detail.hora_real_entrega);
          return (
          <div
            key={v.vehiculo_id}
            className={`glass-card p-5 space-y-3.5 relative overflow-hidden ${
              v.es_alto_emisor ? 'border-amber-500/40 bg-gradient-to-b from-amber-950/20 to-slate-900/80' : ''
            }`}
          >
            <div className="flex items-center justify-between">
              <span className="font-mono font-extrabold text-xl text-white tracking-wider">{v.placa}</span>
              <span className="badge-eco">{v.tipo}</span>
            </div>

            {/* RN-002 Warning Badge */}
            {v.es_alto_emisor && (
              <div className="badge-warning flex items-center gap-1.5 w-full justify-center py-1">
                <ShieldAlert className="w-4 h-4 shrink-0" />
                <span>Alto Factor Emisión (RN-002: &gt;15 años)</span>
              </div>
            )}

            <div className="grid grid-cols-2 gap-2 text-xs text-slate-300 pt-2 border-t border-slate-800/80">
              <div className="bg-slate-950/60 p-2 rounded-lg border border-slate-800">
                <span className="text-slate-400 text-[10px] block">Capacidad</span>
                <strong className="text-white font-bold">{v.capacidad_kg} kg</strong>
              </div>
              <div className="bg-slate-950/60 p-2 rounded-lg border border-slate-800">
                <span className="text-slate-400 text-[10px] block">Consumo</span>
                <strong className="text-white font-bold">{v.consumo_km_l} km/L</strong>
              </div>
              <div className="bg-slate-950/60 p-2 rounded-lg border border-slate-800">
                <span className="text-slate-400 text-[10px] block">Factor CO₂</span>
                <strong className="text-emerald-400 font-bold">{v.factor_emision_co2} kg/km</strong>
              </div>
              <div className="bg-slate-950/60 p-2 rounded-lg border border-slate-800">
                <span className="text-slate-400 text-[10px] block">Año Fab.</span>
                <strong className="text-white font-bold">{v.anio_fabricacion}</strong>
              </div>
            </div>

            <div className="text-[11px] text-slate-400 flex items-center justify-between pt-1">
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                <span>Estado: <strong className="text-emerald-300">{v.estado}</strong></span>
              </span>
            </div>
            <div className="rounded-lg border border-slate-800 bg-slate-950/60 p-3 text-xs">
              <span className="text-slate-400">Conductor asignado: </span>
              <strong className="text-white">
                {assignedRoute?.conductor?.nombre || 'Ninguno'}
              </strong>
              {assignedRoute && (
                <p className="mt-1 text-slate-400">
                  {assignedRoute.origen === 'MANUAL' ? 'Asignación manual' : 'Asignación del optimizador'}
                  {' · '}{assignedRoute.estado}
                </p>
              )}
            </div>
            <button
              type="button"
              className="btn-secondary w-full text-xs"
              onClick={() => openEditVehicle(v)}
            >
              <Pencil className="w-3.5 h-3.5" /> Editar vehículo
            </button>
            {canDeleteVehicles && (
              <button
                type="button"
                className="btn-secondary w-full text-xs text-red-200 hover:text-red-100"
                onClick={() => openVehicleDeletion(v)}
                disabled={v.estado === 'INACTIVO'}
                title={v.estado === 'INACTIVO' ? 'El vehículo ya está dado de baja.' : undefined}
              >
                <Trash2 className="w-3.5 h-3.5" />
                {v.estado === 'INACTIVO' ? 'Vehículo dado de baja' : 'Eliminar vehículo'}
              </button>
            )}
            {!routesError && v.estado === 'DISPONIBLE' && !assignedRoute && (
              <button
                type="button"
                className="btn-primary w-full text-xs"
                onClick={() => void openAssignment(v)}
              >
                Asignar a conductor
              </button>
            )}
            {!routesError && canManageAssignment && v.estado !== 'INACTIVO' && (
              <div className="grid grid-cols-2 gap-2">
                <button
                  type="button"
                  className="btn-secondary text-xs"
                  onClick={() => void openAssignment(v, assignedRoute)}
                >
                  Cambiar asignación
                </button>
                <button
                  type="button"
                  className="btn-secondary text-xs"
                  onClick={() => void releaseAssignment(assignedRoute)}
                >
                  Liberar
                </button>
              </div>
            )}
            {v.estado !== 'INACTIVO' && (
              <button type="button" className="btn-secondary w-full text-xs"
                onClick={() => changeStatus(v, v.estado === 'MANTENIMIENTO' ? 'DISPONIBLE' : 'MANTENIMIENTO')}>
                {v.estado === 'MANTENIMIENTO' ? 'Marcar disponible' : 'Reportar avería y reasignar'}
              </button>
            )}
          </div>
          );
        })}
      </div>

      {deletingVehicle && (
        <div className="fixed inset-0 z-[60] bg-slate-950/85 backdrop-blur-md flex items-center justify-center p-4">
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="vehicle-delete-title"
            className="glass-panel w-full max-w-md p-6 border-slate-700 space-y-4 shadow-2xl"
          >
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div>
                <h3 id="vehicle-delete-title" className="text-lg font-bold text-white">
                  Eliminar vehículo {deletingVehicle.placa}
                </h3>
                <p className="mt-1 text-xs text-slate-400">
                  Si tiene historial de rutas, se dará de baja conservando el historial.
                </p>
              </div>
              <button
                type="button"
                aria-label="Cerrar"
                onClick={() => setDeletingVehicle(null)}
                className="text-slate-400 hover:text-white"
                disabled={deletionSaving}
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            {deletionError && (
              <p role="alert" className="rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-200">
                {deletionError}
              </p>
            )}
            <form onSubmit={handleVehicleDeletion} className="space-y-4">
              <label className="block text-sm text-slate-300">
                Motivo
                <textarea
                  required
                  minLength={3}
                  maxLength={500}
                  value={deletionReason}
                  onChange={event => setDeletionReason(event.target.value)}
                  className="form-input mt-1 min-h-24"
                  placeholder="Indique por qué se elimina o da de baja este vehículo."
                />
              </label>
              <div className="flex justify-end gap-2 border-t border-slate-800 pt-3">
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setDeletingVehicle(null)}
                  disabled={deletionSaving}
                >
                  Cancelar
                </button>
                <button type="submit" className="btn-primary" disabled={deletionSaving}>
                  {deletionSaving ? 'Procesando...' : 'Confirmar eliminación'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Registration Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-md flex items-center justify-center p-4 animate-fade-in">
          <div className="glass-panel w-full max-w-md p-6 border-slate-700 space-y-4 shadow-2xl relative">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-lg font-bold text-white flex items-center gap-2">
                <Truck className="w-5 h-5 text-emerald-400" />
                {editingVehicle ? `Editar ${editingVehicle.placa}` : 'Nuevo Vehículo de Flota'}
              </h3>
              <button onClick={() => setShowModal(false)} className="text-slate-400 hover:text-white">
                <X className="w-5 h-5" />
              </button>
            </div>

            {error && (
              <div className="p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-300 text-xs flex items-center gap-2">
                <AlertCircle className="w-4 h-4 shrink-0" />
                <span>{error}</span>
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-3.5 text-xs">
              <div>
                <label className="block text-slate-300 mb-1 font-semibold">Placa del Vehículo</label>
                <input
                  type="text"
                  required
                  placeholder="Ej. W3F-892"
                  value={form.placa}
                  onChange={e => setForm({ ...form, placa: e.target.value })}
                  className="form-input uppercase font-mono tracking-wider"
                />
              </div>

              <div>
                <label className="block text-slate-300 mb-1 font-semibold">Tipo de Vehículo</label>
                <select
                  value={form.tipo}
                  onChange={e => setForm({ ...form, tipo: e.target.value })}
                  className="form-input bg-slate-900"
                >
                  <option value="CAMIONETA">CAMIONETA</option>
                  <option value="FURGON">FURGÓN</option>
                  <option value="MOTO">MOTOCICLETA</option>
                </select>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Capacidad (kg)</label>
                  <input
                    type="number"
                    step="0.1"
                    required
                    value={form.capacidad_kg}
                    onChange={e => setForm({ ...form, capacidad_kg: e.target.value })}
                    className="form-input"
                  />
                </div>
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Consumo (km/L)</label>
                  <input
                    type="number"
                    step="0.1"
                    required
                    value={form.consumo_km_l}
                    onChange={e => setForm({ ...form, consumo_km_l: e.target.value })}
                    className="form-input"
                  />
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Factor CO₂ (kg/km)</label>
                  <input
                    type="number"
                    step="0.01"
                    required
                    value={form.factor_emision_co2}
                    onChange={e => setForm({ ...form, factor_emision_co2: e.target.value })}
                    className="form-input"
                  />
                </div>
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Año Fabricación</label>
                  <input
                    type="number"
                    required
                    value={form.anio_fabricacion}
                    onChange={e => setForm({ ...form, anio_fabricacion: e.target.value })}
                    className="form-input"
                  />
                </div>
              </div>

              <div className="flex justify-end gap-2 pt-4 border-t border-slate-800">
                <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
                <button type="submit" className="btn-primary">
                  {editingVehicle ? 'Guardar cambios' : 'Guardar Vehículo'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {showAssignmentModal && (
        <div className="fixed inset-0 z-[55] overflow-y-auto bg-slate-950/85 backdrop-blur-md">
          <div className="flex min-h-full items-center justify-center p-3 sm:p-4">
            <div
              role="dialog"
              aria-modal="true"
              aria-labelledby="vehicle-assignment-title"
              className="glass-panel w-full max-w-lg max-h-[calc(100vh-2rem)] overflow-y-auto p-5 sm:p-6 border-slate-700 shadow-2xl"
              style={{ maxHeight: 'calc(100dvh - 2rem)' }}
            >
              <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
                <div>
                  <h3 id="vehicle-assignment-title" className="text-lg font-bold text-white">
                    {assignmentRoute ? 'Cambiar asignación de flota' : 'Asignar vehículo a conductor'}
                  </h3>
                  <p className="text-xs text-slate-400 mt-1">
                    Unidad seleccionada: {assignmentVehicle?.placa} · {today()}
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

              {error && (
                <p role="alert" className="mb-4 p-3 rounded-xl bg-red-500/10 border border-red-500/30 text-red-200 text-sm">
                  {error}
                </p>
              )}
              {assignmentLoading ? (
                <p role="status" className="text-slate-300">Consultando disponibilidad...</p>
              ) : (
                <form onSubmit={saveAssignment} className="space-y-4">
                  <label className="block text-xs text-slate-300 font-semibold">
                    Vehículo disponible
                    <select
                      required
                      className="form-input mt-1 bg-slate-900"
                      value={assignmentForm.vehiculo_id}
                      onChange={event => setAssignmentForm(current => ({
                        ...current,
                        vehiculo_id: event.target.value
                      }))}
                    >
                      <option value="">Seleccione un vehículo</option>
                      {assignmentOptions.vehiculos.map(vehicle => (
                        <option key={vehicle.vehiculo_id} value={vehicle.vehiculo_id}>
                          {vehicle.placa} · {vehicle.capacidad_kg} kg
                        </option>
                      ))}
                    </select>
                  </label>

                  <label className="block text-xs text-slate-300 font-semibold">
                    Conductor operativo disponible
                    <select
                      required
                      className="form-input mt-1 bg-slate-900"
                      value={assignmentForm.conductor_id}
                      onChange={event => setAssignmentForm(current => ({
                        ...current,
                        conductor_id: event.target.value
                      }))}
                    >
                      <option value="">Seleccione un conductor</option>
                      {assignmentOptions.conductores.map(driver => (
                        <option key={driver.conductor_id} value={driver.conductor_id}>
                          {driver.nombre} · Disponible · {driver.horas_conducidas_dia}/
                          {assignmentOptions.horas_maximas_dia ?? 8} h
                        </option>
                      ))}
                    </select>
                  </label>

                  {!assignmentOptions.vehiculos.length && (
                    <p className="text-amber-200 text-sm">No hay vehículos disponibles para esa fecha.</p>
                  )}
                  {!assignmentOptions.conductores.length && (
                    <div role="status" className="rounded-lg border border-amber-500/30 bg-amber-500/10 p-3 text-sm text-amber-100">
                      <p className="font-semibold">No hay conductores operativos disponibles para esta fecha.</p>
                      {assignmentOptions.conductores_no_disponibles?.length ? (
                        <ul className="mt-2 space-y-1 text-xs text-amber-200">
                          {assignmentOptions.conductores_no_disponibles.map(driver => (
                            <li key={driver.conductor_id}>
                              <strong>{driver.nombre}:</strong> {driver.motivo}
                            </li>
                          ))}
                        </ul>
                      ) : (
                        <p className="mt-1 text-xs text-amber-200">
                          No hay registros operativos de conductores. Registre o habilite un conductor antes de asignar.
                        </p>
                      )}
                    </div>
                  )}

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
                      disabled={assignmentSaving || !assignmentOptions.vehiculos.length || !assignmentOptions.conductores.length}
                    >
                      {assignmentSaving ? 'Guardando...' : assignmentRoute ? 'Guardar cambios' : 'Asignar vehículo'}
                    </button>
                  </div>
                </form>
              )}
            </div>
          </div>
        </div>
      )}

    </div>
  );
};
