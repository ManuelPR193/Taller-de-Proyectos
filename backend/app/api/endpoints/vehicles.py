from datetime import datetime
from typing import List, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import current_user
from app.db.session import get_db
from app.models.domain import Ruta, Vehiculo
from app.schemas.schemas import (
    RouteGenerationRequest,
    VehicleDeleteRequest,
    VehiculoCreate,
    VehiculoOut,
)
from app.services.audit import record_audit_event

router = APIRouter()


class VehicleStatusInput(BaseModel):
    estado: Literal["DISPONIBLE", "EN_RUTA", "MANTENIMIENTO", "INACTIVO"]


def _validate_capacity_for_active_routes(
    db: Session,
    vehicle_id: str,
    capacity_kg: float,
) -> None:
    active_routes = (
        db.query(Ruta)
        .filter(
            Ruta.vehiculo_id == vehicle_id,
            Ruta.estado.in_(["PLANIFICADA", "EN_PROGRESO"]),
        )
        .all()
    )
    for route in active_routes:
        remaining_load = sum(
            detail.pedido.peso_kg
            for detail in route.detalles
            if detail.pedido and not detail.hora_real_entrega
        )
        if remaining_load > capacity_kg:
            raise HTTPException(
                409,
                "La capacidad no puede ser menor que la carga pendiente de una ruta activa.",
            )


@router.get("/", response_model=List[VehiculoOut])
def get_vehicles(
    estado: Literal["ACTIVOS", "INACTIVOS"] = "ACTIVOS",
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if estado == "INACTIVOS" and user.rol != "ADMINISTRADOR":
        raise HTTPException(403, "Solo el administrador puede consultar vehículos dados de baja.")
    query = db.query(Vehiculo)
    if estado == "INACTIVOS":
        query = query.filter(Vehiculo.estado == "INACTIVO")
    else:
        query = query.filter(Vehiculo.estado != "INACTIVO")
    vehicles = query.order_by(Vehiculo.placa).all()
    current_year = datetime.now().year
    res = []
    for v in vehicles:
        v_out = VehiculoOut.model_validate(v)
        v_out.es_alto_emisor = (current_year - v.anio_fabricacion) > 15  # RN-002
        res.append(v_out)
    return res

@router.post("/", response_model=VehiculoOut)
def create_vehicle(v_in: VehiculoCreate, db: Session = Depends(get_db)):
    current_year = datetime.now().year
    if v_in.anio_fabricacion > current_year:
        raise HTTPException(
            status_code=400,
            detail=f"El año de fabricación ({v_in.anio_fabricacion}) no puede ser futuro.",
        )

    # Check duplicate placa
    placa = v_in.placa.strip().upper()
    existing = db.query(Vehiculo).filter(Vehiculo.placa == placa).first()
    if existing:
        # RF-001 Ruta Feliz: update existing if placa exists
        _validate_capacity_for_active_routes(
            db,
            existing.vehiculo_id,
            v_in.capacidad_kg,
        )
        existing.tipo = v_in.tipo.upper()
        existing.capacidad_kg = v_in.capacidad_kg
        existing.consumo_km_l = v_in.consumo_km_l
        existing.factor_emision_co2 = v_in.factor_emision_co2
        existing.anio_fabricacion = v_in.anio_fabricacion
        db.commit()
        db.refresh(existing)
        v_out = VehiculoOut.model_validate(existing)
        v_out.es_alto_emisor = (datetime.now().year - existing.anio_fabricacion) > 15
        return v_out

    veh = Vehiculo(
        placa=placa,
        tipo=v_in.tipo.upper(),
        capacidad_kg=v_in.capacidad_kg,
        consumo_km_l=v_in.consumo_km_l,
        factor_emision_co2=v_in.factor_emision_co2,
        anio_fabricacion=v_in.anio_fabricacion,
        estado="DISPONIBLE",
    )
    db.add(veh)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "La placa ya está registrada.") from exc
    db.refresh(veh)

    v_out = VehiculoOut.model_validate(veh)
    v_out.es_alto_emisor = (current_year - veh.anio_fabricacion) > 15  # RN-002
    return v_out


@router.patch("/{vehiculo_id}", response_model=VehiculoOut)
def update_vehicle(
    vehiculo_id: str,
    v_in: VehiculoCreate,
    db: Session = Depends(get_db),
):
    current_year = datetime.now().year
    if v_in.anio_fabricacion > current_year:
        raise HTTPException(
            status_code=400,
            detail=f"El año de fabricación ({v_in.anio_fabricacion}) no puede ser futuro.",
        )

    vehicle = db.get(Vehiculo, vehiculo_id)
    if not vehicle:
        raise HTTPException(404, "Vehículo no encontrado.")

    placa = v_in.placa.strip().upper()
    duplicate = (
        db.query(Vehiculo)
        .filter(Vehiculo.placa == placa, Vehiculo.vehiculo_id != vehiculo_id)
        .first()
    )
    if duplicate:
        raise HTTPException(409, "La placa ya está registrada en otro vehículo.")

    _validate_capacity_for_active_routes(db, vehiculo_id, v_in.capacidad_kg)
    vehicle.placa = placa
    vehicle.tipo = v_in.tipo.upper()
    vehicle.capacidad_kg = v_in.capacidad_kg
    vehicle.consumo_km_l = v_in.consumo_km_l
    vehicle.factor_emision_co2 = v_in.factor_emision_co2
    vehicle.anio_fabricacion = v_in.anio_fabricacion
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "La placa ya está registrada en otro vehículo.") from exc
    db.refresh(vehicle)
    v_out = VehiculoOut.model_validate(vehicle)
    v_out.es_alto_emisor = current_year - vehicle.anio_fabricacion > 15
    return v_out


@router.delete("/{vehiculo_id}")
def delete_vehicle(
    vehiculo_id: str,
    payload: VehicleDeleteRequest,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if user.rol != "ADMINISTRADOR":
        raise HTTPException(403, "Solo el administrador puede eliminar vehículos.")

    vehicle = (
        db.query(Vehiculo)
        .filter(Vehiculo.vehiculo_id == vehiculo_id)
        .with_for_update()
        .first()
    )
    if not vehicle:
        raise HTTPException(404, "Vehículo no encontrado.")

    active_route = (
        db.query(Ruta.ruta_id)
        .filter(
            Ruta.vehiculo_id == vehiculo_id,
            (Ruta.estado.is_(None))
            | (~Ruta.estado.in_(("COMPLETADA", "CANCELADA"))),
        )
        .first()
    )
    if active_route or vehicle.estado == "EN_RUTA":
        raise HTTPException(
            409,
            "El vehículo tiene una ruta activa o una asignación pendiente. Libere o reasigne la ruta antes de eliminarlo.",
        )

    route_history = (
        db.query(Ruta.ruta_id)
        .filter(Ruta.vehiculo_id == vehiculo_id)
        .first()
    )
    has_history = route_history is not None
    previous_state = vehicle.estado
    reason = payload.motivo.strip()
    if len(reason) < 3:
        raise HTTPException(422, "Indique un motivo de al menos 3 caracteres.")

    result = "DADO_DE_BAJA" if has_history else "ELIMINADO"
    action = "VEHICULO_DADO_DE_BAJA" if has_history else "VEHICULO_ELIMINADO"
    record_audit_event(
        db,
        user,
        action=action,
        entity="VEHICULO",
        entity_id=vehicle.vehiculo_id,
        reason=reason,
        details={
            "placa": vehicle.placa,
            "estado_anterior": previous_state,
            "estado_nuevo": "INACTIVO" if has_history else None,
            "resultado": result,
        },
    )

    try:
        plate = vehicle.placa
        if has_history:
            vehicle.estado = "INACTIVO"
        else:
            db.delete(vehicle)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            409,
            "No se puede eliminar el vehículo porque tiene rutas o asignaciones relacionadas.",
        ) from exc
    except Exception:
        db.rollback()
        raise

    return {
        "vehiculo_id": vehiculo_id,
        "placa": plate,
        "resultado": result,
        "estado": "INACTIVO" if has_history else None,
    }


@router.patch("/{vehiculo_id}/status")
def update_vehicle_status(
    vehiculo_id: str,
    payload: VehicleStatusInput,
    db: Session = Depends(get_db),
):
    """Mark a breakdown and immediately reassign its unfinished deliveries."""
    vehicle = db.get(Vehiculo, vehiculo_id)
    if not vehicle:
        raise HTTPException(404, "Vehículo no encontrado")
    if payload.estado == "INACTIVO":
        raise HTTPException(
            409,
            "Use la operación auditada de eliminación para dar de baja un vehículo.",
        )
    if vehicle.estado == "INACTIVO" and payload.estado != "INACTIVO":
        raise HTTPException(
            409,
            "El vehículo está dado de baja y no puede volver a la operación desde el cambio de estado.",
        )
    active = (
        db.query(Ruta)
        .filter(
            Ruta.vehiculo_id == vehiculo_id,
            Ruta.estado.in_(["PLANIFICADA", "EN_PROGRESO"]),
        )
        .all()
    )
    vehicle.estado = payload.estado
    affected_dates = []
    pending = []
    if payload.estado == "MANTENIMIENTO":
        for route in active:
            affected_dates.append(route.fecha)
            route.estado = "CANCELADA"
            for detail in route.detalles:
                if not detail.hora_real_entrega and detail.pedido:
                    detail.pedido.estado = "PENDIENTE"
                    detail.pedido.motivo_no_asignado = (
                        "Vehículo no disponible; reasignación requerida"
                    )
                    pending.append(detail.pedido_id)
    db.commit()

    reassigned_routes = []
    warning = None
    if pending:
        try:
            # Generation considers only available vehicles and preserves completed stops.
            from app.api.endpoints.routes import generate_routes

            generated = generate_routes(RouteGenerationRequest(fecha=min(affected_dates)), db)
            reassigned_routes = [route.ruta_id for route in generated]
        except HTTPException as exc:
            warning = exc.detail
    return {
        "vehiculo_id": vehiculo_id,
        "estado": vehicle.estado,
        "pedidos_afectados": sorted(set(pending)),
        "rutas_reasignadas": reassigned_routes,
        "advertencia": warning,
    }
