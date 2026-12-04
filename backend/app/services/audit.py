import json

from app.models.domain import RegistroAuditoria


def record_audit_event(
    db,
    user,
    *,
    action,
    entity,
    entity_id,
    reason=None,
    details=None,
):
    db.add(
        RegistroAuditoria(
            accion=action,
            entidad=entity,
            entidad_id=entity_id,
            usuario_id=user.usuario_id,
            usuario_nombre=user.nombre_completo or user.rol,
            motivo=reason,
            detalles_json=json.dumps(details or {}, ensure_ascii=False, sort_keys=True),
        )
    )
