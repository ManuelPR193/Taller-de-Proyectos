import React, { useEffect, useState } from 'react';
import { DriverAccount } from '../components/DriverAccount';
import { api } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { Users, Plus, ShieldCheck, Clock, AlertCircle, Phone, CreditCard, Award, X, UserX, RotateCcw, Trash2 } from 'lucide-react';

export const Conductores = () => {
  const { user } = useAuth();
  const canEditHours = user?.rol === 'ADMINISTRADOR';
  const canViewInactiveDrivers = user?.rol === 'ADMINISTRADOR';
  const [drivers, setDrivers] = useState([]);
  const [driverStatusFilter, setDriverStatusFilter] = useState('ACTIVOS');
  const [loading, setLoading] = useState(true);
  const [showModal, setShowModal] = useState(false);
  const [error, setError] = useState(null);
  const [hoursEditor, setHoursEditor] = useState(null);
  const [hoursValue, setHoursValue] = useState('');
  const [hoursSaving, setHoursSaving] = useState(false);
  const [deactivationDriver, setDeactivationDriver] = useState(null);
  const [deactivationReason, setDeactivationReason] = useState('');
  const [deactivationError, setDeactivationError] = useState('');
  const [deactivationSaving, setDeactivationSaving] = useState(false);
  const [permanentDeleteDriver, setPermanentDeleteDriver] = useState(null);
  const [permanentDeleteReason, setPermanentDeleteReason] = useState('');
  const [permanentDeleteConfirmed, setPermanentDeleteConfirmed] = useState(false);
  const [permanentDeleteError, setPermanentDeleteError] = useState('');
  const [permanentDeleteSaving, setPermanentDeleteSaving] = useState(false);
  const [message, setMessage] = useState('');

  const [form, setForm] = useState({
    nombre: '',
    dni: '',
    categoria_licencia: 'A-IIb',
    anios_experiencia: 5,
    horas_conducidas_dia: 4.0,
    contacto: ''
  });

  const loadDrivers = () => {
    setLoading(true);
    api.getDrivers(driverStatusFilter)
      .then(data => {
        setDrivers(data);
      })
      .catch(err => {
        setError(err.message || 'No se pudieron cargar los conductores.');
      })
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadDrivers();
  }, [driverStatusFilter]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    try {
      await api.createDriver({
        ...form,
        anios_experiencia: parseInt(form.anios_experiencia, 10),
        horas_conducidas_dia: parseFloat(form.horas_conducidas_dia)
      });
      setShowModal(false);
      setForm({
        nombre: '',
        dni: '',
        categoria_licencia: 'A-IIb',
        anios_experiencia: 5,
        horas_conducidas_dia: 4.0,
        contacto: ''
      });
      if (driverStatusFilter === 'ACTIVOS') loadDrivers();
      else setDriverStatusFilter('ACTIVOS');
    } catch (err) {
      setError(err.message);
    }
  };

  const openHoursEditor = driver => {
    setError(null);
    setHoursEditor(driver);
    setHoursValue(String(
      driver.horas_conducidas_manual ?? driver.horas_conducidas_dia ?? 0
    ));
  };

  const handleHoursUpdate = async event => {
    event.preventDefault();
    const newManualHours = Number(hoursValue);
    if (!Number.isFinite(newManualHours) || newManualHours < 0 || newManualHours > 8) {
      setError('Las horas manuales deben estar entre 0 y 8.');
      return;
    }

    const previousManualHours = Number(
      hoursEditor.horas_conducidas_manual ?? hoursEditor.horas_conducidas_dia ?? 0
    );
    if (!window.confirm(
      `¿Confirma cambiar las horas manuales de ${hoursEditor.nombre} de ${previousManualHours} a ${newManualHours}?`
    )) return;

    setHoursSaving(true);
    setError(null);
    try {
      await api.updateDriverHours(hoursEditor.conductor_id, {
        horas_conducidas_manual: newManualHours
      });
      setHoursEditor(null);
      await loadDrivers();
    } catch (updateError) {
      setError(updateError.message || 'No se pudieron actualizar las horas manuales.');
    } finally {
      setHoursSaving(false);
    }
  };

  const handleDriverDeactivation = async event => {
    event.preventDefault();
    const reason = deactivationReason.trim();
    if (reason.length < 3) {
      setDeactivationError('Indique un motivo de al menos 3 caracteres.');
      return;
    }
    if (!window.confirm(
      `¿Confirma dar de baja a ${deactivationDriver.nombre}? La baja es lógica y conserva su historial.`
    )) return;

    setDeactivationSaving(true);
    setDeactivationError('');
    try {
      await api.deactivateDriver(deactivationDriver.conductor_id, reason);
      setDeactivationDriver(null);
      setDeactivationReason('');
      await loadDrivers();
    } catch (deactivationError) {
      setDeactivationError(
        deactivationError.message || 'No se pudo dar de baja al conductor.'
      );
    } finally {
      setDeactivationSaving(false);
    }
  };

  const handleDriverRestore = async driver => {
    if (!window.confirm(
      `¿Confirma restaurar a ${driver.nombre}? Volverá al estado operativo y podrá ser asignado si cumple disponibilidad y RN-003.`
    )) return;

    setError(null);
    setMessage('');
    try {
      await api.restoreDriver(driver.conductor_id);
      setMessage(`${driver.nombre} fue restaurado y regresará al estado operativo DISPONIBLE.`);
      await loadDrivers();
    } catch (restoreError) {
      setError(restoreError.message || 'No se pudo restaurar al conductor.');
    }
  };

  const handlePermanentDriverDelete = async event => {
    event.preventDefault();
    const reason = permanentDeleteReason.trim();
    if (reason.length < 3) {
      setPermanentDeleteError('Indique un motivo de al menos 3 caracteres.');
      return;
    }
    if (!permanentDeleteConfirmed) {
      setPermanentDeleteError('Confirme que comprende que la operación es irreversible.');
      return;
    }
    if (!window.confirm(
      `ELIMINACIÓN IRREVERSIBLE: ¿Confirma eliminar permanentemente a ${permanentDeleteDriver.nombre}?`
    )) return;

    setPermanentDeleteSaving(true);
    setPermanentDeleteError('');
    setError(null);
    setMessage('');
    try {
      await api.permanentlyDeleteDriver(permanentDeleteDriver.conductor_id, reason);
      const deletedName = permanentDeleteDriver.nombre;
      setPermanentDeleteDriver(null);
      setPermanentDeleteReason('');
      setPermanentDeleteConfirmed(false);
      setMessage(`${deletedName} fue eliminado permanentemente. La auditoría independiente se conservó.`);
      await loadDrivers();
    } catch (deleteError) {
      setPermanentDeleteError(
        deleteError.message || 'No se pudo eliminar permanentemente al conductor.'
      );
    } finally {
      setPermanentDeleteSaving(false);
    }
  };

  return (
    <div className="space-y-6 pb-12 operations-detail-page drivers-page">
      
      {driverStatusFilter === 'ACTIVOS' && (
        <DriverAccount drivers={drivers.filter(driver => driver.estado !== 'INACTIVO')} />
      )}
      {/* Header Banner */}
      <div className="glass-panel p-6 border-slate-800 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-bold text-white flex items-center gap-2.5">
            <Users className="w-6 h-6 text-emerald-300" /> Registro y Gestión de Conductores (RF-008)
          </h2>
          <p className="text-slate-400 text-sm mt-1">
            Personal de conducción con validación estricta de jornada laboral máxima de 8 horas (RN-003 - Ley N° 30224).
          </p>
        </div>
        <button onClick={() => setShowModal(true)} className="btn-primary shrink-0">
          <Plus className="w-4 h-4" /> Registrar Conductor
        </button>
      </div>

      {canViewInactiveDrivers && (
        <div className="flex items-center gap-2" role="group" aria-label="Filtrar conductores">
          {[
            ['ACTIVOS', 'Activos'],
            ['INACTIVOS', 'Dados de baja']
          ].map(([value, label]) => (
            <button
              key={value}
              type="button"
              onClick={() => setDriverStatusFilter(value)}
              aria-pressed={driverStatusFilter === value}
              className={`px-4 py-2 rounded-xl text-xs font-semibold transition ${
                driverStatusFilter === value
                  ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/40'
                  : 'bg-slate-900/60 text-slate-400 hover:text-white border border-slate-800'
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      )}

      {error && !showModal && !hoursEditor && (
        <p role="alert" className="rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-200">
          {error}
        </p>
      )}
      {message && (
        <p role="status" className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 p-3 text-sm text-emerald-200">
          {message}
        </p>
      )}
      {loading && <p role="status" className="text-sm text-slate-400">Cargando conductores...</p>}

      {/* Driver Cards Grid */}
      {!loading && !drivers.length && (
        <p role="status" className="text-sm text-slate-400">
          No hay conductores {driverStatusFilter === 'INACTIVOS' ? 'dados de baja' : 'activos'} para este filtro.
        </p>
      )}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {drivers.map(d => {
          const totalHours = Number(d.horas_conducidas_dia || 0);
          const manualHours = Number(d.horas_conducidas_manual ?? totalHours);
          const routeHours = Number(d.horas_conducidas_ruta || 0);
          const hoursPct = Math.min((totalHours / 8.0) * 100, 100);
          const isOverLimit = totalHours > 8.0;

          return (
            <div key={d.conductor_id} className="glass-card p-5 space-y-3.5 relative">
              <div className="flex items-center justify-between">
                <h3 className="font-bold text-white text-base">{d.nombre}</h3>
                <div className="flex items-center gap-2">
                  <span className={`badge-eco ${d.estado === 'INACTIVO' ? 'border-red-500/40 text-red-300' : ''}`}>
                    {d.estado}
                  </span>
                  <span className="badge-eco">{d.categoria_licencia}</span>
                </div>
              </div>

              <div className="space-y-2 text-xs text-slate-300 border-t border-slate-800/80 pt-2.5">
                <div className="flex items-center justify-between">
                  <span className="text-slate-400 flex items-center gap-1"><CreditCard className="w-3.5 h-3.5" /> DNI:</span>
                  <span className="font-mono font-bold text-white">{d.dni}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-slate-400 flex items-center gap-1"><Award className="w-3.5 h-3.5" /> Experiencia:</span>
                  <span className="font-bold text-white">{d.anios_experiencia} años</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-slate-400 flex items-center gap-1"><Phone className="w-3.5 h-3.5" /> Contacto:</span>
                  <span className="font-medium text-slate-200">{d.contacto || 'No especificado'}</span>
                </div>
              </div>

              {/* RN-003 Driving Hours Progress Bar */}
              <div className="pt-2 border-t border-slate-800/80 space-y-1.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-slate-400 flex items-center gap-1">
                    <Clock className="w-3.5 h-3.5 text-emerald-400" /> Jornada (RN-003):
                  </span>
                  <span className={`font-bold ${isOverLimit ? 'text-red-400' : 'text-emerald-400'}`}>
                    {totalHours}h / 8.0h máx
                  </span>
                </div>
                <p className="text-[11px] text-slate-400">
                  Manual: {manualHours}h · Calculadas por rutas hoy: {routeHours}h
                </p>

                <div className="w-full bg-slate-950 h-2 rounded-full overflow-hidden p-0.5 border border-slate-800">
                  <div
                    className={`h-full rounded-full transition-all duration-500 ${
                      isOverLimit
                        ? 'bg-red-500'
                        : hoursPct > 75
                        ? 'bg-amber-400'
                        : 'bg-emerald-400'
                    }`}
                    style={{ width: `${hoursPct}%` }}
                  ></div>
                </div>
              </div>
              {canEditHours && driverStatusFilter === 'ACTIVOS' && d.estado !== 'INACTIVO' && (
                <div className="space-y-2">
                  <button
                    type="button"
                    className="btn-secondary w-full text-xs"
                    onClick={() => openHoursEditor(d)}
                  >
                    Corregir horas manuales
                  </button>
                  <button
                    type="button"
                    className="btn-secondary w-full border-red-500/30 text-red-200 hover:bg-red-500/10"
                    onClick={() => {
                      setDeactivationDriver(d);
                      setDeactivationReason('');
                      setDeactivationError('');
                    }}
                  >
                    <UserX className="mr-1 inline h-4 w-4" />
                    Dar de baja conductor
                  </button>
                </div>
              )}
              {canViewInactiveDrivers
                && driverStatusFilter === 'INACTIVOS'
                && d.estado === 'INACTIVO' && (
                  <div className="space-y-2">
                    <button
                      type="button"
                      className="btn-secondary w-full text-xs"
                      onClick={() => void handleDriverRestore(d)}
                    >
                      <RotateCcw className="mr-1 inline h-4 w-4" />
                      Restaurar
                    </button>
                    <button
                      type="button"
                      className="btn-secondary w-full border-red-500/30 text-red-200 hover:bg-red-500/10"
                      onClick={() => {
                        setPermanentDeleteDriver(d);
                        setPermanentDeleteReason('');
                        setPermanentDeleteConfirmed(false);
                        setPermanentDeleteError('');
                      }}
                    >
                      <Trash2 className="mr-1 inline h-4 w-4" />
                      Eliminar permanentemente
                    </button>
                  </div>
                )}
            </div>
          );
        })}
      </div>

      {/* Registration Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-md flex items-center justify-center p-4 animate-fade-in">
          <div className="glass-panel w-full max-w-md p-6 border-slate-700 space-y-4 shadow-2xl relative">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-lg font-bold text-white flex items-center gap-2">
                <Users className="w-5 h-5 text-emerald-400" /> Nuevo Conductor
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
                <label className="block text-slate-300 mb-1 font-semibold">Nombre Completo</label>
                <input
                  type="text"
                  required
                  placeholder="Ej. Carlos Mendoza Alarcón"
                  value={form.nombre}
                  onChange={e => setForm({ ...form, nombre: e.target.value })}
                  className="form-input"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">DNI (8 dígitos)</label>
                  <input
                    type="text"
                    maxLength={8}
                    required
                    placeholder="45892301"
                    value={form.dni}
                    onChange={e => setForm({ ...form, dni: e.target.value })}
                    className="form-input font-mono"
                  />
                </div>
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Categoría Licencia</label>
                  <select
                    value={form.categoria_licencia}
                    onChange={e => setForm({ ...form, categoria_licencia: e.target.value })}
                    className="form-input bg-slate-900"
                  >
                    <option value="A-IIa">A-IIa</option>
                    <option value="A-IIb">A-IIb</option>
                    <option value="A-IIIa">A-IIIa</option>
                    <option value="A-IIIb">A-IIIb</option>
                  </select>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Años Experiencia</label>
                  <input
                    type="number"
                    required
                    value={form.anios_experiencia}
                    onChange={e => setForm({ ...form, anios_experiencia: e.target.value })}
                    className="form-input"
                  />
                </div>
                <div>
                  <label className="block text-slate-300 mb-1 font-semibold">Horas Conducidas/Día (RN-003)</label>
                  <input
                    type="number"
                    step="0.5"
                    min="0"
                    max="8.0"
                    required
                    value={form.horas_conducidas_dia}
                    onChange={e => setForm({ ...form, horas_conducidas_dia: e.target.value })}
                    className="form-input"
                  />
                </div>
              </div>

              <div>
                <label className="block text-slate-300 mb-1 font-semibold">Teléfono / Contacto</label>
                <input
                  type="text"
                  placeholder="964123456"
                  value={form.contacto}
                  onChange={e => setForm({ ...form, contacto: e.target.value })}
                  className="form-input"
                />
              </div>

              <div className="flex justify-end gap-2 pt-4 border-t border-slate-800">
                <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
                <button type="submit" className="btn-primary">Guardar Conductor</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {hoursEditor && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-md flex items-center justify-center p-4">
          <section
            role="dialog"
            aria-modal="true"
            aria-labelledby="driver-hours-title"
            className="glass-panel w-full max-w-md p-6 border-slate-700 space-y-4 shadow-2xl"
          >
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 id="driver-hours-title" className="text-lg font-bold text-white">
                Corregir jornada: {hoursEditor.nombre}
              </h3>
              <button
                type="button"
                aria-label="Cerrar edición de horas"
                onClick={() => setHoursEditor(null)}
                className="text-slate-400 hover:text-white"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            {error && (
              <p role="alert" className="rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-200">
                {error}
              </p>
            )}
            <form onSubmit={handleHoursUpdate} className="space-y-4">
              <label className="block text-xs text-slate-300 font-semibold">
                Horas ingresadas manualmente
                <input
                  type="number"
                  min="0"
                  max="8"
                  step="0.25"
                  required
                  value={hoursValue}
                  onChange={event => setHoursValue(event.target.value)}
                  className="form-input mt-1"
                />
              </label>
              <p className="text-xs text-slate-400">
                Calculadas por rutas hoy: {Number(hoursEditor.horas_conducidas_ruta || 0)} h.
                Estas horas no se modificarán. El total debe respetar RN-003 (máximo 8 h).
              </p>
              <div className="flex justify-end gap-2 border-t border-slate-800 pt-3">
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setHoursEditor(null)}
                  disabled={hoursSaving}
                >
                  Cancelar
                </button>
                <button type="submit" className="btn-primary" disabled={hoursSaving}>
                  {hoursSaving ? 'Guardando...' : 'Confirmar y guardar'}
                </button>
              </div>
            </form>
          </section>
        </div>
      )}

      {deactivationDriver && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-md">
          <section
            role="dialog"
            aria-modal="true"
            aria-labelledby="driver-deactivation-title"
            className="glass-panel w-full max-w-md space-y-4 border-slate-700 p-6 shadow-2xl"
          >
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 id="driver-deactivation-title" className="text-lg font-bold text-white">
                Dar de baja a {deactivationDriver.nombre}
              </h3>
              <button
                type="button"
                aria-label="Cerrar baja de conductor"
                className="text-slate-400 hover:text-white"
                onClick={() => setDeactivationDriver(null)}
                disabled={deactivationSaving}
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            {deactivationError && (
              <p role="alert" className="rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-200">
                {deactivationError}
              </p>
            )}
            <form onSubmit={handleDriverDeactivation} className="space-y-4">
              <label className="block text-xs font-semibold text-slate-300">
                Motivo de la baja
                <textarea
                  required
                  minLength={3}
                  maxLength={500}
                  rows={3}
                  className="form-input mt-1"
                  value={deactivationReason}
                  onChange={event => setDeactivationReason(event.target.value)}
                />
              </label>
              <p className="text-xs text-slate-400">
                Solo se puede dar de baja si no tiene rutas planificadas o en ejecución.
                El historial de rutas se conservará.
              </p>
              <div className="flex justify-end gap-2 border-t border-slate-800 pt-3">
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setDeactivationDriver(null)}
                  disabled={deactivationSaving}
                >
                  Cancelar
                </button>
                <button type="submit" className="btn-primary" disabled={deactivationSaving}>
                  {deactivationSaving ? 'Procesando...' : 'Confirmar baja'}
                </button>
              </div>
            </form>
          </section>
        </div>
      )}

      {permanentDeleteDriver && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center bg-slate-950/85 p-4 backdrop-blur-md">
          <section
            role="dialog"
            aria-modal="true"
            aria-labelledby="driver-permanent-delete-title"
            className="glass-panel w-full max-w-md space-y-4 border-red-500/30 p-6 shadow-2xl"
          >
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 id="driver-permanent-delete-title" className="text-lg font-bold text-white">
                Eliminación permanente
              </h3>
              <button
                type="button"
                aria-label="Cerrar eliminación permanente"
                className="text-slate-400 hover:text-white"
                onClick={() => setPermanentDeleteDriver(null)}
                disabled={permanentDeleteSaving}
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            {permanentDeleteError && (
              <p role="alert" className="rounded-xl border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-200">
                {permanentDeleteError}
              </p>
            )}
            <p className="rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-100">
              Esta operación es irreversible. Solo se permite si no existen rutas, asignaciones ni historial de jornada.
              La auditoría de la eliminación se conservará.
              <strong className="mt-1 block">{permanentDeleteDriver.nombre}</strong>
            </p>
            <form onSubmit={handlePermanentDriverDelete} className="space-y-4">
              <label className="block text-xs font-semibold text-slate-300">
                Motivo de la eliminación
                <textarea
                  required
                  minLength={3}
                  maxLength={500}
                  rows={3}
                  className="form-input mt-1"
                  value={permanentDeleteReason}
                  onChange={event => setPermanentDeleteReason(event.target.value)}
                />
              </label>
              <label className="flex items-start gap-2 text-xs text-red-100">
                <input
                  type="checkbox"
                  required
                  checked={permanentDeleteConfirmed}
                  onChange={event => setPermanentDeleteConfirmed(event.target.checked)}
                  className="mt-0.5"
                />
                Confirmo que entiendo que la eliminación es permanente e irreversible.
              </label>
              <div className="flex justify-end gap-2 border-t border-slate-800 pt-3">
                <button
                  type="button"
                  className="btn-secondary"
                  onClick={() => setPermanentDeleteDriver(null)}
                  disabled={permanentDeleteSaving}
                >
                  Cancelar
                </button>
                <button
                  type="submit"
                  className="btn-primary border-red-500/40 bg-red-600/80 hover:bg-red-500"
                  disabled={permanentDeleteSaving || !permanentDeleteConfirmed}
                >
                  {permanentDeleteSaving ? 'Eliminando...' : 'Eliminar definitivamente'}
                </button>
              </div>
            </form>
          </section>
        </div>
      )}

    </div>
  );
};
