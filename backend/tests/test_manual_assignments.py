"""Manual assignment integration tests using a fresh temporary SQLite database."""
import json
import os
import sys
import unittest
from datetime import date, datetime, time, timedelta
from pathlib import Path
from tempfile import gettempdir
from unittest.mock import patch
from uuid import uuid4

from sqlalchemy.engine import make_url


TEST_DATABASE_URL = os.environ.get("ECOLOGISTICA_ISOLATED_TEST_DATABASE_URL")
if not TEST_DATABASE_URL:
    raise unittest.SkipTest("Set ECOLOGISTICA_ISOLATED_TEST_DATABASE_URL to the isolated test copy.")

test_database_url = make_url(TEST_DATABASE_URL)
if test_database_url.drivername.split("+", 1)[0] != "sqlite" or not test_database_url.database:
    raise RuntimeError("Manual assignment tests require a file-backed SQLite test database.")

TEST_DATABASE_PATH = Path(test_database_url.database).resolve()
TEST_TEMP_ROOT = Path(gettempdir()).resolve()
ACTIVE_DATABASE_PATH = (Path(__file__).resolve().parents[1] / "ecologistica.db").resolve()
if (
    TEST_DATABASE_PATH.name.casefold() != "ecologistica-test.db"
    or not TEST_DATABASE_PATH.parent.name.casefold().startswith("ecologistica-route-test-")
    or TEST_DATABASE_PATH.parent.parent != TEST_TEMP_ROOT
    or TEST_DATABASE_PATH == ACTIVE_DATABASE_PATH
    or TEST_DATABASE_PATH.exists()
):
    raise RuntimeError("Manual assignment tests require a new temporary SQLite database.")

os.environ["DATABASE_URL"] = TEST_DATABASE_URL
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import Session

from app.core.security import create_access_token
from app.db.maintenance import add_driver_hours_columns
from app.db.session import Base, get_db
from app.main import app
from app.models.domain import (
    AsignacionManual,
    Cliente,
    Conductor,
    CuentaCliente,
    CuentaConductor,
    HistorialHorasConductor,
    Pedido,
    RegistroAuditoria,
    Ruta,
    RutaDetalle,
    Usuario,
    Vehiculo,
)
from app.services.vrptw_solver import haversine_distance

engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

if (
    engine.dialect.name != "sqlite"
    or Path(engine.url.database).resolve() != TEST_DATABASE_PATH
    or Path(engine.url.database).resolve() == ACTIVE_DATABASE_PATH
):
    raise RuntimeError("The application engine is not bound to the isolated test database.")


def setUpModule():
    TEST_DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    existing_tables = set(inspect(engine).get_table_names())
    required_tables = {
        "usuarios",
        "conductores",
        "cuentas_conductor",
        "vehiculos",
        "clientes",
        "pedidos",
        "rutas",
        "ruta_detalle",
        "registros_auditoria",
    }
    if not required_tables.issubset(existing_tables):
        raise RuntimeError("The isolated test copy is missing required project tables.")
    with engine.begin() as connection:
        AsignacionManual.__table__.create(bind=connection, checkfirst=True)
        HistorialHorasConductor.__table__.create(bind=connection, checkfirst=True)
    add_driver_hours_columns(engine)


def tearDownModule():
    engine.dispose()


class DeterministicNetwork:
    def matrix(self, points):
        return [
            [
                0 if start == end else max(
                    1,
                    int(round(haversine_distance(*start, *end) * 1250)),
                )
                for end in points
            ]
            for start in points
        ]


TEST_NETWORK = DeterministicNetwork()


class ManualAssignmentApiTests(unittest.TestCase):
    def setUp(self):
        self.connection = engine.connect()
        self.addCleanup(self.connection.close)
        self.transaction = self.connection.begin()
        self.connection.exec_driver_sql("BEGIN IMMEDIATE")
        self.addCleanup(self.transaction.rollback)
        self.prefix = uuid4().hex
        self.test_date = date(2099, 1, 1) + timedelta(
            days=int(self.prefix[:8], 16) % 100000
        )
        self.operator_id = f"op-{self.prefix}"
        self.operator_email = f"operator-{self.prefix}@test.invalid"
        self.admin_id = f"admin-{self.prefix}"
        self.admin_email = f"admin-{self.prefix}@test.invalid"
        self.auditor_id = f"auditor-{self.prefix}"
        self.auditor_email = f"auditor-{self.prefix}@test.invalid"
        self.client_user_id = f"client-user-{self.prefix}"
        self.client_email = f"client-{self.prefix}@test.invalid"
        self.new_client_user_id = f"new-client-user-{self.prefix}"
        self.new_client_email = f"new-client-{self.prefix}@test.invalid"
        self.driver_ids = [f"d{index}-{self.prefix}" for index in range(1, 4)]
        self.driver_emails = [
            f"driver{index}-{self.prefix}@test.invalid"
            for index in range(1, 4)
        ]
        self.vehicle_ids = [f"v{index}-{self.prefix}" for index in range(1, 3)]
        self.client_id = f"c-{self.prefix}"
        self.order_ids = []
        self._insert_base_data()

        def isolated_db():
            session = Session(
                bind=self.connection,
                join_transaction_mode="create_savepoint",
            )
            try:
                yield session
            finally:
                session.close()

        previous_override = app.dependency_overrides.get(get_db)
        app.dependency_overrides[get_db] = isolated_db
        self.addCleanup(
            self._restore_db_override,
            previous_override,
        )
        self.client = TestClient(app, raise_server_exceptions=True)
        self.addCleanup(self.client.close)
        self.authenticate(self.operator_email)
        self.network_patch = patch(
            "app.services.vrptw_solver.get_road_network",
            return_value=TEST_NETWORK,
        )
        self.network_patch.start()
        self.addCleanup(self.network_patch.stop)

    @staticmethod
    def _restore_db_override(previous_override):
        if previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = previous_override

    def session(self):
        return Session(
            bind=self.connection,
            join_transaction_mode="create_savepoint",
        )

    def _insert_base_data(self):
        with self.session() as db:
            db.add(Usuario(
                usuario_id=self.operator_id,
                email=self.operator_email,
                password_hash="test-only",
                rol="OPERADOR",
                estado="ACTIVO",
            ))
            db.add(Usuario(
                usuario_id=self.admin_id,
                email=self.admin_email,
                password_hash="test-only",
                rol="ADMINISTRADOR",
                estado="ACTIVO",
            ))
            db.add(Usuario(
                usuario_id=self.auditor_id,
                email=self.auditor_email,
                password_hash="test-only",
                rol="AUDITOR",
                estado="ACTIVO",
            ))
            db.add(Usuario(
                usuario_id=self.client_user_id,
                email=self.client_email,
                password_hash="test-only",
                rol="CLIENTE",
                estado="ACTIVO",
            ))
            db.add(Usuario(
                usuario_id=self.new_client_user_id,
                email=self.new_client_email,
                password_hash="test-only",
                rol="CLIENTE",
                estado="ACTIVO",
            ))
            for index, (driver_id, email) in enumerate(
                zip(self.driver_ids, self.driver_emails),
                start=1,
            ):
                user_id = f"cu{index}-{self.prefix}"
                hours = 8 if index == 3 else 0
                db.add(Usuario(
                    usuario_id=user_id,
                    email=email,
                    password_hash="test-only",
                    rol="CONDUCTOR",
                    estado="ACTIVO",
                ))
                dni = str((int(self.prefix[:8], 16) + index) % 100000000).zfill(8)
                db.add(Conductor(
                    conductor_id=driver_id,
                    nombre=f"Conductor de prueba {index}",
                    dni=dni,
                    categoria_licencia="A2",
                    horas_conducidas_dia=hours,
                    horas_conducidas_manual=hours,
                    fecha_horas_conducidas_manual=self.test_date,
                    estado="DISPONIBLE",
                ))
                db.add(CuentaConductor(
                    usuario_id=user_id,
                    conductor_id=driver_id,
                ))

            for index, vehicle_id in enumerate(self.vehicle_ids, start=1):
                db.add(Vehiculo(
                    vehiculo_id=vehicle_id,
                    placa=f"TST{self.prefix[:5].upper()}{index}",
                    tipo="FURGON",
                    capacidad_kg=100 if index == 1 else 50,
                    consumo_km_l=10,
                    factor_emision_co2=0.2,
                    anio_fabricacion=2025,
                    estado="DISPONIBLE",
                ))
            db.add(Cliente(
                cliente_id=self.client_id,
                nombre_negocio=f"Bodega prueba {self.prefix}",
                distrito="Huancayo",
                latitud=-12.0656,
                longitud=-75.2048,
            ))
            other_client_id = f"other-c-{self.prefix}"
            db.add(Cliente(
                cliente_id=other_client_id,
                nombre_negocio=f"Otro cliente de prueba {self.prefix}",
                distrito="Chilca",
                latitud=-12.08,
                longitud=-75.2,
            ))
            db.add(CuentaCliente(
                usuario_id=self.client_user_id,
                cliente_id=self.client_id,
            ))
            db.commit()
        self.other_client_id = other_client_id

    def authenticate(self, email):
        self.client.headers["Authorization"] = (
            "Bearer " + create_access_token({"sub": email})
        )

    def add_order(
        self,
        weight=20,
        start=time(8),
        end=time(16),
        lat=-12.066,
        client_id=None,
    ):
        order_id = f"o-{uuid4().hex}"
        self.order_ids.append(order_id)
        start_at = datetime.combine(self.test_date, start)
        end_at = datetime.combine(self.test_date, end)
        with self.session() as db:
            db.add(Pedido(
                pedido_id=order_id,
                cliente_id=client_id or self.client_id,
                latitud=lat,
                longitud=-75.205,
                peso_kg=weight,
                volumen_m3=0.1,
                prioridad="ESTANDAR",
                tipo_producto="NO_PERECEDERO",
                ventana_inicio=start_at,
                ventana_fin=end_at,
                estado="PENDIENTE",
            ))
            db.commit()
        return order_id

    def test_vehicle_read_create_edit_and_validation(self):
        vehicles = self.client.get("/api/v1/vehicles/")
        self.assertEqual(vehicles.status_code, 200, vehicles.text)
        self.assertEqual(len(vehicles.json()), 2)

        payload = {
            "placa": f"QA-{self.prefix[:6].upper()}",
            "tipo": "CAMIONETA",
            "capacidad_kg": 900,
            "consumo_km_l": 11.5,
            "factor_emision_co2": 0.21,
            "anio_fabricacion": 2022,
        }
        created = self.client.post("/api/v1/vehicles/", json=payload)
        self.assertEqual(created.status_code, 200, created.text)
        vehicle_id = created.json()["vehiculo_id"]

        updated_payload = {
            **payload,
            "placa": f"ED-{self.prefix[:6].upper()}",
            "capacidad_kg": 1000,
        }
        updated = self.client.patch(
            f"/api/v1/vehicles/{vehicle_id}",
            json=updated_payload,
        )
        self.assertEqual(updated.status_code, 200, updated.text)
        self.assertEqual(updated.json()["placa"], updated_payload["placa"])
        self.assertEqual(updated.json()["capacidad_kg"], 1000)

        existing_vehicles = self.client.get("/api/v1/vehicles/").json()
        other_vehicle = next(
            item
            for item in existing_vehicles
            if item["vehiculo_id"] == self.vehicle_ids[1]
        )
        duplicate = self.client.patch(
            f"/api/v1/vehicles/{self.vehicle_ids[0]}",
            json={**payload, "placa": other_vehicle["placa"]},
        )
        self.assertEqual(duplicate.status_code, 409, duplicate.text)

        future_year = self.client.post(
            "/api/v1/vehicles/",
            json={**payload, "placa": f"FY-{self.prefix[:6].upper()}",
                  "anio_fabricacion": datetime.now().year + 1},
        )
        self.assertEqual(future_year.status_code, 400, future_year.text)

        assigned_order = self.add_order(weight=20)
        assignment = self.create_assignment(
            vehicle_index=1,
            order_ids=[assigned_order],
        )
        self.assertEqual(assignment.status_code, 201, assignment.text)
        active_vehicle = next(
            item
            for item in self.client.get("/api/v1/vehicles/").json()
            if item["vehiculo_id"] == self.vehicle_ids[1]
        )
        too_small = self.client.patch(
            f"/api/v1/vehicles/{self.vehicle_ids[1]}",
            json={
                **payload,
                "placa": active_vehicle["placa"],
                "capacidad_kg": 5,
            },
        )
        self.assertEqual(too_small.status_code, 409, too_small.text)

    def test_only_admin_can_delete_vehicle_without_route_history(self):
        vehicle_id = self.vehicle_ids[0]
        reason = "Retiro de unidad sin historial"
        payload = {"motivo": reason}

        denied = self.client.request(
            "DELETE",
            f"/api/v1/vehicles/{vehicle_id}",
            json=payload,
        )
        self.assertEqual(denied.status_code, 403, denied.text)
        with self.session() as db:
            self.assertIsNotNone(db.get(Vehiculo, vehicle_id))

        self.authenticate(self.admin_email)
        deleted = self.client.request(
            "DELETE",
            f"/api/v1/vehicles/{vehicle_id}",
            json=payload,
        )
        self.assertEqual(deleted.status_code, 200, deleted.text)
        self.assertEqual(deleted.json()["resultado"], "ELIMINADO")
        with self.session() as db:
            self.assertIsNone(db.get(Vehiculo, vehicle_id))
            audit = (
                db.query(RegistroAuditoria)
                .filter(
                    RegistroAuditoria.accion == "VEHICULO_ELIMINADO",
                    RegistroAuditoria.entidad_id == vehicle_id,
                )
                .one()
            )
            self.assertEqual(audit.usuario_id, self.admin_id)
            self.assertEqual(audit.motivo, reason)
            self.assertEqual(
                json.loads(audit.detalles_json)["placa"],
                f"TST{self.prefix[:5].upper()}1",
            )
            self.assertIsNotNone(audit.creado_en)

    def test_vehicle_delete_blocks_pending_assignment_without_changing_records(self):
        assignment = self.create_assignment(vehicle_index=0)
        self.assertEqual(assignment.status_code, 201, assignment.text)
        route_id = assignment.json()["ruta_id"]
        vehicle_id = self.vehicle_ids[0]

        self.authenticate(self.admin_email)
        blocked = self.client.request(
            "DELETE",
            f"/api/v1/vehicles/{vehicle_id}",
            json={"motivo": "Intento sobre asignación activa"},
        )
        self.assertEqual(blocked.status_code, 409, blocked.text)
        self.assertIn("ruta activa o una asignación pendiente", blocked.text)
        with self.session() as db:
            self.assertIsNotNone(db.get(Vehiculo, vehicle_id))
            self.assertIsNotNone(db.get(Ruta, route_id))
            self.assertEqual(
                db.query(RegistroAuditoria)
                .filter(RegistroAuditoria.entidad_id == vehicle_id)
                .count(),
                0,
            )

    def test_vehicle_with_completed_route_is_deactivated_and_history_is_preserved(self):
        order_id = self.add_order()
        assignment = self.create_assignment(
            vehicle_index=0,
            order_ids=[order_id],
        )
        self.assertEqual(assignment.status_code, 201, assignment.text)
        route_id = assignment.json()["ruta_id"]
        vehicle_id = self.vehicle_ids[0]
        with self.session() as db:
            db.get(Ruta, route_id).estado = "COMPLETADA"
            db.commit()

        self.authenticate(self.admin_email)
        response = self.client.request(
            "DELETE",
            f"/api/v1/vehicles/{vehicle_id}",
            json={"motivo": "Fin de vida útil"},
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["resultado"], "DADO_DE_BAJA")
        self.assertEqual(response.json()["estado"], "INACTIVO")
        with self.session() as db:
            self.assertEqual(db.get(Vehiculo, vehicle_id).estado, "INACTIVO")
            self.assertEqual(db.get(Ruta, route_id).estado, "COMPLETADA")
            self.assertEqual(
                db.query(RutaDetalle)
                .filter(
                    RutaDetalle.ruta_id == route_id,
                    RutaDetalle.pedido_id == order_id,
                )
                .count(),
                1,
            )
            self.assertIsNotNone(db.get(Pedido, order_id))
            audit = (
                db.query(RegistroAuditoria)
                .filter(
                    RegistroAuditoria.accion == "VEHICULO_DADO_DE_BAJA",
                    RegistroAuditoria.entidad_id == vehicle_id,
                )
                .one()
            )
            self.assertEqual(audit.usuario_id, self.admin_id)
            self.assertEqual(audit.motivo, "Fin de vida útil")

        active_vehicles = self.client.get("/api/v1/vehicles/")
        self.assertEqual(active_vehicles.status_code, 200, active_vehicles.text)
        self.assertNotIn(
            vehicle_id,
            {vehicle["vehiculo_id"] for vehicle in active_vehicles.json()},
        )
        inactive_vehicles = self.client.get(
            "/api/v1/vehicles/",
            params={"estado": "INACTIVOS"},
        )
        self.assertEqual(inactive_vehicles.status_code, 200, inactive_vehicles.text)
        self.assertIn(
            vehicle_id,
            {vehicle["vehiculo_id"] for vehicle in inactive_vehicles.json()},
        )
        reactivation = self.client.patch(
            f"/api/v1/vehicles/{vehicle_id}/status",
            json={"estado": "DISPONIBLE"},
        )
        self.assertEqual(reactivation.status_code, 409, reactivation.text)

        historical_routes = self.client.get(
            "/api/v1/routes/",
            params={"fecha": self.test_date.isoformat()},
        )
        self.assertEqual(historical_routes.status_code, 200, historical_routes.text)
        preserved_route = next(
            route for route in historical_routes.json()
            if route["ruta_id"] == route_id
        )
        self.assertEqual(preserved_route["conductor"]["nombre"], "Conductor de prueba 1")

        self.authenticate(self.operator_email)
        self.assertEqual(
            self.client.get(
                "/api/v1/vehicles/",
                params={"estado": "INACTIVOS"},
            ).status_code,
            403,
        )
        options = self.client.get(
            "/api/v1/routes/assignment-options",
            params={"fecha": self.test_date.isoformat()},
        )
        self.assertEqual(options.status_code, 200, options.text)
        self.assertNotIn(
            vehicle_id,
            {vehicle["vehiculo_id"] for vehicle in options.json()["vehiculos"]},
        )

    def test_auditor_reads_hours_audit_without_driver_registry_access(self):
        update = self.client.patch(
            f"/api/v1/drivers/{self.driver_ids[0]}/hours",
            json={"horas_conducidas_manual": 2},
        )
        self.assertEqual(update.status_code, 403, update.text)

        self.authenticate(self.admin_email)
        update = self.client.patch(
            f"/api/v1/drivers/{self.driver_ids[0]}/hours",
            json={"horas_conducidas_manual": 2},
        )
        self.assertEqual(update.status_code, 200, update.text)

        self.authenticate(self.auditor_email)
        audit = self.client.get("/api/v1/drivers/audit/hours")
        self.assertEqual(audit.status_code, 200, audit.text)
        self.assertEqual(len(audit.json()), 1)
        record = audit.json()[0]
        self.assertEqual(record["conductor_nombre"], "Conductor de prueba 1")
        self.assertEqual(record["modificado_por"], self.admin_id)
        self.assertEqual(record["horas_manuales_anteriores"], 0)
        self.assertEqual(record["horas_manuales_nuevas"], 2)
        self.assertIn("modificado_en", record)
        self.assertNotIn("dni", record)
        self.assertEqual(self.client.get("/api/v1/drivers/").status_code, 403)

        self.authenticate(self.operator_email)
        denied_report = self.client.get("/api/v1/drivers/audit/hours")
        self.assertEqual(denied_report.status_code, 403, denied_report.text)

    def test_client_order_registration_and_role_scoping(self):
        own_order_id = self.add_order()
        other_order_id = self.add_order(client_id=self.other_client_id)

        self.authenticate(self.client_email)
        own_clients = self.client.get("/api/v1/clients/")
        self.assertEqual(own_clients.status_code, 200, own_clients.text)
        self.assertEqual(
            [client["cliente_id"] for client in own_clients.json()],
            [self.client_id],
        )
        own_orders = self.client.get("/api/v1/orders/")
        self.assertEqual(own_orders.status_code, 200, own_orders.text)
        self.assertEqual(
            {order["pedido_id"] for order in own_orders.json()},
            {own_order_id},
        )

        self.authenticate(self.new_client_email)
        new_profile = self.client.post(
            "/api/v1/clients/",
            json={
                "nombre_negocio": "Perfil registrado desde prueba",
                "distrito": "Huancayo",
                "latitud": -12.06,
                "longitud": -75.2,
            },
        )
        self.assertEqual(new_profile.status_code, 200, new_profile.text)
        new_client_id = new_profile.json()["cliente_id"]
        create_order = self.client.post(
            "/api/v1/orders/",
            json={
                "cliente_id": new_client_id,
                "latitud": -12.06,
                "longitud": -75.2,
                "peso_kg": 15,
                "volumen_m3": 0.1,
                "prioridad": "ESTANDAR",
                "tipo_producto": "NO_PERECEDERO",
                "ventana_inicio": datetime.combine(
                    self.test_date, time(8)
                ).isoformat(),
                "ventana_fin": datetime.combine(
                    self.test_date, time(16)
                ).isoformat(),
            },
        )
        self.assertEqual(create_order.status_code, 200, create_order.text)
        denied_order = self.client.post(
            "/api/v1/orders/",
            json={
                "cliente_id": self.other_client_id,
                "latitud": -12.06,
                "longitud": -75.2,
                "peso_kg": 15,
                "volumen_m3": 0.1,
                "ventana_inicio": datetime.combine(
                    self.test_date, time(8)
                ).isoformat(),
                "ventana_fin": datetime.combine(
                    self.test_date, time(16)
                ).isoformat(),
            },
        )
        self.assertEqual(denied_order.status_code, 403, denied_order.text)

        for email in (self.driver_emails[0], self.auditor_email):
            self.authenticate(email)
            for path in ("/api/v1/clients/", "/api/v1/orders/", "/api/v1/vehicles/"):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 403, f"{path}: {response.text}")

        for email in (self.operator_email, self.admin_email):
            self.authenticate(email)
            orders = self.client.get("/api/v1/orders/")
            clients = self.client.get("/api/v1/clients/")
            vehicles = self.client.get("/api/v1/vehicles/")
            self.assertEqual(orders.status_code, 200, orders.text)
            self.assertEqual(clients.status_code, 200, clients.text)
            self.assertEqual(vehicles.status_code, 200, vehicles.text)
            self.assertIn(other_order_id, {item["pedido_id"] for item in orders.json()})

    def create_assignment(self, driver_index=0, vehicle_index=0, order_ids=None):
        return self.client.post(
            "/api/v1/routes/manual",
            json={
                "vehiculo_id": self.vehicle_ids[vehicle_index],
                "conductor_id": self.driver_ids[driver_index],
                "fecha": self.test_date.isoformat(),
                "pedido_ids": order_ids or [],
            },
        )

    def test_assign_orders_and_reject_duplicate_order_or_resource(self):
        order_id = self.add_order()
        response = self.create_assignment(order_ids=[order_id])
        self.assertEqual(response.status_code, 201, response.text)
        route = response.json()
        self.assertEqual(route["origen"], "MANUAL")
        self.assertEqual(route["conductor_id"], self.driver_ids[0])
        self.assertEqual(route["vehiculo_id"], self.vehicle_ids[0])
        self.assertEqual([detail["pedido_id"] for detail in route["detalles"]], [order_id])
        with self.session() as db:
            assigned_route = db.get(Ruta, route["ruta_id"])
            self.assertGreater(assigned_route.horas_conducidas_estimadas, 0)
            self.assertAlmostEqual(
                db.get(Conductor, self.driver_ids[0]).horas_conducidas_dia,
                assigned_route.horas_conducidas_estimadas,
            )

        duplicate_order = self.create_assignment(
            driver_index=1,
            vehicle_index=1,
            order_ids=[order_id],
        )
        self.assertEqual(duplicate_order.status_code, 409, duplicate_order.text)

        duplicate_vehicle = self.create_assignment(driver_index=1, vehicle_index=0)
        self.assertEqual(duplicate_vehicle.status_code, 409, duplicate_vehicle.text)

    def test_options_filter_driver_hours_and_vehicle_capacity(self):
        order_id = self.add_order(weight=60)
        response = self.client.get(
            "/api/v1/routes/assignment-options",
            params={"fecha": self.test_date.isoformat(), "pedido_ids": [order_id]},
        )
        self.assertEqual(response.status_code, 200, response.text)
        options = response.json()
        available_vehicle_ids = {
            vehicle["vehiculo_id"] for vehicle in options["vehiculos"]
        }
        self.assertIn(self.vehicle_ids[0], available_vehicle_ids)
        self.assertNotIn(self.vehicle_ids[1], available_vehicle_ids)
        available_driver_ids = {
            driver["conductor_id"] for driver in options["conductores"]
        }
        self.assertEqual(
            available_driver_ids.intersection(self.driver_ids),
            set(self.driver_ids[:2]),
        )
        self.assertEqual(options["peso_total_kg"], 60)
        self.assertEqual(options["horas_maximas_dia"], 8)
        unavailable_drivers = {
            driver["conductor_id"]: driver
            for driver in options["conductores_no_disponibles"]
        }
        self.assertIn(self.driver_ids[2], unavailable_drivers)
        self.assertIn("8/8 h", unavailable_drivers[self.driver_ids[2]]["motivo"])

    def test_driver_manual_hours_are_scoped_to_work_date_and_active_account_link(self):
        order_id = self.add_order()
        previous_day = self.test_date - timedelta(days=1)
        with self.session() as db:
            driver = db.get(Conductor, self.driver_ids[0])
            driver.horas_conducidas_manual = 7
            driver.fecha_horas_conducidas_manual = previous_day
            driver.horas_conducidas_dia = 7
            db.query(CuentaConductor).filter(
                CuentaConductor.conductor_id == self.driver_ids[1]
            ).delete(synchronize_session=False)
            db.commit()

        response = self.client.get(
            "/api/v1/routes/assignment-options",
            params={
                "fecha": self.test_date.isoformat(),
                "pedido_ids": [order_id],
            },
        )
        self.assertEqual(response.status_code, 200, response.text)
        options = response.json()
        available_by_id = {
            driver["conductor_id"]: driver for driver in options["conductores"]
        }
        self.assertIn(self.driver_ids[0], available_by_id)
        self.assertEqual(
            available_by_id[self.driver_ids[0]]["horas_conducidas_manual"],
            0,
        )
        self.assertEqual(
            available_by_id[self.driver_ids[0]]["horas_conducidas_dia"],
            0,
        )
        self.assertNotIn(self.driver_ids[1], available_by_id)
        unavailable_by_id = {
            driver["conductor_id"]: driver
            for driver in options["conductores_no_disponibles"]
        }
        self.assertIn("cuenta activa de CONDUCTOR", unavailable_by_id[self.driver_ids[1]]["motivo"])

    def test_empty_same_day_assignment_is_reused_and_counts_toward_daily_limit(self):
        order_id = self.add_order(weight=20)
        placeholder_id = f"empty-route-{self.prefix}"
        with self.session() as db:
            driver = db.get(Conductor, self.driver_ids[0])
            driver.horas_conducidas_manual = 6
            driver.fecha_horas_conducidas_manual = self.test_date
            driver.horas_conducidas_dia = 6
            db.add(Ruta(
                ruta_id=placeholder_id,
                vehiculo_id=self.vehicle_ids[0],
                conductor_id=self.driver_ids[0],
                fecha=self.test_date,
                horas_conducidas_estimadas=0,
                estado="PLANIFICADA",
            ))
            db.commit()

        options = self.client.get(
            "/api/v1/routes/assignment-options",
            params={
                "fecha": self.test_date.isoformat(),
                "pedido_ids": [order_id],
            },
        )
        self.assertEqual(options.status_code, 200, options.text)
        self.assertIn(
            self.driver_ids[0],
            {driver["conductor_id"] for driver in options.json()["conductores"]},
        )
        self.assertIn(
            self.vehicle_ids[0],
            {vehicle["vehiculo_id"] for vehicle in options.json()["vehiculos"]},
        )

        assigned = self.create_assignment(order_ids=[order_id])
        self.assertEqual(assigned.status_code, 201, assigned.text)
        self.assertEqual(assigned.json()["ruta_id"], placeholder_id)
        self.assertEqual(
            [detail["pedido_id"] for detail in assigned.json()["detalles"]],
            [order_id],
        )
        with self.session() as db:
            self.assertEqual(
                db.query(Ruta).filter(Ruta.fecha == self.test_date).count(),
                1,
            )
            assigned_route = db.get(Ruta, placeholder_id)
            self.assertLessEqual(
                assigned_route.horas_conducidas_estimadas + 6,
                8,
            )
            self.assertAlmostEqual(
                db.get(Conductor, self.driver_ids[0]).horas_conducidas_dia,
                assigned_route.horas_conducidas_estimadas + 6,
            )
            self.assertEqual(
                db.get(Pedido, order_id).estado,
                "ASIGNADO",
            )

    def test_vehicle_assignment_can_change_release_and_conductor_only_sees_own_route(self):
        response = self.create_assignment()
        self.assertEqual(response.status_code, 201, response.text)
        route_id = response.json()["ruta_id"]

        changed = self.client.patch(
            f"/api/v1/routes/{route_id}/manual-assignment",
            json={
                "vehiculo_id": self.vehicle_ids[1],
                "conductor_id": self.driver_ids[1],
            },
        )
        self.assertEqual(changed.status_code, 200, changed.text)
        self.assertEqual(changed.json()["origen"], "MANUAL")
        self.assertEqual(changed.json()["vehiculo_id"], self.vehicle_ids[1])
        self.assertEqual(changed.json()["conductor_id"], self.driver_ids[1])

        for email, expected_update_status in (
            (self.admin_email, 200),
            (self.auditor_email, 403),
        ):
            self.authenticate(email)
            visible_routes = self.client.get(
                "/api/v1/routes/",
                params={"fecha": self.test_date.isoformat()},
            )
            self.assertEqual(visible_routes.status_code, 200, visible_routes.text)
            self.assertIn(
                route_id,
                {route["ruta_id"] for route in visible_routes.json()},
            )
            role_update = self.client.patch(
                f"/api/v1/routes/{route_id}/manual-assignment",
                json={
                    "vehiculo_id": self.vehicle_ids[1],
                    "conductor_id": self.driver_ids[1],
                },
            )
            self.assertEqual(
                role_update.status_code,
                expected_update_status,
                role_update.text,
            )

        self.authenticate(self.driver_emails[1])
        visible_routes = self.client.get(
            "/api/v1/routes/",
            params={"fecha": self.test_date.isoformat()},
        )
        self.assertEqual(visible_routes.status_code, 200, visible_routes.text)
        self.assertEqual([route["ruta_id"] for route in visible_routes.json()], [route_id])
        self.assertEqual(visible_routes.json()[0]["vehiculo"]["vehiculo_id"], self.vehicle_ids[1])

        self.authenticate(self.operator_email)
        released = self.client.post(f"/api/v1/routes/{route_id}/release")
        self.assertEqual(released.status_code, 200, released.text)
        self.assertEqual(released.json()["estado"], "CANCELADA")
        self.authenticate(self.driver_emails[1])
        self.assertEqual(
            self.client.get(
                "/api/v1/routes/",
                params={"fecha": self.test_date.isoformat()},
            ).json(),
            [],
        )

        with self.session() as db:
            self.assertIsNotNone(db.get(Ruta, route_id))

    def test_operator_changes_only_route_driver_and_auditor_sees_actor_and_history(self):
        order_id = self.add_order()
        created = self.create_assignment(order_ids=[order_id])
        self.assertEqual(created.status_code, 201, created.text)
        route_id = created.json()["ruta_id"]
        original_vehicle_id = created.json()["vehiculo_id"]
        original_detail_ids = [
            detail["pedido_id"] for detail in created.json()["detalles"]
        ]

        changed = self.client.patch(
            f"/api/v1/routes/{route_id}/manual-assignment",
            json={"conductor_id": self.driver_ids[1]},
        )
        self.assertEqual(changed.status_code, 200, changed.text)
        self.assertEqual(changed.json()["conductor_id"], self.driver_ids[1])
        self.assertEqual(changed.json()["vehiculo_id"], original_vehicle_id)
        self.assertEqual(
            [detail["pedido_id"] for detail in changed.json()["detalles"]],
            original_detail_ids,
        )

        self.authenticate(self.auditor_email)
        audit = self.client.get("/api/v1/audit/operations")
        self.assertEqual(audit.status_code, 200, audit.text)
        entry = next(
            record for record in audit.json()
            if record["accion"] == "CONDUCTOR_RUTA_CAMBIADO"
        )
        self.assertEqual(entry["entidad_id"], route_id)
        self.assertEqual(entry["usuario_id"], self.operator_id)
        self.assertEqual(
            entry["detalles"]["conductor_anterior_id"],
            self.driver_ids[0],
        )
        self.assertEqual(
            entry["detalles"]["conductor_nuevo_id"],
            self.driver_ids[1],
        )
        self.assertEqual(entry["detalles"]["vehiculo_id"], original_vehicle_id)
        self.assertIn("creado_en", entry)

        denied = self.client.patch(
            f"/api/v1/routes/{route_id}/manual-assignment",
            json={"conductor_id": self.driver_ids[0]},
        )
        self.assertEqual(denied.status_code, 403, denied.text)

    def test_order_delete_blocks_active_routes_and_soft_cancels_history(self):
        active_order_id = self.add_order()
        created = self.create_assignment(order_ids=[active_order_id])
        self.assertEqual(created.status_code, 201, created.text)
        route_id = created.json()["ruta_id"]

        blocked = self.client.request(
            "DELETE",
            f"/api/v1/orders/{active_order_id}",
            json={"motivo": "Prueba de bloqueo"},
        )
        self.assertEqual(blocked.status_code, 409, blocked.text)
        with self.session() as db:
            self.assertEqual(db.get(Pedido, active_order_id).estado, "ASIGNADO")

        self.authenticate(self.admin_email)
        with self.session() as db:
            db.get(Ruta, route_id).estado = "COMPLETADA"
            db.get(Pedido, active_order_id).estado = "ENTREGADO"
            db.commit()
        self.authenticate(self.operator_email)
        cancelled = self.client.request(
            "DELETE",
            f"/api/v1/orders/{active_order_id}",
            json={"motivo": "Anulación posterior a la entrega"},
        )
        self.assertEqual(cancelled.status_code, 200, cancelled.text)
        self.assertEqual(cancelled.json()["resultado"], "ANULADO")
        with self.session() as db:
            self.assertEqual(db.get(Pedido, active_order_id).estado, "CANCELADO")
            self.assertEqual(
                db.query(RutaDetalle)
                .filter(RutaDetalle.pedido_id == active_order_id)
                .count(),
                1,
            )
            audit = (
                db.query(RegistroAuditoria)
                .filter(
                    RegistroAuditoria.accion == "PEDIDO_ANULADO",
                    RegistroAuditoria.entidad_id == active_order_id,
                )
                .one()
            )
            self.assertEqual(audit.usuario_id, self.operator_id)
            self.assertIn("Anulación posterior", audit.motivo)

    def test_operator_can_delete_unassigned_pending_order_and_auditor_cannot(self):
        order_id = self.add_order()
        self.authenticate(self.auditor_email)
        denied = self.client.request(
            "DELETE",
            f"/api/v1/orders/{order_id}",
            json={"motivo": "No permitido"},
        )
        self.assertEqual(denied.status_code, 403, denied.text)
        with self.session() as db:
            self.assertIsNotNone(db.get(Pedido, order_id))

        self.authenticate(self.operator_email)
        deleted = self.client.request(
            "DELETE",
            f"/api/v1/orders/{order_id}",
            json={"motivo": "Pedido de prueba sin asignación"},
        )
        self.assertEqual(deleted.status_code, 200, deleted.text)
        self.assertEqual(deleted.json()["resultado"], "ELIMINADO")
        with self.session() as db:
            self.assertIsNone(db.get(Pedido, order_id))
            audit = (
                db.query(RegistroAuditoria)
                .filter(
                    RegistroAuditoria.accion == "PEDIDO_ELIMINADO",
                    RegistroAuditoria.entidad_id == order_id,
                )
                .one()
            )
            self.assertEqual(audit.usuario_id, self.operator_id)

    def test_only_admin_deactivates_driver_after_active_route_is_reassigned(self):
        route_id = f"deactivation-route-{self.prefix}"
        with self.session() as db:
            db.add(Ruta(
                ruta_id=route_id,
                vehiculo_id=self.vehicle_ids[0],
                conductor_id=self.driver_ids[0],
                fecha=self.test_date,
                estado="PLANIFICADA",
            ))
            db.commit()

        payload = {"motivo": "Fin de contrato"}
        operator_denied = self.client.patch(
            f"/api/v1/drivers/{self.driver_ids[0]}/deactivate",
            json=payload,
        )
        self.assertEqual(operator_denied.status_code, 403, operator_denied.text)
        self.authenticate(self.auditor_email)
        auditor_denied = self.client.patch(
            f"/api/v1/drivers/{self.driver_ids[0]}/deactivate",
            json=payload,
        )
        self.assertEqual(auditor_denied.status_code, 403, auditor_denied.text)

        self.authenticate(self.admin_email)
        blocked = self.client.patch(
            f"/api/v1/drivers/{self.driver_ids[0]}/deactivate",
            json=payload,
        )
        self.assertEqual(blocked.status_code, 409, blocked.text)
        with self.session() as db:
            self.assertEqual(db.get(Conductor, self.driver_ids[0]).estado, "DISPONIBLE")
            db.get(Ruta, route_id).estado = "CANCELADA"
            db.commit()

        deactivated = self.client.patch(
            f"/api/v1/drivers/{self.driver_ids[0]}/deactivate",
            json=payload,
        )
        self.assertEqual(deactivated.status_code, 200, deactivated.text)
        self.assertEqual(deactivated.json()["estado"], "INACTIVO")
        active_drivers = self.client.get("/api/v1/drivers/")
        self.assertEqual(active_drivers.status_code, 200, active_drivers.text)
        self.assertNotIn(
            self.driver_ids[0],
            {driver["conductor_id"] for driver in active_drivers.json()},
        )
        self.authenticate(self.admin_email)
        inactive_drivers = self.client.get(
            "/api/v1/drivers/",
            params={"estado": "INACTIVOS"},
        )
        self.assertEqual(inactive_drivers.status_code, 200, inactive_drivers.text)
        self.assertIn(
            self.driver_ids[0],
            {driver["conductor_id"] for driver in inactive_drivers.json()},
        )
        historical_routes = self.client.get(
            "/api/v1/routes/",
            params={"fecha": self.test_date.isoformat()},
        )
        self.assertEqual(historical_routes.status_code, 200, historical_routes.text)
        self.assertEqual(
            next(
                route for route in historical_routes.json()
                if route["ruta_id"] == route_id
            )["conductor"]["nombre"],
            "Conductor de prueba 1",
        )
        self.authenticate(self.operator_email)
        self.assertEqual(
            self.client.get(
                "/api/v1/drivers/",
                params={"estado": "INACTIVOS"},
            ).status_code,
            403,
        )
        order_id = self.add_order()
        options = self.client.get(
            "/api/v1/routes/assignment-options",
            params={
                "fecha": self.test_date.isoformat(),
                "pedido_ids": [order_id],
            },
        )
        self.assertEqual(options.status_code, 200, options.text)
        self.assertNotIn(
            self.driver_ids[0],
            {driver["conductor_id"] for driver in options.json()["conductores"]},
        )
        unavailable = {
            driver["conductor_id"]: driver
            for driver in options.json()["conductores_no_disponibles"]
        }
        self.assertIn("inactivo", unavailable[self.driver_ids[0]]["motivo"])

    def test_only_admin_can_restore_and_permanently_delete_driver_without_history(self):
        driver_id = self.driver_ids[0]
        with self.session() as db:
            db.get(Conductor, driver_id).estado = "INACTIVO"
            db.commit()

        payload = {"motivo": "Retiro administrativo definitivo"}
        for email in (
            self.operator_email,
            self.auditor_email,
            self.driver_emails[0],
            self.client_email,
        ):
            self.authenticate(email)
            restore_denied = self.client.patch(
                f"/api/v1/drivers/{driver_id}/restore",
            )
            delete_denied = self.client.request(
                "DELETE",
                f"/api/v1/drivers/{driver_id}/permanent",
                json=payload,
            )
            self.assertEqual(restore_denied.status_code, 403, restore_denied.text)
            self.assertEqual(delete_denied.status_code, 403, delete_denied.text)

        self.authenticate(self.admin_email)
        restored = self.client.patch(f"/api/v1/drivers/{driver_id}/restore")
        self.assertEqual(restored.status_code, 200, restored.text)
        self.assertEqual(restored.json()["estado"], "DISPONIBLE")
        order_id = self.add_order()
        options = self.client.get(
            "/api/v1/routes/assignment-options",
            params={
                "fecha": self.test_date.isoformat(),
                "pedido_ids": [order_id],
            },
        )
        self.assertEqual(options.status_code, 200, options.text)
        self.assertIn(
            driver_id,
            {driver["conductor_id"] for driver in options.json()["conductores"]},
        )

        deactivated = self.client.patch(
            f"/api/v1/drivers/{driver_id}/deactivate",
            json={"motivo": "Conductor archivado para prueba"},
        )
        self.assertEqual(deactivated.status_code, 200, deactivated.text)
        deleted = self.client.request(
            "DELETE",
            f"/api/v1/drivers/{driver_id}/permanent",
            json=payload,
        )
        self.assertEqual(deleted.status_code, 200, deleted.text)
        self.assertEqual(deleted.json()["estado"], "ELIMINADO")

        with self.session() as db:
            self.assertIsNone(db.get(Conductor, driver_id))
            self.assertIsNone(db.get(CuentaConductor, f"cu1-{self.prefix}"))
            self.assertIsNotNone(db.get(Usuario, f"cu1-{self.prefix}"))
            audits = (
                db.query(RegistroAuditoria)
                .filter(RegistroAuditoria.entidad_id == driver_id)
                .all()
            )
            actions = {entry.accion for entry in audits}
            self.assertIn("CONDUCTOR_RESTAURADO", actions)
            self.assertIn("CONDUCTOR_DADO_DE_BAJA", actions)
            self.assertIn("CONDUCTOR_ELIMINADO_PERMANENTEMENTE", actions)
            deletion_audit = next(
                entry for entry in audits
                if entry.accion == "CONDUCTOR_ELIMINADO_PERMANENTEMENTE"
            )
            self.assertEqual(deletion_audit.usuario_id, self.admin_id)
            self.assertEqual(deletion_audit.motivo, payload["motivo"])
            self.assertEqual(
                json.loads(deletion_audit.detalles_json)["conductor_nombre"],
                "Conductor de prueba 1",
            )
            self.assertIsNotNone(deletion_audit.creado_en)

    def test_permanent_driver_delete_is_blocked_by_route_or_hours_history(self):
        driver_with_route = self.driver_ids[0]
        route_id = f"history-route-{self.prefix}"
        with self.session() as db:
            db.add(Ruta(
                ruta_id=route_id,
                vehiculo_id=self.vehicle_ids[0],
                conductor_id=driver_with_route,
                fecha=self.test_date,
                estado="COMPLETADA",
            ))
            db.get(Conductor, driver_with_route).estado = "INACTIVO"
            db.commit()

        self.authenticate(self.admin_email)
        route_blocked = self.client.request(
            "DELETE",
            f"/api/v1/drivers/{driver_with_route}/permanent",
            json={"motivo": "Prueba de bloqueo por historial"},
        )
        self.assertEqual(route_blocked.status_code, 409, route_blocked.text)
        self.assertIn("rutas o asignaciones históricas", route_blocked.text)
        with self.session() as db:
            self.assertIsNotNone(db.get(Conductor, driver_with_route))
            self.assertIsNotNone(db.get(Ruta, route_id))

        driver_with_hours = self.driver_ids[1]
        self.authenticate(self.admin_email)
        hours_update = self.client.patch(
            f"/api/v1/drivers/{driver_with_hours}/hours",
            json={"horas_conducidas_manual": 1},
        )
        self.assertEqual(hours_update.status_code, 200, hours_update.text)
        deactivated = self.client.patch(
            f"/api/v1/drivers/{driver_with_hours}/deactivate",
            json={"motivo": "Prueba con historial de jornada"},
        )
        self.assertEqual(deactivated.status_code, 200, deactivated.text)
        hours_blocked = self.client.request(
            "DELETE",
            f"/api/v1/drivers/{driver_with_hours}/permanent",
            json={"motivo": "Prueba de bloqueo por jornada"},
        )
        self.assertEqual(hours_blocked.status_code, 409, hours_blocked.text)
        self.assertIn("registros históricos de jornada", hours_blocked.text)
        with self.session() as db:
            self.assertIsNotNone(db.get(Conductor, driver_with_hours))
            self.assertEqual(
                db.query(HistorialHorasConductor)
                .filter(
                    HistorialHorasConductor.conductor_id == driver_with_hours,
                )
                .count(),
                1,
            )

    def test_optimizer_preserves_manual_route_and_only_assigns_pending_orders(self):
        manual_order_id = self.add_order()
        pending_order_id = self.add_order(lat=-12.067)
        manual_response = self.create_assignment(order_ids=[manual_order_id])
        self.assertEqual(manual_response.status_code, 201, manual_response.text)
        manual_route_id = manual_response.json()["ruta_id"]

        generated = self.client.post(
            "/api/v1/routes/generate",
            json={"fecha": self.test_date.isoformat()},
        )
        self.assertEqual(generated.status_code, 200, generated.text)
        self.assertTrue(generated.json())
        self.assertTrue(all(route["origen"] == "OPTIMIZADA" for route in generated.json()))
        generated_order_ids = {
            detail["pedido_id"]
            for route in generated.json()
            for detail in route["detalles"]
        }
        self.assertEqual(generated_order_ids, {pending_order_id})

        manual_route = self.client.get(f"/api/v1/routes/{manual_route_id}")
        self.assertEqual(manual_route.status_code, 200, manual_route.text)
        self.assertEqual(manual_route.json()["origen"], "MANUAL")
        self.assertEqual(
            [detail["pedido_id"] for detail in manual_route.json()["detalles"]],
            [manual_order_id],
        )

    def test_incompatible_window_is_rejected_before_commit(self):
        order_id = self.add_order(
            start=time(8),
            end=time(8, 1),
            lat=-12.2,
        )
        response = self.create_assignment(order_ids=[order_id])
        self.assertEqual(response.status_code, 422, response.text)
        with self.session() as db:
            self.assertEqual(db.get(Pedido, order_id).estado, "PENDIENTE")
            self.assertEqual(
                db.query(Ruta).filter(Ruta.fecha == self.test_date).count(),
                0,
            )


if __name__ == "__main__":
    unittest.main()
