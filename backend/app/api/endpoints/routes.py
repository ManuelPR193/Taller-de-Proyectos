from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime, timedelta, timezone
from app.db.session import get_db
from app.models.domain import (
    AsignacionManual,
    Ruta,
    RutaDetalle,
    Pedido,
    Vehiculo,
    Conductor,
    CuentaConductor,
    CuentaCliente,
    RutaBase,
    TraficoTramo,
    Usuario,
)
from app.schemas.schemas import (
    RutaAuditorOut,
    RutaClienteDetalleOut,
    RutaClienteOut,
    RutaOut,
    ConductorOut,
    VehiculoOut,
    ManualAssignmentCreate,
    ManualAssignmentUpdate,
    RouteGenerationRequest,
    DeliveryConfirmationRequest,
    ExpressOrderInsertRequest,
)
from app.services.vrptw_solver import VRPTWSolver, haversine_distance
from app.services.road_network import get_road_network
from app.services.driver_hours import get_driver_hours, refresh_driver_hours_cache
from app.services.audit import record_audit_event

from app.core.security import current_user
from app.core.config import settings
from pydantic import BaseModel, Field
from typing import Literal

router = APIRouter()


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def accessible(query, user, db):
    if user.rol == 'CONDUCTOR':
        account = db.get(CuentaConductor, user.usuario_id)
        query = query.filter(
            Ruta.conductor_id == (account.conductor_id if account else '__unlinked__'),
            Ruta.estado != "CANCELADA",
        )
    elif user.rol == 'CLIENTE':
        account = db.get(CuentaCliente, user.usuario_id)
        query = query.join(RutaDetalle).join(Pedido).filter(
            Pedido.cliente_id == (account.cliente_id if account else '__unlinked__'))
    elif user.rol not in ('ADMINISTRADOR', 'OPERADOR', 'AUDITOR'):
        raise HTTPException(403, 'No tiene acceso a rutas operativas')
    return query


def route_response(route, user, db):
    if user.rol == "CLIENTE":
        account = db.get(CuentaCliente, user.usuario_id)
        client_id = account.cliente_id if account else None
        details = [
            RutaClienteDetalleOut(
                ruta_detalle_id=detail.ruta_detalle_id,
                pedido_id=detail.pedido_id,
                orden_visita=detail.orden_visita,
                hora_estimada=detail.hora_estimada,
                hora_real_entrega=detail.hora_real_entrega,
                latitud_entrega=detail.latitud_entrega,
                longitud_entrega=detail.longitud_entrega,
                latitud=detail.latitud,
                longitud=detail.longitud,
            )
            for detail in route.detalles
            if detail.pedido and detail.pedido.cliente_id == client_id
        ]
        return RutaClienteOut(
            ruta_id=route.ruta_id,
            fecha=route.fecha,
            estado=route.estado,
            detalles=details,
        )

    if user.rol == "AUDITOR":
        return RutaAuditorOut(
            ruta_id=route.ruta_id,
            fecha=route.fecha,
            distancia_total_km=route.distancia_total_km,
            co2_total_kg=route.co2_total_kg,
            combustible_estimado_l=route.combustible_estimado_l,
            estado=route.estado,
        )

    return RutaOut.model_validate(route)


def _require_operator(user):
    if user.rol not in ("ADMINISTRADOR", "OPERADOR"):
        raise HTTPException(403, "Solo el operador puede gestionar asignaciones.")


def _validate_manual_orders(db, pedido_ids, fecha, current_route_id=None):
    if len(pedido_ids) != len(set(pedido_ids)):
        raise HTTPException(422, "La selección contiene pedidos duplicados.")
    if not pedido_ids:
        return []

    orders = (
        db.query(Pedido)
        .filter(Pedido.pedido_id.in_(pedido_ids))
        .with_for_update()
        .all()
    )
    if len(orders) != len(pedido_ids):
        raise HTTPException(404, "Uno o más pedidos no existen.")

    active_routes = (
        db.query(Ruta)
        .join(RutaDetalle)
        .filter(
            RutaDetalle.pedido_id.in_(pedido_ids),
            Ruta.estado.in_(("PLANIFICADA", "EN_PROGRESO", "COMPLETADA")),
        )
        .all()
    )
    active_routes_by_order = {}
    for route in active_routes:
        for detail in route.detalles:
            if detail.pedido_id in pedido_ids:
                active_routes_by_order.setdefault(detail.pedido_id, set()).add(route.ruta_id)

    for order in orders:
        if order.estado not in ("PENDIENTE", "ASIGNADO"):
            raise HTTPException(
                409, f"El pedido {order.pedido_id} ya no está pendiente de asignación."
            )
        if order.ventana_fin <= order.ventana_inicio:
            raise HTTPException(422, f"El pedido {order.pedido_id} tiene una ventana horaria inválida.")
        if order.ventana_inicio.date() != fecha or order.ventana_fin.date() != fecha:
            raise HTTPException(
                422,
                f"El pedido {order.pedido_id} no pertenece a la fecha de asignación seleccionada.",
            )
        assigned_route_ids = active_routes_by_order.get(order.pedido_id, set())
        if assigned_route_ids - {current_route_id}:
            raise HTTPException(
                409, f"El pedido {order.pedido_id} ya está asignado a otra ruta."
            )
        if order.estado == "ASIGNADO" and current_route_id not in assigned_route_ids:
            raise HTTPException(
                409, f"El pedido {order.pedido_id} ya está asignado a otra ruta."
            )
    return orders


def _routes_occupying_resources(db, fecha, excluding_route_id=None):
    routes = (
        db.query(Ruta)
        .filter(
            Ruta.fecha == fecha,
            Ruta.estado.in_(("PLANIFICADA", "EN_PROGRESO", "COMPLETADA")),
            Ruta.ruta_id != (excluding_route_id or ""),
        )
        .all()
    )
    return [
        route for route in routes
        if route.estado != "PLANIFICADA" or route.detalles
    ]


def _linked_active_driver_ids(db):
    return {
        conductor_id
        for (conductor_id,) in (
            db.query(CuentaConductor.conductor_id)
            .join(Usuario, Usuario.usuario_id == CuentaConductor.usuario_id)
            .filter(
                Usuario.rol == "CONDUCTOR",
                Usuario.estado == "ACTIVO",
            )
            .all()
        )
    }


def _assignment_options(db, fecha, pedido_ids=None, excluding_route_id=None):
    pedidos = _validate_manual_orders(
        db, pedido_ids or [], fecha, current_route_id=excluding_route_id
    )
    total_weight = sum(order.peso_kg for order in pedidos)
    busy_routes = _routes_occupying_resources(
        db, fecha, excluding_route_id
    )
    busy_vehicle_ids = {route.vehiculo_id for route in busy_routes}
    busy_driver_ids = {route.conductor_id for route in busy_routes}
    linked_driver_ids = _linked_active_driver_ids(db)

    vehicles = (
        db.query(Vehiculo)
        .filter(
            Vehiculo.estado == "DISPONIBLE",
            Vehiculo.capacidad_kg >= total_weight,
        )
        .with_for_update()
        .all()
    )
    drivers = (
        db.query(Conductor)
        .filter(
            Conductor.estado == "DISPONIBLE",
            Conductor.conductor_id.in_(linked_driver_ids),
        )
        .with_for_update()
        .all()
    )

    if excluding_route_id:
        current_route = db.get(Ruta, excluding_route_id)
        if current_route:
            current_vehicle = db.get(Vehiculo, current_route.vehiculo_id)
            current_driver = db.get(Conductor, current_route.conductor_id)
            if (
                current_vehicle
                and current_vehicle.estado not in ("MANTENIMIENTO", "INACTIVO")
                and all(v.vehiculo_id != current_vehicle.vehiculo_id for v in vehicles)
            ):
                vehicles.append(current_vehicle)
            if (
                current_driver
                and current_driver.estado == "DISPONIBLE"
                and get_driver_hours(
                    db, current_driver, fecha, excluding_route_id
                )["horas_conducidas_dia"] < settings.MAX_DRIVER_HOURS_PER_DAY
                and all(d.conductor_id != current_driver.conductor_id for d in drivers)
            ):
                drivers.append(current_driver)

    vehicles = [
        vehicle for vehicle in vehicles
        if vehicle.vehiculo_id not in busy_vehicle_ids
    ]
    drivers = [
        driver for driver in drivers
        if driver.conductor_id not in busy_driver_ids
        and get_driver_hours(
            db, driver, fecha, excluding_route_id
        )["horas_conducidas_dia"] < settings.MAX_DRIVER_HOURS_PER_DAY
    ]
    return pedidos, vehicles, drivers, total_weight


def _unavailable_vehicle_details(
    db, fecha, total_weight, excluding_route_id=None
):
    busy_vehicle_ids = {
        route.vehiculo_id
        for route in _routes_occupying_resources(
            db, fecha, excluding_route_id
        )
    }
    unavailable = []
    for vehicle in db.query(Vehiculo).order_by(Vehiculo.placa).all():
        reasons = []
        if vehicle.estado != "DISPONIBLE":
            reasons.append(f"Estado {vehicle.estado.lower()}")
        if vehicle.capacidad_kg < total_weight:
            reasons.append(
                f"Capacidad insuficiente ({vehicle.capacidad_kg:g} kg; "
                f"pedido {total_weight:g} kg)"
            )
        if vehicle.vehiculo_id in busy_vehicle_ids:
            reasons.append("Ya tiene una ruta asignada para esta fecha")
        if reasons:
            unavailable.append({
                "vehiculo_id": vehicle.vehiculo_id,
                "placa": vehicle.placa,
                "estado": vehicle.estado,
                "capacidad_kg": vehicle.capacidad_kg,
                "motivo": "; ".join(reasons),
            })
    return unavailable


def _unavailable_driver_details(db, fecha, excluding_route_id=None):
    busy_driver_ids = {
        route.conductor_id
        for route in _routes_occupying_resources(
            db, fecha, excluding_route_id
        )
    }
    linked_driver_ids = _linked_active_driver_ids(db)
    max_hours = settings.MAX_DRIVER_HOURS_PER_DAY
    unavailable = []
    for driver in db.query(Conductor).order_by(Conductor.nombre).all():
        reasons = []
        if driver.estado != "DISPONIBLE":
            reasons.append(f"Estado {driver.estado.lower()}")
        if driver.conductor_id not in linked_driver_ids:
            reasons.append("No tiene una cuenta activa de CONDUCTOR vinculada")
        hours = get_driver_hours(
            db, driver, fecha, excluding_route_id
        )
        total_hours = hours["horas_conducidas_dia"]
        if total_hours >= max_hours:
            reasons.append(
                f"Límite diario RN-003 alcanzado ({total_hours:g}/{max_hours:g} h)"
            )
        if driver.conductor_id in busy_driver_ids:
            reasons.append("Ya tiene una ruta asignada para esta fecha")
        if reasons:
            unavailable.append({
                "conductor_id": driver.conductor_id,
                "nombre": driver.nombre,
                "estado": driver.estado,
                **hours,
                "motivo": "; ".join(reasons),
            })
    return unavailable


def _fixed_route_solution(
    vehicle, driver, orders, target_date, db, excluding_route_id=None
):
    if not orders:
        return None
    total_weight = sum(order.peso_kg for order in orders)
    if total_weight > vehicle.capacidad_kg:
        raise HTTPException(
            422,
            f"La carga seleccionada ({total_weight:g} kg) supera la capacidad del vehículo ({vehicle.capacidad_kg:g} kg).",
        )
    hours = get_driver_hours(db, driver, target_date, excluding_route_id)
    if hours["horas_conducidas_dia"] >= settings.MAX_DRIVER_HOURS_PER_DAY:
        raise HTTPException(409, "El conductor ya alcanzó el límite diario RN-003 de 8 horas.")

    solver = VRPTWSolver()
    result = solver.solve(
        [{
            "id": vehicle.vehiculo_id,
            "placa": vehicle.placa,
            "capacidad_kg": vehicle.capacidad_kg,
            "consumo_km_l": vehicle.consumo_km_l,
            "factor_emision_co2": vehicle.factor_emision_co2,
            "anio": vehicle.anio_fabricacion,
        }],
        [{
            "id": driver.conductor_id,
            "nombre": driver.nombre,
            "horas_conducidas": hours["horas_conducidas_dia"],
        }],
        [{
            "id": order.pedido_id,
            "lat": order.latitud,
            "lng": order.longitud,
            "peso_kg": order.peso_kg,
            "prioridad": order.prioridad,
            "inicio": order.ventana_inicio,
            "fin": order.ventana_fin,
        } for order in orders],
        target_date=target_date,
    )
    routes = result.get("routes", [])
    assigned_ids = {
        stop["pedido_id"]
        for route in routes
        for stop in route.get("stops", [])
    }
    if assigned_ids != {order.pedido_id for order in orders}:
        raise HTTPException(
            422,
            result.get("reason")
            or "Los pedidos no caben en las ventanas horarias o exceden RN-003.",
        )
    return routes[0]


def _attach_solution_stops(db, route, orders, solution):
    orders_by_id = {order.pedido_id: order for order in orders}
    current_details = {detail.pedido_id: detail for detail in route.detalles}
    for index, stop in enumerate(solution["stops"], start=1):
        order_id = stop["pedido_id"]
        detail = current_details.get(order_id)
        if detail is None:
            detail = (
                db.query(RutaDetalle)
                .join(Ruta)
                .filter(
                    RutaDetalle.pedido_id == order_id,
                    Ruta.estado == "CANCELADA",
                )
                .order_by(Ruta.creado_en.desc())
                .first()
            )
        if detail is None:
            detail = RutaDetalle(pedido_id=order_id)
            db.add(detail)
        detail.ruta_id = route.ruta_id
        detail.orden_visita = index
        detail.hora_estimada = stop["hora_estimada"]
        detail.latitud = stop["lat"]
        detail.longitud = stop["lng"]
        detail.hora_real_entrega = None
        detail.latitud_entrega = None
        detail.longitud_entrega = None
        order = orders_by_id[order_id]
        order.estado = "ASIGNADO"
        order.motivo_no_asignado = None

    route.distancia_total_km = solution["distancia_total_km"]
    route.co2_total_kg = solution["co2_total_kg"]
    route.combustible_estimado_l = solution["combustible_estimado_l"]
    base = db.get(RutaBase, route.ruta_id)
    if base:
        base.distancia_km = solution["base_distancia_km"]
        base.combustible_l = solution["base_combustible_l"]
    else:
        db.add(RutaBase(
            ruta_id=route.ruta_id,
            distancia_km=solution["base_distancia_km"],
            combustible_l=solution["base_combustible_l"],
        ))


class TrafficInput(BaseModel):
    nivel: Literal['BAJO', 'MEDIO', 'ALTO']
    fuente: str = Field(min_length=3, max_length=120)


@router.get('/{ruta_id}/traffic')
def traffic(ruta_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    route = accessible(db.query(Ruta), user, db).filter(Ruta.ruta_id == ruta_id).first()
    if not route:
        raise HTTPException(404, 'Ruta no encontrada')
    fresh = {t.tramo: t for t in db.query(TraficoTramo).filter(
        TraficoTramo.ruta_id == ruta_id, TraficoTramo.observado_en >= utc_now()-timedelta(minutes=30)).all()}
    return [dict(tramo=i, nivel=fresh[i].nivel if i in fresh else 'SIN_DATOS',
                 fuente=fresh[i].fuente if i in fresh else None,
                 observado_en=fresh[i].observado_en if i in fresh else None)
            for i in range(len(route.detalles)+1)]


@router.put('/{ruta_id}/traffic/{tramo}')
def update_traffic(ruta_id: str, tramo: int, payload: TrafficInput, db: Session = Depends(get_db), user=Depends(current_user)):
    if user.rol not in ('ADMINISTRADOR', 'OPERADOR'):
        raise HTTPException(403, 'Solo el operador puede registrar observaciones')
    route = db.get(Ruta, ruta_id)
    if not route or not 0 <= tramo <= len(route.detalles):
        raise HTTPException(404, 'Tramo no encontrado')
    value = db.get(TraficoTramo, (ruta_id, tramo)) or TraficoTramo(ruta_id=ruta_id, tramo=tramo)
    value.nivel, value.fuente, value.observado_en = payload.nivel, payload.fuente.strip(), utc_now()
    if not value.fuente:
        raise HTTPException(422, 'Indique la fuente')
    db.add(value)
    db.commit()
    return {'ok': True}


@router.get(
    "/",
    response_model=List[RutaOut | RutaClienteOut | RutaAuditorOut],
)
def get_routes(fecha: Optional[date] = None, db: Session = Depends(get_db), user=Depends(current_user)):
    query = accessible(db.query(Ruta), user, db)
    if user.rol == "CONDUCTOR":
        fecha = fecha or date.today()
    if fecha:
        query = query.filter(Ruta.fecha == fecha)
    return [route_response(route, user, db) for route in query.all()]


def _ensure_route_editable(route):
    if route.estado != "PLANIFICADA":
        raise HTTPException(409, "Solo se puede modificar una asignación que aún no está en ejecución.")
    if any(detail.hora_real_entrega is not None for detail in route.detalles):
        raise HTTPException(409, "La ruta ya tiene entregas iniciadas y no se puede modificar.")


@router.get("/assignment-options")
def get_assignment_options(
    fecha: date,
    pedido_ids: Optional[List[str]] = Query(None),
    excluir_ruta_id: Optional[str] = None,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    _require_operator(user)
    if excluir_ruta_id:
        route = db.get(Ruta, excluir_ruta_id)
        if not route:
            raise HTTPException(404, "Ruta no encontrada.")
        _ensure_route_editable(route)

    orders, vehicles, drivers, total_weight = _assignment_options(
        db, fecha, pedido_ids, excluding_route_id=excluir_ruta_id
    )
    current_year = datetime.now().year
    vehicle_output = []
    for vehicle in vehicles:
        item = VehiculoOut.model_validate(vehicle)
        item.es_alto_emisor = current_year - vehicle.anio_fabricacion > 15
        vehicle_output.append(item.model_dump())
    return {
        "fecha": fecha,
        "pedido_ids": [order.pedido_id for order in orders],
        "peso_total_kg": total_weight,
        "horas_maximas_dia": settings.MAX_DRIVER_HOURS_PER_DAY,
        "conductores": [
            {
                **ConductorOut.model_validate(driver).model_dump(),
                **get_driver_hours(db, driver, fecha, excluir_ruta_id),
            }
            for driver in drivers
        ],
        "conductores_no_disponibles": _unavailable_driver_details(
            db, fecha, excluding_route_id=excluir_ruta_id
        ),
        "vehiculos_no_disponibles": _unavailable_vehicle_details(
            db, fecha, total_weight, excluding_route_id=excluir_ruta_id
        ),
        "vehiculos": vehicle_output,
    }


@router.post("/manual", response_model=RutaOut, status_code=201)
def create_manual_assignment(
    payload: ManualAssignmentCreate,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    _require_operator(user)
    try:
        orders, vehicles, drivers, _ = _assignment_options(
            db, payload.fecha, payload.pedido_ids
        )
        vehicle = next(
            (item for item in vehicles if item.vehiculo_id == payload.vehiculo_id),
            None,
        )
        driver = next(
            (item for item in drivers if item.conductor_id == payload.conductor_id),
            None,
        )
        if vehicle is None:
            raise HTTPException(
                409, "El vehículo no está disponible o no tiene capacidad suficiente."
            )
        if driver is None:
            raise HTTPException(409, "El conductor no está disponible o superó RN-003.")

        solution = _fixed_route_solution(vehicle, driver, orders, payload.fecha, db)
        empty_planned_routes = (
            db.query(Ruta)
            .filter(
                Ruta.fecha == payload.fecha,
                Ruta.estado == "PLANIFICADA",
                Ruta.ruta_id.notin_(
                    db.query(RutaDetalle.ruta_id).distinct()
                ),
            )
            .order_by(Ruta.creado_en, Ruta.ruta_id)
            .with_for_update()
            .all()
        )
        route = next(
            (
                item for item in empty_planned_routes
                if item.vehiculo_id == vehicle.vehiculo_id
                and item.conductor_id == driver.conductor_id
            ),
            None,
        )
        if route is None:
            route = next(
                (
                    item for item in empty_planned_routes
                    if item.vehiculo_id == vehicle.vehiculo_id
                    or item.conductor_id == driver.conductor_id
                ),
                None,
            )
        if route is None:
            route = Ruta(
                fecha=payload.fecha,
                estado="PLANIFICADA",
            )
            db.add(route)
        route.vehiculo_id = vehicle.vehiculo_id
        route.conductor_id = driver.conductor_id
        route.distancia_total_km = solution["distancia_total_km"] if solution else 0
        route.co2_total_kg = solution["co2_total_kg"] if solution else 0
        route.combustible_estimado_l = (
            solution["combustible_estimado_l"] if solution else 0
        )
        route.horas_conducidas_estimadas = (
            solution["horas_conducidas_estimadas"] if solution else 0
        )
        db.flush()
        if not db.get(AsignacionManual, route.ruta_id):
            db.add(AsignacionManual(ruta_id=route.ruta_id, creado_por=user.usuario_id))
        if solution:
            _attach_solution_stops(db, route, orders, solution)
        db.flush()
        refresh_driver_hours_cache(db, driver, payload.fecha)
        db.commit()
        db.refresh(route)
    except Exception:
        db.rollback()
        raise
    return route


@router.patch("/{ruta_id}/manual-assignment", response_model=RutaOut)
def update_manual_assignment(
    ruta_id: str,
    payload: ManualAssignmentUpdate,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    _require_operator(user)
    try:
        route = db.get(Ruta, ruta_id)
        if not route:
            raise HTTPException(404, "Ruta no encontrada.")
        _ensure_route_editable(route)
        if not payload.vehiculo_id and not payload.conductor_id:
            raise HTTPException(422, "Indique el nuevo conductor, vehículo o ambos.")

        pedido_ids = [detail.pedido_id for detail in route.detalles]
        orders, vehicles, drivers, _ = _assignment_options(
            db, route.fecha, pedido_ids, excluding_route_id=route.ruta_id
        )
        vehicle_id = payload.vehiculo_id or route.vehiculo_id
        driver_id = payload.conductor_id or route.conductor_id
        vehicle = next(
            (item for item in vehicles if item.vehiculo_id == vehicle_id), None
        )
        driver = next(
            (item for item in drivers if item.conductor_id == driver_id), None
        )
        if vehicle is None:
            raise HTTPException(
                409, "El vehículo no está disponible o no tiene capacidad suficiente."
            )
        if driver is None:
            raise HTTPException(409, "El conductor no está disponible o superó RN-003.")

        solution = _fixed_route_solution(
            vehicle,
            driver,
            orders,
            route.fecha,
            db,
            excluding_route_id=route.ruta_id,
        )
        previous_driver_id = route.conductor_id
        previous_driver = db.get(Conductor, previous_driver_id)
        previous_vehicle_id = route.vehiculo_id
        route.vehiculo_id = vehicle.vehiculo_id
        route.conductor_id = driver.conductor_id
        route.horas_conducidas_estimadas = (
            solution["horas_conducidas_estimadas"] if solution else 0
        )
        if not db.get(AsignacionManual, route.ruta_id):
            db.add(AsignacionManual(ruta_id=route.ruta_id, creado_por=user.usuario_id))
        if solution:
            _attach_solution_stops(db, route, orders, solution)
        if previous_driver_id != driver.conductor_id:
            record_audit_event(
                db,
                user,
                action="CONDUCTOR_RUTA_CAMBIADO",
                entity="RUTA",
                entity_id=route.ruta_id,
                reason="Cambio de conductor solicitado por operador",
                details={
                    "fecha_ruta": route.fecha.isoformat(),
                    "conductor_anterior_id": previous_driver_id,
                    "conductor_anterior_nombre": (
                        previous_driver.nombre if previous_driver else None
                    ),
                    "conductor_nuevo_id": driver.conductor_id,
                    "conductor_nuevo_nombre": driver.nombre,
                    "vehiculo_id": previous_vehicle_id,
                    "pedido_ids": pedido_ids,
                },
            )
        db.flush()
        for driver_id in {previous_driver_id, driver.conductor_id}:
            assigned_driver = db.get(Conductor, driver_id)
            if assigned_driver:
                refresh_driver_hours_cache(db, assigned_driver, route.fecha)
        db.commit()
        db.refresh(route)
    except Exception:
        db.rollback()
        raise
    return route


@router.post("/{ruta_id}/release", response_model=RutaOut)
def release_manual_assignment(
    ruta_id: str,
    db: Session = Depends(get_db),
    user=Depends(current_user),
):
    _require_operator(user)
    route = db.get(Ruta, ruta_id)
    if not route:
        raise HTTPException(404, "Ruta no encontrada.")
    _ensure_route_editable(route)
    try:
        for detail in route.detalles:
            if detail.pedido and detail.pedido.estado == "ASIGNADO":
                detail.pedido.estado = "PENDIENTE"
                detail.pedido.motivo_no_asignado = None
        route.estado = "CANCELADA"
        if not db.get(AsignacionManual, route.ruta_id):
            db.add(AsignacionManual(ruta_id=route.ruta_id, creado_por=user.usuario_id))
        db.flush()
        driver = db.get(Conductor, route.conductor_id)
        if driver:
            refresh_driver_hours_cache(db, driver, route.fecha)
        db.commit()
        db.refresh(route)
    except Exception:
        db.rollback()
        raise
    return route


@router.get(
    "/{ruta_id}",
    response_model=RutaOut | RutaClienteOut | RutaAuditorOut,
)
def get_route_by_id(ruta_id: str, db: Session = Depends(get_db), user=Depends(current_user)):
    route = accessible(db.query(Ruta), user, db).filter(Ruta.ruta_id == ruta_id).first()
    if not route:
        raise HTTPException(status_code=404, detail="Ruta no encontrada")
    return route_response(route, user, db)

@router.post("/generate", response_model=List[RutaOut])
def generate_routes(payload: RouteGenerationRequest, db: Session = Depends(get_db)):
    target_date = payload.fecha or date.today()
    day_start = datetime.combine(target_date, datetime.min.time())
    day_end = day_start + timedelta(days=1)
    active_order_ids = (
        db.query(RutaDetalle.pedido_id)
        .join(Ruta)
        .filter(
            Ruta.fecha == target_date,
            Ruta.estado.in_(("PLANIFICADA", "EN_PROGRESO", "COMPLETADA")),
        )
    )
    pending_orders = (
        db.query(Pedido)
        .filter(
            Pedido.estado == "PENDIENTE",
            Pedido.ventana_inicio >= day_start,
            Pedido.ventana_inicio < day_end,
            Pedido.ventana_fin > Pedido.ventana_inicio,
            Pedido.ventana_fin < day_end,
            ~Pedido.pedido_id.in_(active_order_ids),
        )
        .all()
    )
    if not pending_orders:
        return []

    # Get available vehicles & drivers
    vehicles = db.query(Vehiculo).filter(Vehiculo.estado == "DISPONIBLE").all()
    linked_driver_ids = _linked_active_driver_ids(db)
    drivers = db.query(Conductor).filter(
        Conductor.estado == "DISPONIBLE",
        Conductor.conductor_id.in_(linked_driver_ids),
    ).all()
    busy = _routes_occupying_resources(db, target_date)
    vehicles = [v for v in vehicles if v.vehiculo_id not in {r.vehiculo_id for r in busy}]
    busy_driver_ids = {route.conductor_id for route in busy}
    drivers = [
        driver
        for driver in drivers
        if driver.conductor_id not in busy_driver_ids
        and get_driver_hours(db, driver, target_date)["horas_conducidas_dia"]
        < settings.MAX_DRIVER_HOURS_PER_DAY
    ]

    # RF-003 Infeliz: No vehicles available
    if not vehicles or not drivers:
        raise HTTPException(status_code=400, detail="No existen vehículos o conductores disponibles para la generación de rutas (RF-003).")

    # Format data for VRPTWSolver
    solver_vehicles = [{
        "id": v.vehiculo_id,
        "placa": v.placa,
        "capacidad_kg": v.capacidad_kg,
        "consumo_km_l": v.consumo_km_l,
        "factor_emision_co2": v.factor_emision_co2,
        "anio": v.anio_fabricacion
    } for v in vehicles]

    solver_drivers = [{
        "id": d.conductor_id,
        "nombre": d.nombre,
        "horas_conducidas": get_driver_hours(
            db, d, target_date
        )["horas_conducidas_dia"]
    } for d in drivers]

    solver_orders = [{
        "id": p.pedido_id,
        "lat": p.latitud,
        "lng": p.longitud,
        "peso_kg": p.peso_kg,
        "prioridad": p.prioridad,
        "inicio": p.ventana_inicio,
        "fin": p.ventana_fin
    } for p in pending_orders]

    solver = VRPTWSolver()
    solution = solver.solve(solver_vehicles, solver_drivers, solver_orders, target_date=target_date)

    created_routes = []
    
    try:
        # Manual reservations and routes remain untouched; only pending orders are optimized.
        for r_data in solution.get("routes", []):
            new_route = Ruta(
                vehiculo_id=r_data["vehiculo_id"],
                conductor_id=r_data["conductor_id"],
                fecha=target_date,
                distancia_total_km=r_data["distancia_total_km"],
                co2_total_kg=r_data["co2_total_kg"],
                combustible_estimado_l=r_data["combustible_estimado_l"],
                horas_conducidas_estimadas=r_data["horas_conducidas_estimadas"],
                estado="PLANIFICADA"
            )
            db.add(new_route)
            db.flush()
            _attach_solution_stops(db, new_route, pending_orders, r_data)
            created_routes.append(new_route)

        db.flush()
        for driver_id in {route.conductor_id for route in created_routes}:
            driver = db.get(Conductor, driver_id)
            if driver:
                refresh_driver_hours_cache(db, driver, target_date)

        # Mark unassigned orders (RF-003 Ruta Feliz)
        orders_by_id = {order.pedido_id: order for order in pending_orders}
        for unassigned_id in solution.get("unassigned_orders", []):
            order_obj = orders_by_id.get(unassigned_id)
            if order_obj:
                order_obj.motivo_no_asignado = solution.get(
                    "reason", "Capacidad insuficiente"
                )

        db.commit()
    except Exception:
        db.rollback()
        raise
    for r in created_routes:
        db.refresh(r)

    return created_routes

@router.post("/deliver-confirm")
def confirm_delivery(payload: DeliveryConfirmationRequest, db: Session = Depends(get_db), user=Depends(current_user)):
    """RN-010: Mandatory delivery confirmation with GPS and timestamp from Driver Mode."""
    detail = db.query(RutaDetalle).filter(RutaDetalle.ruta_detalle_id == payload.ruta_detalle_id).first()
    if not detail:
        raise HTTPException(status_code=404, detail="Detalle de ruta no encontrado.")

    if not accessible(db.query(Ruta), user, db).filter(Ruta.ruta_id == detail.ruta_id).first():
        raise HTTPException(403, 'La entrega pertenece a otro conductor')
    if detail.hora_real_entrega is not None:
        return {"message": "Entrega ya confirmada", "hora_entrega": detail.hora_real_entrega,
                "latitud_entrega": detail.latitud_entrega, "longitud_entrega": detail.longitud_entrega}
    detail.hora_real_entrega = datetime.now()
    detail.latitud_entrega = payload.latitud
    detail.longitud_entrega = payload.longitud
    order = db.query(Pedido).filter(Pedido.pedido_id == detail.pedido_id).first()
    if order:
        order.estado = "ENTREGADO"

    # Check if all orders in route are delivered
    route = detail.ruta
    if route:
        all_delivered = all(
            d.hora_real_entrega is not None or (d.pedido and d.pedido.estado == "ENTREGADO")
            for d in route.detalles
        )
        if all_delivered:
            route.estado = "COMPLETADA"
        driver = db.get(Conductor, route.conductor_id)
        if driver:
            refresh_driver_hours_cache(db, driver, route.fecha)

    db.commit()
    return {"message": "Entrega confirmada exitosamente (RN-010).", "hora_entrega": detail.hora_real_entrega,
            "latitud_entrega": detail.latitud_entrega, "longitud_entrega": detail.longitud_entrega}

@router.post("/reoptimize-express")
def insert_express_order(payload: ExpressOrderInsertRequest, db: Session = Depends(get_db)):
    """RN-004 / RF-007: Insert express order into nearest active route with available capacity."""
    order = db.query(Pedido).filter(Pedido.pedido_id == payload.pedido_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Pedido no encontrado.")

    if order.estado != "PENDIENTE" or order.detalles_ruta:
        raise HTTPException(409, "El pedido ya fue asignado o no esta pendiente")

    if order.prioridad != "EXPRESS":
        order.prioridad = "EXPRESS"

    active_routes = db.query(Ruta).filter(
        Ruta.estado.in_(["PLANIFICADA", "EN_PROGRESO"]),
        ~Ruta.ruta_id.in_(db.query(AsignacionManual.ruta_id)),
    ).all()
    if not active_routes:
        raise HTTPException(status_code=400, detail="No existen rutas activas para insertar la orden express.")

    solver = VRPTWSolver()
    routes_payload = []
    for r in active_routes:
        remaining_weight = sum(d.pedido.peso_kg for d in r.detalles if d.pedido and not d.hora_real_entrega)
        if not r.vehiculo or remaining_weight + order.peso_kg > r.vehiculo.capacidad_kg:
            continue
        routes_payload.append({
            "ruta_id": r.ruta_id,
            "stops": [{"pedido_id": d.pedido_id, "lat": d.latitud, "lng": d.longitud} for d in r.detalles]
        })

    res = solver.insert_express_order({"id": order.pedido_id, "lat": order.latitud, "lng": order.longitud}, routes_payload)
    if res["success"]:
        order.estado = "ASIGNADO"
        order.motivo_no_asignado = None
        target_route = db.query(Ruta).filter(Ruta.ruta_id == res["route_id"]).first()
        if target_route:
            insert_pos = res["insert_position"] + 1
            for d in target_route.detalles:
                if d.orden_visita >= insert_pos:
                    d.orden_visita += 1

            new_detail = RutaDetalle(
                ruta_id=target_route.ruta_id,
                pedido_id=order.pedido_id,
                orden_visita=insert_pos,
                hora_estimada=datetime.now() + timedelta(minutes=30),
                latitud=order.latitud,
                longitud=order.longitud
            )
            db.add(new_detail)
            db.flush()

            # Insertion invalidates the previous comparison and traffic segment numbering.
            db.query(RutaBase).filter(RutaBase.ruta_id == target_route.ruta_id).delete()
            db.query(TraficoTramo).filter(TraficoTramo.ruta_id == target_route.ruta_id).delete()
            # Recalculate route metrics
            veh = target_route.vehiculo
            depot_lat, depot_lng = solver.depot_lat, solver.depot_lng
            all_stops = db.query(RutaDetalle).filter(RutaDetalle.ruta_id == target_route.ruta_id).order_by(RutaDetalle.orden_visita).all()
            
            pts = [(depot_lat, depot_lng)] + [(s.latitud, s.longitud) for s in all_stops] + [(depot_lat, depot_lng)]
            tot_km = get_road_network().route(pts)["routes"][0]["distance"] / 1000
            
            target_route.distancia_total_km = round(tot_km, 2)
            if veh:
                target_route.co2_total_kg = round(tot_km * veh.factor_emision_co2, 2)
                target_route.combustible_estimado_l = round(tot_km / veh.consumo_km_l, 2) if veh.consumo_km_l > 0 else 0.0

        db.commit()
        return {"message": f"Pedido Express insertado exitosamente en la ruta {res['route_id']} (RN-004).", "detalles": res}
    else:
        raise HTTPException(status_code=400, detail=res["message"])

