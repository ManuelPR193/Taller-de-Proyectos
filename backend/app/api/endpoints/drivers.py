from typing import List, Literal
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import current_user
from app.db.session import get_db
from app.models.domain import (
    Conductor,
    CuentaConductor,
    HistorialHorasConductor,
    Ruta,
    Usuario,
)
from app.schemas.schemas import (
    ConductorCreate,
    ConductorDeactivateRequest,
    ConductorHoursAuditOut,
    ConductorHoursAuditReportOut,
    ConductorHoursUpdate,
    ConductorOut,
)
from app.services.audit import record_audit_event
from app.services.driver_hours import get_driver_hours, refresh_driver_hours_cache

router = APIRouter()


class AccountInput(BaseModel):
    email: EmailStr


@router.get("/", response_model=List[ConductorOut])
def get_drivers(
    estado: Literal["ACTIVOS", "INACTIVOS"] = "ACTIVOS",
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if user.rol not in ("ADMINISTRADOR", "OPERADOR"):
        raise HTTPException(403, "No tiene permiso para consultar conductores operativos.")
    if estado == "INACTIVOS" and user.rol != "ADMINISTRADOR":
        raise HTTPException(403, "Solo el administrador puede consultar conductores dados de baja.")
    query = db.query(Conductor)
    if estado == "INACTIVOS":
        query = query.filter(Conductor.estado == "INACTIVO")
    else:
        query = query.filter(Conductor.estado != "INACTIVO")
    drivers = query.order_by(Conductor.nombre).all()
    return [
        {
            **ConductorOut.model_validate(driver).model_dump(),
            **get_driver_hours(db, driver, date.today()),
        }
        for driver in drivers
    ]


@router.post("/", response_model=ConductorOut)
def create_driver(
    d_in: ConductorCreate,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if user.rol not in ("ADMINISTRADOR", "OPERADOR"):
        raise HTTPException(403, "No tiene permiso para registrar conductores.")
    # RN-003 Check max driving hours limit (8 hours limit)
    if d_in.horas_conducidas_dia > settings.MAX_DRIVER_HOURS_PER_DAY:
        raise HTTPException(
            status_code=400,
            detail=(
                f"La jornada asignada ({d_in.horas_conducidas_dia}h) excede "
                "el máximo legal de 8.0h continuas de conducción "
                "(RN-003 - Ley N° 30224)."
            ),
        )

    # Randomized authenticated encryption prevents equality queries; compare the
    # decrypted values in the small driver registry instead.
    existing = next(
        (driver for driver in db.query(Conductor).all() if driver.dni == d_in.dni),
        None,
    )
    if existing:
        raise HTTPException(status_code=400, detail="El DNI ya se encuentra registrado.")

    conductor = Conductor(
        nombre=d_in.nombre,
        dni=d_in.dni,
        categoria_licencia=d_in.categoria_licencia.upper(),
        anios_experiencia=d_in.anios_experiencia,
        horas_conducidas_dia=d_in.horas_conducidas_dia,
        horas_conducidas_manual=d_in.horas_conducidas_dia,
        fecha_horas_conducidas_manual=(
            date.today() if d_in.horas_conducidas_dia > 0 else None
        ),
        contacto=d_in.contacto,
        estado="DISPONIBLE",
    )
    db.add(conductor)
    db.commit()
    db.refresh(conductor)
    return conductor


@router.patch("/{conductor_id}/hours", response_model=ConductorOut)
def update_driver_hours(
    conductor_id: str,
    payload: ConductorHoursUpdate,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if user.rol != "ADMINISTRADOR":
        raise HTTPException(403, "Solo el administrador puede editar las horas manuales.")
    driver = (
        db.query(Conductor)
        .filter(Conductor.conductor_id == conductor_id)
        .with_for_update()
        .first()
    )
    if not driver:
        raise HTTPException(404, "Conductor no encontrado.")

    before = get_driver_hours(db, driver, date.today())
    new_manual_hours = payload.horas_conducidas_manual
    new_total = new_manual_hours + before["horas_conducidas_ruta"]
    if new_total > settings.MAX_DRIVER_HOURS_PER_DAY:
        raise HTTPException(
            409,
            "Las horas manuales más las horas estimadas por rutas superarían RN-003.",
        )

    previous_manual_hours = before["horas_conducidas_manual"]
    if previous_manual_hours == new_manual_hours:
        return {
            **ConductorOut.model_validate(driver).model_dump(),
            **before,
        }

    try:
        driver.horas_conducidas_manual = new_manual_hours
        driver.fecha_horas_conducidas_manual = date.today()
        refresh_driver_hours_cache(db, driver, date.today())
        db.add(HistorialHorasConductor(
            conductor_id=driver.conductor_id,
            modificado_por=user.usuario_id,
            horas_manuales_anteriores=previous_manual_hours,
            horas_manuales_nuevas=new_manual_hours,
            horas_ruta_en_momento=before["horas_conducidas_ruta"],
            total_anterior=before["horas_conducidas_dia"],
            total_nuevo=new_total,
        ))
        db.commit()
        db.refresh(driver)
    except Exception:
        db.rollback()
        raise

    return {
        **ConductorOut.model_validate(driver).model_dump(),
        "horas_conducidas_manual": new_manual_hours,
        "horas_conducidas_ruta": before["horas_conducidas_ruta"],
        "horas_conducidas_dia": new_total,
    }


@router.patch("/{conductor_id}/deactivate")
def deactivate_driver(
    conductor_id: str,
    payload: ConductorDeactivateRequest,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if user.rol != "ADMINISTRADOR":
        raise HTTPException(403, "Solo el administrador puede dar de baja conductores.")

    driver = (
        db.query(Conductor)
        .filter(Conductor.conductor_id == conductor_id)
        .with_for_update()
        .first()
    )
    if not driver:
        raise HTTPException(404, "Conductor no encontrado.")
    if driver.estado == "INACTIVO":
        raise HTTPException(409, "El conductor ya está dado de baja.")

    active_route = (
        db.query(Ruta.ruta_id)
        .filter(
            Ruta.conductor_id == conductor_id,
            Ruta.estado.in_(("PLANIFICADA", "EN_PROGRESO")),
        )
        .first()
    )
    if active_route:
        raise HTTPException(
            409,
            "El conductor tiene una asignación pendiente o activa. Reasigne o libere las rutas antes de darlo de baja.",
        )

    reason = payload.motivo.strip()
    if len(reason) < 3:
        raise HTTPException(422, "Indique un motivo de baja de al menos 3 caracteres.")

    previous_state = driver.estado
    try:
        driver.estado = "INACTIVO"
        record_audit_event(
            db,
            user,
            action="CONDUCTOR_DADO_DE_BAJA",
            entity="CONDUCTOR",
            entity_id=driver.conductor_id,
            reason=reason,
            details={
                "conductor_nombre": driver.nombre,
                "estado_anterior": previous_state,
                "estado_nuevo": "INACTIVO",
            },
        )
        db.commit()
        db.refresh(driver)
    except Exception:
        db.rollback()
        raise

    return {
        "conductor_id": driver.conductor_id,
        "estado": driver.estado,
    }


@router.patch("/{conductor_id}/restore")
def restore_driver(
    conductor_id: str,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if user.rol != "ADMINISTRADOR":
        raise HTTPException(403, "Solo el administrador puede restaurar conductores.")

    driver = (
        db.query(Conductor)
        .filter(Conductor.conductor_id == conductor_id)
        .with_for_update()
        .first()
    )
    if not driver:
        raise HTTPException(404, "Conductor no encontrado.")
    if driver.estado != "INACTIVO":
        raise HTTPException(409, "El conductor no está dado de baja.")

    active_route = (
        db.query(Ruta.ruta_id)
        .filter(
            Ruta.conductor_id == conductor_id,
            Ruta.estado.in_(("PLANIFICADA", "EN_PROGRESO")),
        )
        .first()
    )
    if active_route:
        raise HTTPException(
            409,
            "El conductor tiene una ruta pendiente o activa; resuelva la asignación antes de restaurarlo.",
        )

    hours = get_driver_hours(db, driver, date.today())
    if hours["horas_conducidas_dia"] > settings.MAX_DRIVER_HOURS_PER_DAY:
        raise HTTPException(
            409,
            "No se puede restaurar al conductor porque sus horas de hoy superan el límite RN-003 de 8 horas.",
        )

    previous_state = driver.estado
    try:
        driver.estado = "DISPONIBLE"
        refresh_driver_hours_cache(db, driver, date.today())
        record_audit_event(
            db,
            user,
            action="CONDUCTOR_RESTAURADO",
            entity="CONDUCTOR",
            entity_id=driver.conductor_id,
            reason="Restauración solicitada por administrador.",
            details={
                "conductor_nombre": driver.nombre,
                "estado_anterior": previous_state,
                "estado_nuevo": driver.estado,
                "horas_conducidas_dia": hours["horas_conducidas_dia"],
            },
        )
        db.commit()
        db.refresh(driver)
    except Exception:
        db.rollback()
        raise

    return {
        "conductor_id": driver.conductor_id,
        "estado": driver.estado,
        "horas_conducidas_dia": hours["horas_conducidas_dia"],
    }


@router.delete("/{conductor_id}/permanent")
def permanently_delete_driver(
    conductor_id: str,
    payload: ConductorDeactivateRequest,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if user.rol != "ADMINISTRADOR":
        raise HTTPException(
            403,
            "Solo el administrador puede eliminar permanentemente conductores.",
        )

    driver = (
        db.query(Conductor)
        .filter(Conductor.conductor_id == conductor_id)
        .with_for_update()
        .first()
    )
    if not driver:
        raise HTTPException(404, "Conductor no encontrado.")
    if driver.estado != "INACTIVO":
        raise HTTPException(
            409,
            "Solo se puede eliminar permanentemente a un conductor dado de baja.",
        )

    if db.query(Ruta.ruta_id).filter(Ruta.conductor_id == conductor_id).first():
        raise HTTPException(
            409,
            "No se puede eliminar: el conductor conserva rutas o asignaciones históricas.",
        )
    if (
        db.query(HistorialHorasConductor.historial_id)
        .filter(HistorialHorasConductor.conductor_id == conductor_id)
        .first()
    ):
        raise HTTPException(
            409,
            "No se puede eliminar: el conductor conserva registros históricos de jornada.",
        )

    reason = payload.motivo.strip()
    if len(reason) < 3:
        raise HTTPException(422, "Indique un motivo de al menos 3 caracteres.")

    account_links = (
        db.query(CuentaConductor)
        .filter(CuentaConductor.conductor_id == conductor_id)
        .all()
    )
    try:
        for account_link in account_links:
            db.delete(account_link)
        record_audit_event(
            db,
            user,
            action="CONDUCTOR_ELIMINADO_PERMANENTEMENTE",
            entity="CONDUCTOR",
            entity_id=driver.conductor_id,
            reason=reason,
            details={
                "conductor_nombre": driver.nombre,
                "categoria_licencia": driver.categoria_licencia,
                "estado_anterior": driver.estado,
                "registros_cuenta_desvinculados": len(account_links),
            },
        )
        db.delete(driver)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            409,
            "No se puede eliminar: existen registros relacionados que deben conservarse.",
        ) from exc

    return {
        "conductor_id": conductor_id,
        "estado": "ELIMINADO",
    }


@router.get(
    "/{conductor_id}/hours-audit",
    response_model=List[ConductorHoursAuditOut],
)
def get_driver_hours_audit(
    conductor_id: str,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if user.rol not in ("ADMINISTRADOR", "OPERADOR", "AUDITOR"):
        raise HTTPException(403, "No tiene permiso para consultar auditoría de horas.")
    if not db.get(Conductor, conductor_id):
        raise HTTPException(404, "Conductor no encontrado.")
    history = (
        db.query(HistorialHorasConductor)
        .filter(HistorialHorasConductor.conductor_id == conductor_id)
        .order_by(HistorialHorasConductor.modificado_en.desc())
        .limit(100)
        .all()
    )
    return [
        {
            **ConductorHoursAuditOut.model_validate(entry).model_dump(),
            "nombre_modificador": entry.usuario.nombre_completo if entry.usuario else None,
        }
        for entry in history
    ]


@router.get(
    "/audit/hours",
    response_model=List[ConductorHoursAuditReportOut],
)
def get_all_driver_hours_audit(
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if user.rol not in ("ADMINISTRADOR", "AUDITOR"):
        raise HTTPException(403, "No tiene permiso para consultar la auditoría general.")

    history = (
        db.query(HistorialHorasConductor)
        .join(Conductor, HistorialHorasConductor.conductor_id == Conductor.conductor_id)
        .order_by(HistorialHorasConductor.modificado_en.desc())
        .limit(200)
        .all()
    )
    return [
        {
            **ConductorHoursAuditOut.model_validate(entry).model_dump(),
            "nombre_modificador": entry.usuario.nombre_completo if entry.usuario else None,
            "conductor_nombre": entry.conductor.nombre,
        }
        for entry in history
    ]


@router.put("/{conductor_id}/account")
def link_account(
    conductor_id: str,
    payload: AccountInput,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if user.rol != "ADMINISTRADOR":
        raise HTTPException(403, "Solo el administrador puede vincular cuentas")
    driver = db.get(Conductor, conductor_id)
    account = (
        db.query(Usuario)
        .filter(
            Usuario.email == payload.email.lower(),
            Usuario.rol == "CONDUCTOR",
        )
        .first()
    )
    if not driver or not account:
        raise HTTPException(404, "No existe el conductor o la cuenta con rol CONDUCTOR")
    other = (
        db.query(CuentaConductor)
        .filter(
            CuentaConductor.conductor_id == conductor_id,
            CuentaConductor.usuario_id != account.usuario_id,
        )
        .first()
    )
    if other:
        raise HTTPException(409, "Este conductor ya tiene una cuenta vinculada")
    link = db.get(CuentaConductor, account.usuario_id) or CuentaConductor(
        usuario_id=account.usuario_id
    )
    link.conductor_id = conductor_id
    db.add(link)
    db.commit()
    return {"message": "Cuenta vinculada", "conductor_id": conductor_id}
