from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.security import current_user
from app.db.spatial import VIEWPORT_SQL
from app.db.session import get_db
from app.models.domain import Cliente, CuentaCliente, Pedido, Ruta, RutaDetalle
from app.schemas.schemas import PedidoCreate, PedidoDeleteRequest, PedidoOut
from app.services.audit import record_audit_event

router = APIRouter()


@router.get("/", response_model=List[PedidoOut])
def get_orders(db: Session = Depends(get_db), user=Depends(current_user)):
    if user.rol == "CLIENTE":
        link = db.get(CuentaCliente, user.usuario_id)
        client_id = link.cliente_id if link else "__unlinked__"
        return db.query(Pedido).filter(Pedido.cliente_id == client_id).all()
    return db.query(Pedido).filter(Pedido.estado != "CANCELADO").all()


@router.post("/", response_model=PedidoOut)
def create_order(o_in: PedidoCreate, db: Session = Depends(get_db), user=Depends(current_user)):
    # Check client existence
    client = db.query(Cliente).filter(Cliente.cliente_id == o_in.cliente_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="El cliente especificado no existe.")
    if user.rol == "CLIENTE":
        link = db.get(CuentaCliente, user.usuario_id)
        if not link or link.cliente_id != o_in.cliente_id:
            raise HTTPException(403, "Solo puede registrar pedidos para su perfil")

    # RF-002 Ruta Infeliz: Check valid time window & valid coordinates
    if o_in.ventana_fin <= o_in.ventana_inicio:
        raise HTTPException(
            status_code=400,
            detail="La hora fin de la ventana de entrega debe ser posterior a la hora inicio."
        )

    # Check bounds for Huancayo area (-12.2 to -11.9 lat, -75.4 to -75.0 lng)
    if not (-12.3 <= o_in.latitud <= -11.8 and -75.5 <= o_in.longitud <= -75.0):
        raise HTTPException(
            status_code=400,
            detail=(
                "Las coordenadas GPS proporcionadas se encuentran fuera del área "
                "de cobertura de Huancayo / Valle del Mantaro."
            ),
        )

    pedido = Pedido(
        cliente_id=o_in.cliente_id,
        latitud=o_in.latitud,
        longitud=o_in.longitud,
        punto_referencia=o_in.punto_referencia,
        peso_kg=o_in.peso_kg,
        volumen_m3=o_in.volumen_m3,
        prioridad=o_in.prioridad.upper(),
        tipo_producto=o_in.tipo_producto.upper(),
        ventana_inicio=o_in.ventana_inicio,
        ventana_fin=o_in.ventana_fin,
        estado="PENDIENTE",
    )
    db.add(pedido)
    db.commit()
    db.refresh(pedido)
    return pedido


@router.delete("/{pedido_id}")
def delete_order(
    pedido_id: str,
    payload: PedidoDeleteRequest,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if user.rol not in ("ADMINISTRADOR", "OPERADOR"):
        raise HTTPException(403, "Solo ADMINISTRADOR u OPERADOR pueden eliminar pedidos.")

    order = (
        db.query(Pedido)
        .filter(Pedido.pedido_id == pedido_id)
        .with_for_update()
        .first()
    )
    if not order:
        raise HTTPException(404, "Pedido no encontrado.")
    if order.estado == "CANCELADO":
        raise HTTPException(409, "El pedido ya fue anulado.")

    route_details = (
        db.query(RutaDetalle)
        .filter(RutaDetalle.pedido_id == pedido_id)
        .all()
    )
    active_assignment = (
        db.query(Ruta.ruta_id)
        .join(RutaDetalle, RutaDetalle.ruta_id == Ruta.ruta_id)
        .filter(
            RutaDetalle.pedido_id == pedido_id,
            Ruta.estado.in_(("PLANIFICADA", "EN_PROGRESO")),
        )
        .first()
    )
    if active_assignment:
        raise HTTPException(
            409,
            "El pedido pertenece a una ruta activa. Libere o reasigne la ruta antes de eliminarlo.",
        )
    if order.estado in ("ASIGNADO", "EN_CAMINO") and not route_details:
        raise HTTPException(
            409,
            "El pedido figura asignado sin detalle de ruta; resuelva la asignación antes de eliminarlo.",
        )

    previous_state = order.estado
    physical_delete = previous_state == "PENDIENTE" and not route_details
    action = "PEDIDO_ELIMINADO" if physical_delete else "PEDIDO_ANULADO"
    reason = (payload.motivo or "").strip() or (
        "Pedido pendiente sin asignación eliminado"
        if physical_delete
        else "Pedido con historial operativo anulado"
    )
    record_audit_event(
        db,
        user,
        action=action,
        entity="PEDIDO",
        entity_id=pedido_id,
        reason=reason,
        details={
            "estado_anterior": previous_state,
            "cliente_id": order.cliente_id,
            "peso_kg": order.peso_kg,
            "ventana_inicio": order.ventana_inicio.isoformat(),
            "ventana_fin": order.ventana_fin.isoformat(),
            "ruta_ids_historicas": sorted({
                detail.ruta_id for detail in route_details
            }),
        },
    )

    try:
        if physical_delete:
            db.delete(order)
            result = "ELIMINADO"
        else:
            order.estado = "CANCELADO"
            result = "ANULADO"
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {
        "pedido_id": pedido_id,
        "resultado": result,
        "estado_anterior": previous_state,
    }


@router.get("/viewport/ids")
def viewport_ids(
    south: float = Query(ge=-90, le=90),
    north: float = Query(ge=-90, le=90),
    west: float = Query(ge=-180, le=180),
    east: float = Query(ge=-180, le=180),
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    if south > north or west > east:
        raise HTTPException(422, "Límites geográficos inválidos")
    if user.rol == "CLIENTE":
        link = db.get(CuentaCliente, user.usuario_id)
        if not link:
            return []
        return [
            pedido_id
            for (pedido_id,) in db.query(Pedido.pedido_id).filter(
                Pedido.cliente_id == link.cliente_id,
                Pedido.estado != "CANCELADO",
                Pedido.latitud.between(south, north),
                Pedido.longitud.between(west, east),
            ).all()
        ]
    bounds = dict(south=south, north=north, west=west, east=east)
    if db.bind.dialect.name == "sqlite":
        return list(db.execute(text(VIEWPORT_SQL), bounds).scalars())
    orders = db.query(Pedido).filter(
        Pedido.estado != "CANCELADO",
        Pedido.latitud.between(south, north),
        Pedido.longitud.between(west, east),
    )
    return [order.pedido_id for order in orders.all()]
