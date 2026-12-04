from sqlalchemy import func

from app.models.domain import Ruta


ACTIVE_ROUTE_STATES = ("PLANIFICADA", "EN_PROGRESO", "COMPLETADA")


def get_driver_hours(db, driver, target_date, excluding_route_id=None):
    manual_hours = (
        float(driver.horas_conducidas_manual or 0.0)
        if driver.fecha_horas_conducidas_manual == target_date
        else 0.0
    )
    route_hours_query = (
        db.query(func.coalesce(func.sum(Ruta.horas_conducidas_estimadas), 0.0))
        .filter(
            Ruta.conductor_id == driver.conductor_id,
            Ruta.fecha == target_date,
            Ruta.estado.in_(ACTIVE_ROUTE_STATES),
        )
    )
    if excluding_route_id:
        route_hours_query = route_hours_query.filter(
            Ruta.ruta_id != excluding_route_id
        )
    route_hours = float(route_hours_query.scalar() or 0.0)
    return {
        "horas_conducidas_manual": manual_hours,
        "horas_conducidas_ruta": route_hours,
        "horas_conducidas_dia": manual_hours + route_hours,
    }


def refresh_driver_hours_cache(db, driver, target_date):
    hours = get_driver_hours(db, driver, target_date)
    driver.horas_conducidas_dia = hours["horas_conducidas_dia"]
    return hours
