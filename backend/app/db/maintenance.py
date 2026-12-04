"""Explicit database initialization and maintenance operations."""

from sqlalchemy.engine import Engine
from sqlalchemy import inspect

from app.db.delivery_gps_migration import add_delivery_gps_columns
from app.db.security_migration import encrypt_legacy_driver_dni
from app.db.spatial import install_spatial_index
from app.db.session import Base
from app.models import domain as _domain
from app.models.domain import RegistroAuditoria


def initialize_database(engine: Engine) -> None:
    """Apply additive schema setup and maintenance to an explicitly selected engine."""
    Base.metadata.create_all(bind=engine)
    add_driver_hours_columns(engine)
    add_delivery_gps_columns(engine)
    encrypt_legacy_driver_dni(engine)
    install_spatial_index(engine)


def ensure_operational_audit_table(engine: Engine) -> None:
    """Create only the additive audit table without altering operational rows."""
    RegistroAuditoria.__table__.create(bind=engine, checkfirst=True)


def add_driver_hours_columns(engine: Engine) -> None:
    """Add separate manual and route-hour storage to existing operational tables."""
    inspector = inspect(engine)
    tables = set(inspector.get_table_names())
    if "conductores" not in tables or "rutas" not in tables:
        return

    driver_columns = {column["name"] for column in inspector.get_columns("conductores")}
    route_columns = {column["name"] for column in inspector.get_columns("rutas")}
    with engine.begin() as connection:
        if "horas_conducidas_manual" not in driver_columns:
            connection.exec_driver_sql(
                "ALTER TABLE conductores ADD COLUMN "
                "horas_conducidas_manual FLOAT NOT NULL DEFAULT 0"
            )
            connection.exec_driver_sql(
                "UPDATE conductores SET horas_conducidas_manual = horas_conducidas_dia"
            )
        if "fecha_horas_conducidas_manual" not in driver_columns:
            connection.exec_driver_sql(
                "ALTER TABLE conductores ADD COLUMN fecha_horas_conducidas_manual DATE"
            )
            connection.exec_driver_sql(
                "UPDATE conductores "
                "SET fecha_horas_conducidas_manual = CURRENT_DATE "
                "WHERE horas_conducidas_manual > 0"
            )
        if "horas_conducidas_estimadas" not in route_columns:
            connection.exec_driver_sql(
                "ALTER TABLE rutas ADD COLUMN "
                "horas_conducidas_estimadas FLOAT NOT NULL DEFAULT 0"
            )
