import React, { useEffect, useState } from 'react';
import { Dashboard } from './Dashboard';
import { api } from '../services/api';

export const PortalAuditor = () => {
  const [hoursAudit, setHoursAudit] = useState([]);
  const [operationsAudit, setOperationsAudit] = useState([]);
  const [loading, setLoading] = useState(true);
  const [hoursError, setHoursError] = useState('');
  const [operationsError, setOperationsError] = useState('');

  useEffect(() => {
    let active = true;
    Promise.allSettled([
      api.getDriverHoursAuditReport(),
      api.getOperationalAudit()
    ])
      .then(([hoursResult, operationsResult]) => {
        if (!active) return;
        if (hoursResult.status === 'fulfilled') {
          setHoursAudit(hoursResult.value);
        } else {
          setHoursError(hoursResult.reason?.message || 'No se pudo cargar la auditoría de horas.');
        }
        if (operationsResult.status === 'fulfilled') {
          setOperationsAudit(operationsResult.value);
        } else {
          setOperationsError(operationsResult.reason?.message || 'No se pudo cargar la auditoría operativa.');
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <section className="operations-detail-page auditor-page space-y-6">
      <p className="auditor-notice">AUDITORÍA · ACCESO DE SOLO LECTURA</p>
      <Dashboard />
      <section className="glass-panel p-5 space-y-4" aria-labelledby="hours-audit-title">
        <div>
          <h2 id="hours-audit-title" className="text-lg font-bold text-white">
            Historial de correcciones de horas
          </h2>
          <p className="text-sm text-slate-400">
            Registro de cambios manuales de jornada; no incluye datos de contacto ni DNI.
          </p>
        </div>
        {hoursError && <p role="alert" className="text-sm text-red-300">{hoursError}</p>}
        {loading ? (
          <p role="status" className="text-sm text-slate-400">Cargando auditoría...</p>
        ) : hoursAudit.length === 0 ? (
          !hoursError && <p className="text-sm text-slate-400">No hay correcciones de horas registradas.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-xs uppercase text-slate-400">
                <tr>
                  <th className="p-2">Conductor</th>
                  <th className="p-2">Modificado por</th>
                  <th className="p-2">Fecha</th>
                  <th className="p-2">Horas anteriores</th>
                  <th className="p-2">Horas nuevas</th>
                </tr>
              </thead>
              <tbody>
                {hoursAudit.map(record => (
                  <tr key={record.historial_id} className="border-t border-slate-800 text-slate-200">
                    <td className="p-2">{record.conductor_nombre}</td>
                    <td className="p-2">{record.nombre_modificador || record.modificado_por}</td>
                    <td className="p-2">
                      {new Date(record.modificado_en).toLocaleString('es-PE')}
                    </td>
                    <td className="p-2">{record.horas_manuales_anteriores.toFixed(2)} h</td>
                    <td className="p-2">{record.horas_manuales_nuevas.toFixed(2)} h</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
      <section className="glass-panel p-5 space-y-4" aria-labelledby="operations-audit-title">
        <div>
          <h2 id="operations-audit-title" className="text-lg font-bold text-white">
            Historial de operaciones
          </h2>
          <p className="text-sm text-slate-400">
            Cambios de conductor, anulaciones de pedidos y bajas de conductores.
          </p>
        </div>
        {operationsError && <p role="alert" className="text-sm text-red-300">{operationsError}</p>}
        {loading ? (
          <p role="status" className="text-sm text-slate-400">Cargando operaciones...</p>
        ) : operationsAudit.length === 0 ? (
          !operationsError && <p className="text-sm text-slate-400">No hay operaciones auditadas.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-xs uppercase text-slate-400">
                <tr>
                  <th className="p-2">Operación</th>
                  <th className="p-2">Entidad</th>
                  <th className="p-2">Responsable</th>
                  <th className="p-2">Fecha</th>
                  <th className="p-2">Detalle y motivo</th>
                </tr>
              </thead>
              <tbody>
                {operationsAudit.map(record => (
                  <tr key={record.auditoria_id} className="border-t border-slate-800 align-top text-slate-200">
                    <td className="p-2 font-semibold">{record.accion.replaceAll('_', ' ')}</td>
                    <td className="p-2">{record.entidad} · {record.entidad_id.slice(0, 8)}</td>
                    <td className="p-2">{record.usuario_nombre}</td>
                    <td className="p-2 whitespace-nowrap">{new Date(record.creado_en).toLocaleString('es-PE')}</td>
                    <td className="p-2">
                      <p>{record.detalles?.conductor_anterior_nombre && `Anterior: ${record.detalles.conductor_anterior_nombre}. `}</p>
                      <p>{record.detalles?.conductor_nuevo_nombre && `Nuevo: ${record.detalles.conductor_nuevo_nombre}. `}</p>
                      <p>{record.detalles?.estado_anterior && `Estado previo: ${record.detalles.estado_anterior}. `}</p>
                      <p>{record.motivo || 'Sin motivo indicado.'}</p>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </section>
  );
};
