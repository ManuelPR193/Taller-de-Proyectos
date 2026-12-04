import json
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import current_user
from app.db.session import get_db
from app.models.domain import RegistroAuditoria
from app.schemas.schemas import AuditoriaOperacionOut

router = APIRouter()


@router.get("/operations", response_model=List[AuditoriaOperacionOut])
def get_operational_audit(
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if user.rol not in ("ADMINISTRADOR", "AUDITOR"):
        raise HTTPException(403, "Solo ADMINISTRADOR o AUDITOR pueden consultar esta auditoría.")

    entries = (
        db.query(RegistroAuditoria)
        .order_by(RegistroAuditoria.creado_en.desc())
        .limit(500)
        .all()
    )
    return [
        {
            "auditoria_id": entry.auditoria_id,
            "accion": entry.accion,
            "entidad": entry.entidad,
            "entidad_id": entry.entidad_id,
            "usuario_id": entry.usuario_id,
            "usuario_nombre": entry.usuario_nombre,
            "motivo": entry.motivo,
            "detalles": json.loads(entry.detalles_json),
            "creado_en": entry.creado_en,
        }
        for entry in entries
    ]
