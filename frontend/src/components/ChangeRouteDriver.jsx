import React, { useState } from 'react';
import { api } from '../services/api';
import { useAuth } from '../context/AuthContext';
import { X } from 'lucide-react';

export const ChangeRouteDriver = ({ route, onChanged }) => {
  const { user } = useAuth();
  const canEdit = ['ADMINISTRADOR', 'OPERADOR'].includes(user?.rol);
  const editable = route?.estado === 'PLANIFICADA'
    && !route.detalles?.some(detail => detail.hora_real_entrega);
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [options, setOptions] = useState({ conductores: [], conductores_no_disponibles: [] });
  const [conductorId, setConductorId] = useState('');
  const [error, setError] = useState('');

  const availableDrivers = options.conductores.filter(
    driver => driver.conductor_id !== route.conductor_id
  );

  const openDialog = async () => {
    setOpen(true);
    setLoading(true);
    setError('');
    setConductorId('');
    try {
      const result = await api.getManualAssignmentOptions({
        fecha: route.fecha,
        pedidoIds: route.detalles?.map(detail => detail.pedido_id) || [],
        excluirRutaId: route.ruta_id
      });
      setOptions(result);
    } catch (loadError) {
      setOptions({ conductores: [], conductores_no_disponibles: [] });
      setError(loadError.message || 'No se pudo consultar la disponibilidad de conductores.');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async event => {
    event.preventDefault();
    const newDriver = availableDrivers.find(driver => driver.conductor_id === conductorId);
    if (!newDriver) {
      setError('Seleccione un conductor disponible distinto del actual.');
      return;
    }
    if (!window.confirm(
      `¿Confirma cambiar el conductor de ${route.conductor?.nombre || 'la ruta'} a ${newDriver.nombre}?`
    )) return;

    setSaving(true);
    setError('');
    try {
      await api.updateManualAssignment(route.ruta_id, { conductor_id: conductorId });
      setOpen(false);
      await onChanged?.();
    } catch (saveError) {
      setError(saveError.message || 'No se pudo cambiar el conductor de la ruta.');
    } finally {
      setSaving(false);
    }
  };

  if (!canEdit || !editable) return null;

  return (
    <>
      <button type="button" className="btn-secondary text-xs" onClick={() => void openDialog()}>
        Cambiar conductor
      </button>
      {open && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-950/80 p-4 backdrop-blur-md">
          <section
            role="dialog"
            aria-modal="true"
            aria-labelledby="change-route-driver-title"
            className="glass-panel w-full max-w-md space-y-4 border-slate-700 p-6 shadow-2xl"
          >
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <div>
                <h2 id="change-route-driver-title" className="text-lg font-bold text-white">
                  Cambiar conductor
                </h2>
                <p className="mt-1 text-xs text-slate-400">
                  Ruta {route.ruta_id.slice(0, 8)} · {route.fecha}
                </p>
              </div>
              <button
                type="button"
                aria-label="Cerrar cambio de conductor"
                className="text-slate-400 hover:text-white"
                onClick={() => setOpen(false)}
                disabled={saving}
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            <p className="text-sm text-slate-300">
              Se conservarán el vehículo {route.vehiculo?.placa || ''} y los pedidos de esta ruta.
              El nuevo conductor debe tener jornada disponible y no tener otra ruta ese día.
            </p>

            {error && <p role="alert" className="rounded-lg border border-red-500/30 bg-red-500/10 p-3 text-sm text-red-200">{error}</p>}
            {loading ? (
              <p role="status" className="text-sm text-slate-300">Consultando conductores disponibles...</p>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-4">
                <label className="block text-xs font-semibold text-slate-300">
                  Conductor activo disponible
                  <select
                    required
                    className="form-input mt-1 bg-slate-900"
                    value={conductorId}
                    onChange={event => setConductorId(event.target.value)}
                  >
                    <option value="">Seleccione un nuevo conductor</option>
                    {availableDrivers.map(driver => (
                      <option key={driver.conductor_id} value={driver.conductor_id}>
                        {driver.nombre} · {driver.horas_conducidas_dia}/{options.horas_maximas_dia ?? 8} h
                      </option>
                    ))}
                  </select>
                </label>

                {!availableDrivers.length && (
                  <div role="status" className="rounded-lg border border-amber-500/30 bg-amber-500/10 p-3 text-sm text-amber-100">
                    <p className="font-semibold">No hay otros conductores disponibles para esta fecha.</p>
                    {options.conductores_no_disponibles?.length > 0 && (
                      <ul className="mt-2 space-y-1 text-xs text-amber-200">
                        {options.conductores_no_disponibles.map(driver => (
                          <li key={driver.conductor_id}>
                            <strong>{driver.nombre}:</strong> {driver.motivo}
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>
                )}

                <div className="flex justify-end gap-2 border-t border-slate-800 pt-3">
                  <button type="button" className="btn-secondary" onClick={() => setOpen(false)} disabled={saving}>
                    Cancelar
                  </button>
                  <button type="submit" className="btn-primary" disabled={saving || !availableDrivers.length || !conductorId}>
                    {saving ? 'Guardando...' : 'Confirmar cambio'}
                  </button>
                </div>
              </form>
            )}
          </section>
        </div>
      )}
    </>
  );
};
