import os
import unittest
from datetime import date, timedelta

os.environ["DATABASE_URL"] = "sqlite://"

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.core.security import create_access_token, get_password_hash
from app.db.session import Base, get_db
from app.main import app
from app.models.domain import CuentaConductor, Conductor, Ruta, Usuario, Vehiculo


class DriverHoursApiTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(bind=self.engine)
        self.admin_email = "admin-hours@example.invalid"
        self.operator_email = "operator-hours@example.invalid"
        self.driver_email = "driver-hours@example.invalid"
        with Session(self.engine) as db:
            db.add_all([
                Usuario(
                    usuario_id="admin-hours",
                    email=self.admin_email,
                    password_hash="test-only",
                    rol="ADMINISTRADOR",
                    nombre_completo="Administradora de prueba",
                    estado="ACTIVO",
                ),
                Usuario(
                    usuario_id="operator-hours",
                    email=self.operator_email,
                    password_hash=get_password_hash("test-only"),
                    rol="OPERADOR",
                    nombre_completo="Operador de prueba",
                    estado="ACTIVO",
                ),
                Usuario(
                    usuario_id="driver-user-hours",
                    email=self.driver_email,
                    password_hash="test-only",
                    rol="CONDUCTOR",
                    estado="ACTIVO",
                ),
                Vehiculo(
                    vehiculo_id="vehicle-hours",
                    placa="HRS-001",
                    tipo="FURGON",
                    capacidad_kg=100,
                    consumo_km_l=10,
                    factor_emision_co2=0.2,
                    anio_fabricacion=2025,
                    estado="DISPONIBLE",
                ),
                Conductor(
                    conductor_id="driver-hours",
                    nombre="David Guevara",
                    dni="12345678",
                    categoria_licencia="A2",
                    horas_conducidas_dia=8,
                    horas_conducidas_manual=8,
                    fecha_horas_conducidas_manual=date.today(),
                    estado="DISPONIBLE",
                ),
                Ruta(
                    ruta_id="route-hours",
                    vehiculo_id="vehicle-hours",
                    conductor_id="driver-hours",
                    fecha=date.today(),
                    horas_conducidas_estimadas=0,
                    estado="PLANIFICADA",
                ),
            ])
            db.add(CuentaConductor(
                usuario_id="driver-user-hours",
                conductor_id="driver-hours",
            ))
            db.commit()

        def isolated_db():
            with Session(self.engine) as db:
                yield db

        self.previous_override = app.dependency_overrides.get(get_db)
        app.dependency_overrides[get_db] = isolated_db
        self.client = TestClient(app, raise_server_exceptions=True)

    def tearDown(self):
        self.client.close()
        if self.previous_override is None:
            app.dependency_overrides.pop(get_db, None)
        else:
            app.dependency_overrides[get_db] = self.previous_override
        self.engine.dispose()

    def authenticate(self, email):
        self.client.headers["Authorization"] = (
            "Bearer " + create_access_token({"sub": email})
        )

    def test_admin_can_correct_manual_hours_and_audit_actor_and_time(self):
        self.authenticate(self.admin_email)
        response = self.client.patch(
            "/api/v1/drivers/driver-hours/hours",
            json={"horas_conducidas_manual": 2.5},
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["horas_conducidas_manual"], 2.5)
        self.assertEqual(response.json()["horas_conducidas_ruta"], 0)
        self.assertEqual(response.json()["horas_conducidas_dia"], 2.5)

        history = self.client.get("/api/v1/drivers/driver-hours/hours-audit")
        self.assertEqual(history.status_code, 200, history.text)
        self.assertEqual(len(history.json()), 1)
        self.assertEqual(history.json()[0]["modificado_por"], "admin-hours")
        self.assertEqual(
            history.json()[0]["nombre_modificador"],
            "Administradora de prueba",
        )
        self.assertEqual(history.json()[0]["horas_manuales_anteriores"], 8)
        self.assertEqual(history.json()[0]["horas_manuales_nuevas"], 2.5)
        self.assertTrue(history.json()[0]["modificado_en"])

        self.authenticate(self.operator_email)
        options = self.client.get(
            "/api/v1/routes/assignment-options",
            params={
                "fecha": date.today().isoformat(),
                "excluir_ruta_id": "route-hours",
            },
        )
        self.assertEqual(options.status_code, 200, options.text)
        available = {
            driver["conductor_id"]: driver
            for driver in options.json()["conductores"]
        }
        self.assertIn("driver-hours", available)
        self.assertEqual(available["driver-hours"]["horas_conducidas_dia"], 2.5)

    def test_hours_must_stay_within_zero_and_eight(self):
        self.authenticate(self.admin_email)
        for value in (-0.1, 8.1):
            response = self.client.patch(
                "/api/v1/drivers/driver-hours/hours",
                json={"horas_conducidas_manual": value},
            )
            self.assertEqual(response.status_code, 422, response.text)

        with Session(self.engine) as db:
            self.assertEqual(db.get(Conductor, "driver-hours").horas_conducidas_manual, 8)

    def test_operator_can_consult_but_cannot_edit_hours(self):
        login = self.client.post(
            "/api/v1/auth/login",
            json={
                "email": self.operator_email,
                "password": "test-only",
            },
        )
        self.assertEqual(login.status_code, 200, login.text)
        self.assertEqual(login.headers.get("content-type"), "application/json")
        self.assertEqual(login.json()["rol"], "OPERADOR")
        self.client.headers["Authorization"] = (
            "Bearer " + login.json()["access_token"]
        )
        response = self.client.get("/api/v1/drivers/")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()[0]["horas_conducidas_dia"], 8)
        self.assertEqual(response.json()[0]["horas_conducidas_manual"], 8)

        denied = self.client.patch(
            "/api/v1/drivers/driver-hours/hours",
            json={"horas_conducidas_manual": 0},
        )
        self.assertEqual(denied.status_code, 403, denied.text)

    def test_route_hours_are_added_once_and_limit_is_checked_before_update(self):
        with Session(self.engine) as db:
            driver = db.get(Conductor, "driver-hours")
            driver.horas_conducidas_manual = 6.5
            driver.horas_conducidas_dia = 6.5
            db.get(Ruta, "route-hours").horas_conducidas_estimadas = 1.5
            db.commit()

        self.authenticate(self.operator_email)
        response = self.client.get("/api/v1/drivers/")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()[0]["horas_conducidas_manual"], 6.5)
        self.assertEqual(response.json()[0]["horas_conducidas_ruta"], 1.5)
        self.assertEqual(response.json()[0]["horas_conducidas_dia"], 8)

        self.authenticate(self.admin_email)
        rejected = self.client.patch(
            "/api/v1/drivers/driver-hours/hours",
            json={"horas_conducidas_manual": 7},
        )
        self.assertEqual(rejected.status_code, 409, rejected.text)
        with Session(self.engine) as db:
            driver = db.get(Conductor, "driver-hours")
            self.assertEqual(driver.horas_conducidas_manual, 6.5)
            self.assertEqual(db.query(Ruta).one().horas_conducidas_estimadas, 1.5)
            db.get(Ruta, "route-hours").estado = "COMPLETADA"
            db.commit()

        self.authenticate(self.operator_email)
        completed_route_hours = self.client.get("/api/v1/drivers/")
        self.assertEqual(completed_route_hours.status_code, 200, completed_route_hours.text)
        self.assertEqual(completed_route_hours.json()[0]["horas_conducidas_dia"], 8)

        next_day_options = self.client.get(
            "/api/v1/routes/assignment-options",
            params={"fecha": (date.today() + timedelta(days=1)).isoformat()},
        )
        self.assertEqual(next_day_options.status_code, 200, next_day_options.text)
        next_day_driver = next(
            driver
            for driver in next_day_options.json()["conductores"]
            if driver["conductor_id"] == "driver-hours"
        )
        self.assertEqual(next_day_driver["horas_conducidas_manual"], 0)
        self.assertEqual(next_day_driver["horas_conducidas_ruta"], 0)
        self.assertEqual(next_day_driver["horas_conducidas_dia"], 0)


if __name__ == "__main__":
    unittest.main()
