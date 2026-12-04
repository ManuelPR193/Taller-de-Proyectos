"""Functional audit. Failing assertions document real unmet requirements.

Run from backend: .venv\\Scripts\\python.exe -m unittest discover -s tests -p test_validation_audit.py -v
Requires httpx. Uses a temporary SQLite database, never the running app database.
"""
import os
import secrets
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, time
from io import BytesIO
from itertools import permutations
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
_temp = tempfile.TemporaryDirectory(prefix="ecologistica-audit-")
os.environ["DATABASE_URL"] = "sqlite:///" + str(Path(_temp.name) / "audit.db").replace("\\", "/")

from fastapi.testclient import TestClient
from app.main import app
from app.db.session import Base, get_db
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Build an isolated engine even if another test already imported app settings.
engine = create_engine(os.environ['DATABASE_URL'], connect_args={'check_same_thread': False})
SessionLocal = sessionmaker(bind=engine)

def audit_db():
    with SessionLocal() as db:
        yield db

app.dependency_overrides[get_db] = audit_db
from app.models.domain import (Cliente, Conductor, CuentaCliente, CuentaConductor,
                               Pedido, Ruta, RutaBase, RutaDetalle, TraficoTramo,
                               Usuario, Vehiculo)
from app.core.security import get_password_hash, failed_login_tracker
from app.services.vrptw_solver import VRPTWSolver, haversine_distance
from app.db.spatial import install_spatial_index

BASE = datetime.combine(datetime.now().date(), time(8))
TEST_PASSWORD = secrets.token_urlsafe(24)


class DeterministicNetwork:
    """Offline distance provider for unit/API tests.

    Road graph download and Dijkstra behavior have their own focused tests.
    The functional suite must never depend on Overpass availability.
    """

    def matrix(self, points):
        return [
            [0 if a == b else max(1, int(round(haversine_distance(*a, *b) * 1250)))
             for b in points]
            for a in points
        ]

    def route(self, points):
        matrix = self.matrix(points)
        distance = sum(matrix[index][index + 1] for index in range(len(points) - 1))
        coordinates = [[lng, lat] for lat, lng in points]
        return {"code": "Ok", "algorithm": "deterministic-test", "routes": [{
            "distance": distance,
            "segments": [],
            "geometry": {"type": "LineString", "coordinates": coordinates},
        }]}


TEST_NETWORK = DeterministicNetwork()


def tearDownModule():
    # Release pooled SQLite handles before deleting the temporary DB on Windows.
    app.dependency_overrides.pop(get_db, None)
    engine.dispose()
    from app.db.session import engine as application_engine
    application_engine.dispose()
    _temp.cleanup()


def vehicle(**changes):
    return dict(id="v1", placa="TEST-1", capacidad_kg=100, consumo_km_l=10,
                factor_emision_co2=0.2, anio=2025, **changes)


def order(identifier="o1", **changes):
    value = dict(id=identifier, lat=-12.0656, lng=-75.2048, peso_kg=10,
                 prioridad="ESTANDAR", inicio=BASE, fin=BASE + timedelta(hours=8))
    value.update(changes)
    return value


class SolverAudit(unittest.TestCase):
    def solve(self, orders, vehicles=None, hours=0):
        return VRPTWSolver(road_network=TEST_NETWORK).solve(
            vehicles or [vehicle()],
            [dict(id="d1", nombre="Test", horas_conducidas=hours)], orders)

    def test_normal_assignment(self):
        result = self.solve([order()])
        self.assertEqual(result["unassigned_orders"], [])
        self.assertEqual(len(result["routes"][0]["stops"]), 1)

    def test_overweight_rejected(self):
        result = self.solve([order(peso_kg=101)])
        self.assertEqual(result["unassigned_orders"], ["o1"])

    def test_fractional_weight_capacity(self):
        result = self.solve([order("a", peso_kg=50.9), order("b", peso_kg=50.9)])
        self.assertLessEqual(sum(50.9 * len(r["stops"]) for r in result["routes"]), 100,
                             "A 100 kg vehicle must not carry 101.8 kg")

    def test_exhausted_driver_rejected(self):
        self.assertEqual(self.solve([order()], hours=8)["routes"], [],
                         "Driver with 8 hours already driven must not receive another route")

    def test_expired_window_rejected(self):
        result = self.solve([order(inicio=BASE-timedelta(hours=2), fin=BASE-timedelta(hours=1))])
        self.assertEqual(result["routes"], [], "07:00 deadline must not become an 08:00+ delivery")

    def test_tight_window_not_extended(self):
        end = BASE + timedelta(minutes=1)
        result = self.solve([order(lat=-12.07, fin=end)])
        for route in result["routes"]:
            for stop in route["stops"]:
                self.assertLessEqual(stop["hora_estimada"], end)

    def test_future_window_does_not_crash(self):
        result = self.solve([order(inicio=BASE+timedelta(days=1), fin=BASE+timedelta(days=1, hours=4))])
        self.assertIn("routes", result)

    def test_best_vehicle_not_excluded_by_input_order(self):
        small = vehicle()
        small["capacidad_kg"] = 1
        large = vehicle()
        large["id"] = "v2"
        result = self.solve([order(peso_kg=50)], vehicles=[small, large])
        self.assertEqual(result["unassigned_orders"], [], "Second vehicle can serve the order with the one driver")

    def test_green_objective_selects_lower_emission_vehicle(self):
        clean, dirty = vehicle(), vehicle()
        clean.update(id="clean", factor_emision_co2=0.01, consumo_km_l=30)
        dirty.update(id="dirty", factor_emision_co2=2, consumo_km_l=2)
        results = []
        for fleet in ([clean, dirty], [dirty, clean]):
            result = VRPTWSolver(road_network=TEST_NETWORK).solve(
                fleet, [dict(id=f"d{i}", horas_conducidas=0) for i in range(2)],
                [order(lat=-12.07)])
            results.append(result["routes"][0]["vehiculo_id"])
        self.assertEqual(results, ["clean", "clean"], "Vehicle choice should account for CO2, not input order")

    def test_small_instance_matches_exhaustive_optimum(self):
        orders = [order(str(i), lat=lat, lng=lng) for i, (lat, lng) in enumerate([
            (-12.06, -75.21), (-12.07, -75.22), (-12.075, -75.205), (-12.05, -75.215)])]
        depot = (-12.0656, -75.2048)
        matrix = TEST_NETWORK.matrix([depot] + [(o['lat'], o['lng']) for o in orders])
        optimum = min(sum(matrix[a][b] for a, b in zip((0,) + p, p + (0,)))
                      for p in permutations(range(1, len(orders) + 1))) / 1000
        result = self.solve(orders)
        self.assertEqual(result["unassigned_orders"], [])
        route = result["routes"][0]
        self.assertAlmostEqual(route["distancia_total_km"], optimum, delta=0.02)
        self.assertAlmostEqual(route["co2_total_kg"], round(route["distancia_total_km"] * .2, 2))
        self.assertAlmostEqual(route["combustible_estimado_l"], round(route["distancia_total_km"] / 10, 2))
        print(f"\nExact 4-stop benchmark: optimum={optimum:.4f} km, solver={route['distancia_total_km']} km", flush=True)


class APIAudit(unittest.TestCase):
    def setUp(self):
        global engine
        self.database_temp = tempfile.TemporaryDirectory(
            prefix="ecologistica-audit-case-"
        )
        engine.dispose()
        database_url = "sqlite:///" + str(
            Path(self.database_temp.name) / "audit.db"
        ).replace("\\", "/")
        engine = create_engine(database_url, connect_args={"check_same_thread": False})
        SessionLocal.configure(bind=engine)
        self.network_patches = [
            patch('app.services.vrptw_solver.get_road_network', return_value=TEST_NETWORK),
            patch('app.api.endpoints.routes.get_road_network', return_value=TEST_NETWORK),
        ]
        for network_patch in self.network_patches:
            network_patch.start()
        Base.metadata.create_all(engine)
        install_spatial_index(engine)
        failed_login_tracker.clear()
        self.client = TestClient(app, raise_server_exceptions=False)
        with SessionLocal() as db:
            db.add_all([
                Cliente(cliente_id="c1", nombre_negocio="Test", distrito="Huancayo", latitud=-12.0656, longitud=-75.2048),
                Vehiculo(vehiculo_id="v1", placa="TEST-1", tipo="FURGON", capacidad_kg=100,
                         consumo_km_l=10, factor_emision_co2=.2, anio_fabricacion=2025),
                Conductor(conductor_id="d1", nombre="Test", dni="12345678", categoria_licencia="A2"),
                Usuario(usuario_id="u1", email="test@example.com", password_hash=get_password_hash(TEST_PASSWORD),
                        rol="ADMINISTRADOR", estado="ACTIVO")])
            db.commit()
        from app.core.security import create_access_token
        self.client.headers['Authorization'] = 'Bearer ' + create_access_token({'sub': 'test@example.com'})

    def tearDown(self):
        self.client.close()
        for network_patch in reversed(self.network_patches):
            network_patch.stop()
        engine.dispose()
        self.database_temp.cleanup()

    def add_order(self, identifier="o1", **changes):
        values = dict(pedido_id=identifier, cliente_id="c1", latitud=-12.0656, longitud=-75.2048,
                      peso_kg=10, volumen_m3=.1, prioridad="ESTANDAR", ventana_inicio=BASE,
                      ventana_fin=BASE+timedelta(hours=8), estado="PENDIENTE")
        values.update(changes)
        with SessionLocal() as db:
            db.add(Pedido(**values))
            db.commit()

    def link_driver_account(self, conductor_id, usuario_id, email):
        with SessionLocal() as db:
            db.add(Usuario(usuario_id=usuario_id, email=email,
                           password_hash=get_password_hash(TEST_PASSWORD),
                           rol="CONDUCTOR", estado="ACTIVO"))
            db.flush()
            db.add(CuentaConductor(usuario_id=usuario_id, conductor_id=conductor_id))
            db.commit()

    def add_route(self, delivered=False, route_date=None):
        self.add_order(estado="ENTREGADO" if delivered else "ASIGNADO", peso_kg=100)
        with SessionLocal() as db:
            db.add(Ruta(ruta_id="r1", vehiculo_id="v1", conductor_id="d1", fecha=route_date or BASE.date(),
                        estado="EN_PROGRESO" if delivered else "PLANIFICADA"))
            db.flush()
            db.add(RutaDetalle(ruta_detalle_id="s1", ruta_id="r1", pedido_id="o1", orden_visita=1,
                               latitud=-12.0656, longitud=-75.2048, hora_estimada=BASE+timedelta(minutes=5),
                               hora_real_entrega=BASE+timedelta(minutes=5) if delivered else None))
            db.commit()

    def add_shared_route_for_three_clients(self):
        with SessionLocal() as db:
            db.add_all([
                Cliente(cliente_id="c2", nombre_negocio="Bodega Cliente B",
                        distrito="Chilca", contacto="999000002",
                        direccion_referencia="Direccion privada B",
                        latitud=-12.08, longitud=-75.20),
                Cliente(cliente_id="c3", nombre_negocio="Bodega Cliente C",
                        distrito="El Tambo", contacto="999000003",
                        direccion_referencia="Direccion privada C",
                        latitud=-12.04, longitud=-75.21),
                Usuario(usuario_id="client-a", email="client-a@example.com",
                        password_hash=get_password_hash(TEST_PASSWORD),
                        rol="CLIENTE", estado="ACTIVO"),
                Usuario(usuario_id="driver-shared", email="driver-shared@example.com",
                        password_hash=get_password_hash(TEST_PASSWORD),
                        rol="CONDUCTOR", estado="ACTIVO"),
                Usuario(usuario_id="operator-shared", email="operator-shared@example.com",
                        password_hash=get_password_hash(TEST_PASSWORD),
                        rol="OPERADOR", estado="ACTIVO"),
                Usuario(usuario_id="auditor-shared", email="auditor-shared@example.com",
                        password_hash=get_password_hash(TEST_PASSWORD),
                        rol="AUDITOR", estado="ACTIVO"),
                Pedido(pedido_id="o1", cliente_id="c1", latitud=-12.0656,
                       longitud=-75.2048, punto_referencia="Direccion privada A",
                       peso_kg=1, volumen_m3=.1, ventana_inicio=BASE,
                       ventana_fin=BASE+timedelta(hours=1), estado="ASIGNADO"),
                Pedido(pedido_id="o2", cliente_id="c2", latitud=-12.08,
                       longitud=-75.20, punto_referencia="Direccion privada B",
                       peso_kg=2, volumen_m3=.1, ventana_inicio=BASE,
                       ventana_fin=BASE+timedelta(hours=1), estado="ASIGNADO"),
                Pedido(pedido_id="o3", cliente_id="c3", latitud=-12.04,
                       longitud=-75.21, punto_referencia="Direccion privada C",
                       peso_kg=3, volumen_m3=.1, ventana_inicio=BASE,
                       ventana_fin=BASE+timedelta(hours=1), estado="ASIGNADO"),
            ])
            db.flush()
            db.add_all([
                CuentaCliente(usuario_id="client-a", cliente_id="c1"),
                CuentaConductor(usuario_id="driver-shared", conductor_id="d1"),
                Ruta(ruta_id="shared-route", vehiculo_id="v1", conductor_id="d1",
                     fecha=BASE.date(), distancia_total_km=12,
                     co2_total_kg=2.4, combustible_estimado_l=1.2,
                     estado="EN_PROGRESO"),
            ])
            db.flush()
            db.add_all([
                RutaDetalle(ruta_detalle_id=f"stop-{order_id}", ruta_id="shared-route",
                            pedido_id=order_id, orden_visita=index,
                            hora_estimada=BASE+timedelta(minutes=index * 10),
                            latitud=latitude, longitud=longitude)
                for index, (order_id, latitude, longitude) in enumerate([
                    ("o1", -12.0656, -75.2048),
                    ("o2", -12.08, -75.20),
                    ("o3", -12.04, -75.21),
                ], start=1)
            ])
            db.commit()

    def authenticate_as(self, email):
        from app.core.security import create_access_token
        self.client.headers["Authorization"] = (
            "Bearer " + create_access_token({"sub": email})
        )

    def test_read_endpoints(self):
        for path in ("/api/health", "/api/v1/vehicles/", "/api/v1/drivers/", "/api/v1/clients/",
                     "/api/v1/orders/", "/api/v1/routes/", "/api/v1/dashboard/metrics"):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 200)

    def test_login_and_lockout(self):
        path = "/api/v1/auth/login"
        self.assertEqual(self.client.post(path, json=dict(email="test@example.com", password=TEST_PASSWORD)).status_code, 200)
        for expected in (401, 401, 403):
            self.assertEqual(self.client.post(path, json=dict(email="test@example.com", password="bad")).status_code, expected)
        self.assertEqual(self.client.post(path, json=dict(email="test@example.com", password=TEST_PASSWORD)).status_code, 403)

    def test_inactive_user_cannot_login(self):
        with SessionLocal() as db:
            db.get(Usuario, "u1").estado = "INACTIVO"
            db.commit()
        response = self.client.post("/api/v1/auth/login", json=dict(email="test@example.com", password=TEST_PASSWORD))
        self.assertIn(response.status_code, (401, 403))

    def test_write_requires_authentication(self):
        self.client.headers.pop("Authorization")
        response = self.client.post("/api/v1/clients/", json=dict(nombre_negocio="Anonymous", distrito="Huancayo", latitud=-12.06, longitud=-75.2))
        self.assertIn(response.status_code, (401, 403))

    def test_invalid_token_rejected(self):
        self.client.headers['Authorization'] = 'Bearer invalid-token'
        response = self.client.post('/api/v1/clients/', json=dict(nombre_negocio='Test', distrito='Huancayo', latitud=-12.06, longitud=-75.2))
        self.assertEqual(response.status_code, 401)

    def test_client_cannot_write_administrative_data(self):
        with SessionLocal() as db:
            db.get(Usuario, 'u1').rol = 'CLIENTE'
            db.commit()
        response = self.client.post('/api/v1/vehicles/', json=dict(
            placa='ABC-123', tipo='FURGON', capacidad_kg=100,
            consumo_km_l=10, factor_emision_co2=.2, anio_fabricacion=2025))
        self.assertEqual(response.status_code, 403)

    def test_reads_require_authentication(self):
        self.client.headers.pop('Authorization')
        for path in ('/api/v1/vehicles/', '/api/v1/dashboard/metrics',
                     '/api/v1/drivers/', '/api/v1/clients/', '/api/v1/orders/',
                     '/api/v1/orders/viewport/ids?south=-12.1&north=-12&west=-75.3&east=-75',
                     '/api/v1/routes/', '/api/v1/reports/sostenibilidad/pdf',
                     '/api/v1/roads/path?coordinates=-75.2,-12.06;-75.21,-12.07'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get(path).status_code, 401)

    def test_reads_are_restricted_by_role(self):
        from app.core.security import create_access_token
        denied_by_role = {
            "CLIENTE": ("/api/v1/vehicles/", "/api/v1/drivers/"),
            "CONDUCTOR": ("/api/v1/vehicles/", "/api/v1/drivers/",
                          "/api/v1/clients/", "/api/v1/orders/"),
            "AUDITOR": ("/api/v1/vehicles/", "/api/v1/drivers/",
                        "/api/v1/clients/", "/api/v1/orders/"),
        }
        for role, denied_paths in denied_by_role.items():
            email = f"{role.lower()}-reader@example.com"
            with SessionLocal() as db:
                db.add(Usuario(usuario_id=f"{role}-reader", email=email,
                               password_hash=get_password_hash(TEST_PASSWORD),
                               rol=role, estado="ACTIVO"))
                db.commit()
            self.client.headers["Authorization"] = (
                "Bearer " + create_access_token({"sub": email})
            )
            for path in denied_paths:
                with self.subTest(role=role, path=path):
                    self.assertEqual(self.client.get(path).status_code, 403)

        self.assertEqual(self.client.get("/api/v1/dashboard/metrics").status_code, 200)

    def test_road_path_requires_operator_role_before_network_access(self):
        from app.core.security import create_access_token
        coordinates = "-75.2,-12.06;-75.21,-12.07"
        with patch("app.api.endpoints.roads.get_road_network") as network:
            network.return_value = TEST_NETWORK
            self.client.headers.pop("Authorization")
            self.assertEqual(
                self.client.get("/api/v1/roads/path", params={"coordinates": coordinates}).status_code,
                401,
            )

            with SessionLocal() as db:
                db.add(Usuario(usuario_id="driver-reader", email="driver-reader@example.com",
                               password_hash=get_password_hash(TEST_PASSWORD),
                               rol="CONDUCTOR", estado="ACTIVO"))
                db.commit()
            self.client.headers["Authorization"] = (
                "Bearer " + create_access_token({"sub": "driver-reader@example.com"})
            )
            self.assertEqual(
                self.client.get("/api/v1/roads/path", params={"coordinates": coordinates}).status_code,
                403,
            )
            network.assert_not_called()

            self.client.headers["Authorization"] = (
                "Bearer " + create_access_token({"sub": "test@example.com"})
            )
            response = self.client.get(
                "/api/v1/roads/path", params={"coordinates": coordinates}
            )
            self.assertEqual(response.status_code, 200, response.text)
            network.assert_called_once()

    def test_public_client_registration_and_login(self):
        self.client.headers.pop('Authorization')
        response = self.client.post('/api/v1/auth/register', json=dict(email='new@example.com', password=TEST_PASSWORD, rol='CLIENTE'))
        self.assertEqual(response.status_code, 200, response.text)
        response = self.client.post('/api/v1/auth/login', json=dict(email='new@example.com', password=TEST_PASSWORD))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['rol'], 'CLIENTE')

    def test_client_profile_orders_and_routes_are_isolated(self):
        self.add_route()
        with SessionLocal() as db:
            user = Usuario(usuario_id='client-user', email='client@example.com',
                           password_hash=get_password_hash(TEST_PASSWORD), rol='CLIENTE', estado='ACTIVO')
            other = Cliente(cliente_id='c2', nombre_negocio='Otro', distrito='Chilca',
                            latitud=-12.08, longitud=-75.20)
            db.add_all([user, other])
            db.flush()
            db.add(CuentaCliente(usuario_id=user.usuario_id, cliente_id='c1'))
            db.add(Pedido(pedido_id='other-order', cliente_id='c2', latitud=-12.08,
                          longitud=-75.20, peso_kg=1, volumen_m3=.1,
                          ventana_inicio=BASE, ventana_fin=BASE+timedelta(hours=1),
                          estado='PENDIENTE'))
            db.commit()
        from app.core.security import create_access_token
        self.client.headers['Authorization'] = 'Bearer ' + create_access_token({'sub': 'client@example.com'})
        self.assertEqual([c['cliente_id'] for c in self.client.get('/api/v1/clients/').json()], ['c1'])
        self.assertEqual([o['pedido_id'] for o in self.client.get('/api/v1/orders/').json()], ['o1'])
        self.assertEqual([r['ruta_id'] for r in self.client.get('/api/v1/routes/').json()], ['r1'])
        viewport = self.client.get('/api/v1/orders/viewport/ids', params=dict(
            south=-12.07, north=-12.05, west=-75.3, east=-75.1))
        self.assertEqual(viewport.status_code, 200)
        self.assertEqual(viewport.json(), ['o1'])

    def test_client_route_response_only_contains_own_stop(self):
        self.add_shared_route_for_three_clients()
        self.authenticate_as("client-a@example.com")

        for path in ("/api/v1/routes/", "/api/v1/routes/shared-route"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200, response.text)
                routes = response.json() if path.endswith("/") else [response.json()]
                self.assertEqual(len(routes), 1)
                route = routes[0]
                self.assertEqual(
                    [detail["pedido_id"] for detail in route["detalles"]],
                    ["o1"],
                )
                self.assertNotIn("distancia_total_km", route)
                self.assertIsNone(route["vehiculo"])
                self.assertIsNone(route["conductor"])
                response_text = response.text
                for private_value in (
                    "o2", "o3", "Bodega Cliente B", "Bodega Cliente C",
                    "Direccion privada B", "Direccion privada C",
                    "999000002", "999000003",
                ):
                    self.assertNotIn(private_value, response_text)

    def test_admin_and_operator_keep_global_route_details(self):
        self.add_shared_route_for_three_clients()
        for email in ("test@example.com", "operator-shared@example.com"):
            with self.subTest(email=email):
                self.authenticate_as(email)
                for path in ("/api/v1/routes/", "/api/v1/routes/shared-route"):
                    response = self.client.get(path)
                    self.assertEqual(response.status_code, 200, response.text)
                    routes = response.json() if path.endswith("/") else [response.json()]
                    route = routes[0]
                    self.assertEqual(
                        {detail["pedido_id"] for detail in route["detalles"]},
                        {"o1", "o2", "o3"},
                    )
                    self.assertEqual(route["vehiculo"]["placa"], "TEST-1")
                    self.assertEqual(route["conductor"]["nombre"], "Test")
                    self.assertIn("Bodega Cliente B", response.text)

    def test_conductor_keeps_all_stops_on_assigned_route(self):
        self.add_shared_route_for_three_clients()
        self.authenticate_as("driver-shared@example.com")

        for path in ("/api/v1/routes/", "/api/v1/routes/shared-route"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, response.text)
            routes = response.json() if path.endswith("/") else [response.json()]
            self.assertEqual(
                {detail["pedido_id"] for detail in routes[0]["detalles"]},
                {"o1", "o2", "o3"},
            )
        self.assertEqual(self.client.get("/api/v1/routes/r1").status_code, 404)

    def test_auditor_route_response_excludes_personal_and_location_data(self):
        self.add_shared_route_for_three_clients()
        private_values = (
            "DNI_PRIVADO_987654321",
            "NOMBRE_PRIVADO_CLIENTE_B_987654321",
            "TELEFONO_PRIVADO_987654321",
            "DIRECCION_PRIVADA_CLIENTE_B_987654321",
            "UBICACION_PRIVADA_PEDIDO_B_987654321",
        )
        with SessionLocal() as db:
            db.get(Conductor, "d1").dni = private_values[0]
            client = db.get(Cliente, "c2")
            client.nombre_negocio = private_values[1]
            client.contacto = private_values[2]
            client.direccion_referencia = private_values[3]
            db.get(Pedido, "o2").punto_referencia = private_values[4]
            db.commit()

        self.authenticate_as("auditor-shared@example.com")

        for path in ("/api/v1/routes/", "/api/v1/routes/shared-route"):
            response = self.client.get(path)
            self.assertEqual(response.status_code, 200, response.text)
            routes = response.json() if path.endswith("/") else [response.json()]
            self.assertEqual(len(routes), 1)
            route = routes[0]
            self.assertEqual(
                set(route),
                {
                    "ruta_id",
                    "fecha",
                    "distancia_total_km",
                    "co2_total_kg",
                    "combustible_estimado_l",
                    "estado",
                },
            )
            self.assertEqual(route["ruta_id"], "shared-route")
            self.assertEqual(route["distancia_total_km"], 12)
            self.assertEqual(route["co2_total_kg"], 2.4)
            self.assertEqual(route["combustible_estimado_l"], 1.2)
            self.assertEqual(route["estado"], "EN_PROGRESO")
            self.assertEqual(route["fecha"], BASE.date().isoformat())
            private_fields = {
                "detalles", "pedido_id", "vehiculo", "conductor",
                "vehiculo_id", "conductor_id", "latitud", "longitud",
                "latitud_entrega", "longitud_entrega", "pedido", "cliente",
                "cliente_id", "contacto", "direccion_referencia",
                "punto_referencia", "nombre", "nombre_negocio", "dni",
                "email", "telefono",
            }
            self.assertTrue(private_fields.isdisjoint(route))
            private_coordinates = {
                -12.0656, -75.2048, -12.08, -75.20, -12.04, -75.21,
            }
            self.assertTrue(private_coordinates.isdisjoint(route.values()))
            for private_value in private_values:
                self.assertNotIn(private_value, response.text)

    def test_new_client_can_create_one_profile_and_own_order(self):
        with SessionLocal() as db:
            db.add(Usuario(usuario_id='new-client', email='new-client@example.com',
                           password_hash=get_password_hash(TEST_PASSWORD), rol='CLIENTE', estado='ACTIVO'))
            db.commit()
        from app.core.security import create_access_token
        self.client.headers['Authorization'] = 'Bearer ' + create_access_token({'sub': 'new-client@example.com'})
        profile = self.client.post('/api/v1/clients/', json=dict(
            nombre_negocio='Mi bodega', distrito='Huancayo', latitud=-12.06, longitud=-75.20))
        self.assertEqual(profile.status_code, 200, profile.text)
        self.assertEqual(self.client.post('/api/v1/clients/', json=dict(
            nombre_negocio='Duplicada', distrito='Huancayo', latitud=-12.06, longitud=-75.20)).status_code, 409)
        payload = dict(cliente_id=profile.json()['cliente_id'], latitud=-12.06, longitud=-75.20,
                       peso_kg=2, volumen_m3=.1, ventana_inicio=BASE.isoformat(),
                       ventana_fin=(BASE+timedelta(hours=1)).isoformat())
        self.assertEqual(self.client.post('/api/v1/orders/', json=payload).status_code, 200)

    def test_registration_cannot_self_grant_admin(self):
        response = self.client.post("/api/v1/auth/register", json=dict(email="new@example.com", password=TEST_PASSWORD, rol="ADMINISTRADOR"))
        self.assertIn(response.status_code, (400, 401, 403, 422))

    def test_crud_normal_and_invalid_window(self):
        response = self.client.post("/api/v1/clients/", json=dict(nombre_negocio="New", distrito="Huancayo", latitud=-12.06, longitud=-75.2))
        self.assertEqual(response.status_code, 200)
        payload = dict(cliente_id=response.json()["cliente_id"], latitud=-12.06, longitud=-75.2,
                       peso_kg=10, volumen_m3=.1, ventana_inicio=BASE.isoformat(), ventana_fin=(BASE+timedelta(hours=2)).isoformat())
        self.assertEqual(self.client.post("/api/v1/orders/", json=payload).status_code, 200)
        payload["ventana_fin"] = payload["ventana_inicio"]
        self.assertEqual(self.client.post("/api/v1/orders/", json=payload).status_code, 400)

    def test_vehicle_create_update_and_future_year(self):
        payload = dict(placa='ABC-123', tipo='FURGON', capacidad_kg=100,
                       consumo_km_l=10, factor_emision_co2=.2,
                       anio_fabricacion=datetime.now().year)
        created = self.client.post('/api/v1/vehicles/', json=payload)
        self.assertEqual(created.status_code, 200, created.text)
        payload['consumo_km_l'] = 12
        updated = self.client.post('/api/v1/vehicles/', json=payload)
        self.assertEqual(updated.status_code, 200, updated.text)
        self.assertEqual(updated.json()['vehiculo_id'], created.json()['vehiculo_id'])
        self.assertEqual(updated.json()['consumo_km_l'], 12)
        payload['placa'] = 'FUT-001'
        payload['anio_fabricacion'] = datetime.now().year + 1
        self.assertEqual(self.client.post('/api/v1/vehicles/', json=payload).status_code, 400)

    def test_driver_dni_is_aes_encrypted_at_rest(self):
        payload = dict(nombre='Conductor seguro', dni='11223344', categoria_licencia='A2',
                       anios_experiencia=2, horas_conducidas_dia=1)
        response = self.client.post('/api/v1/drivers/', json=payload)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertNotIn('dni', response.json())
        listed = self.client.get('/api/v1/drivers/')
        self.assertEqual(listed.status_code, 200)
        self.assertTrue(listed.json())
        self.assertTrue(all('dni' not in driver for driver in listed.json()))
        with engine.connect() as connection:
            stored = connection.exec_driver_sql(
                "SELECT dni FROM conductores WHERE conductor_id=?", (response.json()['conductor_id'],)).scalar_one()
        self.assertTrue(stored.startswith('enc:v1:'), stored)
        self.assertNotIn('11223344', stored)
        payload['nombre'] = 'Duplicado'
        self.assertEqual(self.client.post('/api/v1/drivers/', json=payload).status_code, 400)

    def test_negative_order_weight_rejected(self):
        response = self.client.post("/api/v1/orders/", json=dict(cliente_id="c1", latitud=-12.06, longitud=-75.2,
             peso_kg=-10, volumen_m3=-1, ventana_inicio=BASE.isoformat(), ventana_fin=(BASE+timedelta(hours=2)).isoformat()))
        self.assertIn(response.status_code, (400, 422))

    def test_actual_pdf_endpoint(self):
        response = self.client.get("/api/v1/reports/sustainability/pdf")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.content.startswith(b"%PDF"))

    def test_frontend_pdf_url_returns_pdf(self):
        response = self.client.get("/api/v1/reports/sostenibilidad/pdf")
        self.assertTrue(response.content.startswith(b"%PDF"), f"Frontend download returned {response.status_code}: {response.text[:80]}")

    def test_generate_and_deliver(self):
        self.add_order()
        self.link_driver_account("d1", "generation-driver", "generation-driver@example.com")
        response = self.client.post("/api/v1/routes/generate", json={})
        self.assertEqual(response.status_code, 200, response.text)
        routes = response.json()
        self.assertEqual(len(routes), 1)
        detail = routes[0]["detalles"][0]
        response = self.client.post("/api/v1/routes/deliver-confirm", json=dict(ruta_detalle_id=detail["ruta_detalle_id"], latitud=-12.0656, longitud=-75.2048))
        self.assertEqual(response.status_code, 200)
        delivered_route = self.client.get("/api/v1/routes/" + routes[0]["ruta_id"]).json()
        self.assertEqual(delivered_route["estado"], "COMPLETADA")
        confirmed_stop = delivered_route["detalles"][0]
        self.assertIsNotNone(confirmed_stop["hora_real_entrega"])
        self.assertEqual(confirmed_stop["latitud_entrega"], -12.0656)
        self.assertEqual(confirmed_stop["longitud_entrega"], -75.2048)
        self.assertEqual(confirmed_stop["pedido"]["estado"], "ENTREGADO")

    def test_route_missing_resources_return_404(self):
        responses = [
            self.client.get("/api/v1/routes/missing"),
            self.client.post("/api/v1/routes/deliver-confirm", json=dict(
                ruta_detalle_id="missing", latitud=-12.06, longitud=-75.2)),
            self.client.post("/api/v1/routes/reoptimize-express", json=dict(pedido_id="missing")),
        ]
        for response in responses:
            self.assertEqual(response.status_code, 404, response.text)

    def test_route_date_filter(self):
        self.add_route()
        response = self.client.get("/api/v1/routes/", params=dict(fecha=BASE.date().isoformat()))
        self.assertEqual(response.status_code, 200)
        self.assertEqual([r["ruta_id"] for r in response.json()], ["r1"])
        response = self.client.get("/api/v1/routes/", params=dict(
            fecha=(BASE + timedelta(days=1)).date().isoformat()))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), [])

    def test_conductor_only_receives_linked_routes(self):
        self.add_route()
        with SessionLocal() as db:
            db.add_all([
                Usuario(usuario_id='driver-user', email='driver@example.com',
                        password_hash=get_password_hash(TEST_PASSWORD), rol='CONDUCTOR', estado='ACTIVO'),
                Vehiculo(vehiculo_id='v2', placa='TEST-2', tipo='FURGON', capacidad_kg=100,
                         consumo_km_l=10, factor_emision_co2=.2, anio_fabricacion=2025),
                Conductor(conductor_id='d2', nombre='Otro', dni='87654321', categoria_licencia='A2'),
                Pedido(pedido_id='o2', cliente_id='c1', latitud=-12.06, longitud=-75.20,
                       peso_kg=1, volumen_m3=.1, ventana_inicio=BASE,
                       ventana_fin=BASE+timedelta(hours=1), estado='ASIGNADO')])
            db.flush()
            db.add_all([
                CuentaConductor(usuario_id='driver-user', conductor_id='d1'),
                Ruta(ruta_id='r2', vehiculo_id='v2', conductor_id='d2', fecha=BASE.date()),
                RutaDetalle(ruta_detalle_id='s2', ruta_id='r2', pedido_id='o2', orden_visita=1,
                            latitud=-12.06, longitud=-75.20, hora_estimada=BASE)])
            db.commit()
        from app.core.security import create_access_token
        self.client.headers['Authorization'] = 'Bearer ' + create_access_token({'sub': 'driver@example.com'})
        self.assertEqual([r['ruta_id'] for r in self.client.get('/api/v1/routes/').json()], ['r1'])
        self.assertEqual(self.client.get('/api/v1/routes/r2').status_code, 404)

    def test_traffic_defaults_updates_and_expiry(self):
        self.add_route()
        path = '/api/v1/routes/r1/traffic'
        value = self.client.get(path)
        self.assertEqual(value.status_code, 200, value.text)
        self.assertEqual([x['nivel'] for x in value.json()], ['SIN_DATOS', 'SIN_DATOS'])
        self.assertEqual(self.client.put(path + '/0', json=dict(nivel='ALTO', fuente='Operador')).status_code, 200)
        self.assertEqual(self.client.get(path).json()[0]['nivel'], 'ALTO')
        with SessionLocal() as db:
            db.get(TraficoTramo, ('r1', 0)).observado_en = datetime.utcnow()-timedelta(minutes=31)
            db.commit()
        self.assertEqual(self.client.get(path).json()[0]['nivel'], 'SIN_DATOS')

    def test_generate_without_orders(self):
        response = self.client.post("/api/v1/routes/generate", json={})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), [])
        with SessionLocal() as db:
            self.assertEqual(db.query(Ruta).count(), 0)

    def test_generate_without_available_vehicle_preserves_order(self):
        self.add_order()
        with SessionLocal() as db:
            db.get(Vehiculo, "v1").estado = "MANTENIMIENTO"
            db.commit()
        response = self.client.post("/api/v1/routes/generate", json={})
        self.assertEqual(response.status_code, 400, response.text)
        with SessionLocal() as db:
            self.assertEqual(db.get(Pedido, "o1").estado, "PENDIENTE")
            self.assertEqual(db.query(Ruta).count(), 0)

    def test_generate_preserves_routes_on_other_dates(self):
        yesterday = (BASE - timedelta(days=1)).date()
        self.add_route(route_date=yesterday)
        self.client.post("/api/v1/routes/generate", json=dict(fecha=BASE.date().isoformat()))
        with SessionLocal() as db:
            route = db.get(Ruta, "r1")
            self.assertIsNotNone(route, "Generating today must not delete yesterday's route")
            self.assertEqual(route.fecha, yesterday)
            self.assertEqual(db.get(Pedido, "o1").estado, "ASIGNADO")

    def test_express_without_routes_preserves_order(self):
        self.add_order(prioridad="ESTANDAR")
        response = self.client.post("/api/v1/routes/reoptimize-express", json=dict(pedido_id="o1"))
        self.assertEqual(response.status_code, 400, response.text)
        with SessionLocal() as db:
            self.assertEqual(db.get(Pedido, "o1").prioridad, "ESTANDAR")
            self.assertEqual(db.get(Pedido, "o1").estado, "PENDIENTE")

    def test_repeat_delivery_preserves_original_timestamp(self):
        self.add_route(delivered=True)
        original = BASE + timedelta(minutes=5)
        response = self.client.post("/api/v1/routes/deliver-confirm", json=dict(
            ruta_detalle_id="s1", latitud=-12.0656, longitud=-75.2048))
        self.assertIn(response.status_code, (200, 400, 409))
        with SessionLocal() as db:
            self.assertEqual(db.get(RutaDetalle, "s1").hora_real_entrega, original)

    def test_unknown_api_path_returns_404(self):
        response = self.client.get("/api/v1/nonexistent-audit-endpoint")
        self.assertEqual(response.status_code, 404, response.text)

    def test_generate_respects_requested_date(self):
        self.add_order()
        tomorrow = (BASE+timedelta(days=1)).date()
        response = self.client.post("/api/v1/routes/generate", json=dict(fecha=tomorrow.isoformat()))
        self.assertEqual(response.status_code, 200)
        for route in response.json():
            for stop in route["detalles"]:
                self.assertEqual(stop["hora_estimada"][:10], route["fecha"])

    def test_generate_does_not_reuse_busy_resources(self):
        self.add_route()
        self.add_order("o2")
        self.client.post("/api/v1/routes/generate", json={})
        routes = self.client.get("/api/v1/routes/").json()
        assignments = [(r["fecha"], r["vehiculo_id"], r["conductor_id"]) for r in routes]
        self.assertEqual(len(assignments), len(set(assignments)), "Same vehicle and driver assigned to multiple independent routes")

    def test_vehicle_breakdown_reassigns_unfinished_orders(self):
        self.link_driver_account("d1", "primary-driver", "primary-driver@example.com")
        self.add_route()
        with SessionLocal() as db:
            db.add(Vehiculo(vehiculo_id='v2', placa='BACKUP-2', tipo='FURGON', capacidad_kg=200,
                            consumo_km_l=10, factor_emision_co2=.2, anio_fabricacion=2025))
            db.add(Conductor(conductor_id='d-backup', nombre='Backup', dni='22334455',
                             categoria_licencia='A2'))
            db.add(Usuario(usuario_id='backup-driver', email='backup-driver@example.com',
                           password_hash=get_password_hash(TEST_PASSWORD), rol='CONDUCTOR',
                           estado='ACTIVO'))
            db.flush()
            db.add(CuentaConductor(usuario_id='backup-driver', conductor_id='d-backup'))
            db.commit()
        response = self.client.patch('/api/v1/vehicles/v1/status', json={'estado': 'MANTENIMIENTO'})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()['pedidos_afectados'], ['o1'])
        self.assertTrue(response.json()['rutas_reasignadas'], response.text)
        with SessionLocal() as db:
            self.assertEqual(db.get(Ruta, 'r1').estado, 'CANCELADA')
            reassigned = db.query(Ruta).filter(Ruta.ruta_id != 'r1').one()
            self.assertEqual(reassigned.vehiculo_id, 'v2')
            self.assertEqual(db.get(Pedido, 'o1').estado, 'ASIGNADO')

    def test_express_capacity_checked(self):
        self.add_route()
        self.add_order("express", peso_kg=1000, prioridad="EXPRESS")
        response = self.client.post("/api/v1/routes/reoptimize-express", json=dict(pedido_id="express"))
        self.assertEqual(response.status_code, 400, response.text)

    def test_express_not_inserted_before_delivered_stop(self):
        self.add_route(delivered=True)
        self.add_order("express", prioridad="EXPRESS")
        response = self.client.post("/api/v1/routes/reoptimize-express", json=dict(pedido_id="express"))
        self.assertEqual(response.status_code, 200)
        details = self.client.get("/api/v1/routes/r1").json()["detalles"]
        self.assertEqual(details[0]["pedido_id"], "o1", "Completed first stop must remain first")

    def test_express_cannot_duplicate_assigned_order(self):
        self.add_route()
        response = self.client.post("/api/v1/routes/reoptimize-express", json=dict(pedido_id="o1"))
        self.assertIn(response.status_code, (400, 409))

    def test_delivery_rejects_invalid_gps(self):
        self.add_route()
        response = self.client.post("/api/v1/routes/deliver-confirm", json=dict(ruta_detalle_id="s1", latitud=999, longitud=999))
        self.assertIn(response.status_code, (400, 422))

    def test_dashboard_late_delivery_not_counted_on_time(self):
        self.add_route(delivered=True)
        with SessionLocal() as db:
            db.get(RutaDetalle, "s1").hora_real_entrega = BASE+timedelta(hours=10)
            db.commit()
        value = self.client.get("/api/v1/dashboard/metrics").json()
        self.assertEqual(value["cumplimiento_ventanas_porcentaje"], 0)

    def test_dashboard_empty_has_no_measured_savings(self):
        value = self.client.get("/api/v1/dashboard/metrics").json()
        self.assertEqual(value["ahorro_vs_secuencial_porcentaje"], 0)

    def test_dashboard_period_and_partial_pdf(self):
        self.add_route(delivered=True)
        with SessionLocal() as db:
            route = db.get(Ruta, 'r1')
            route.distancia_total_km = 10
            route.co2_total_kg = 2
            route.combustible_estimado_l = 1
            db.add(RutaBase(ruta_id='r1', distancia_km=12, combustible_l=1.2))
            db.commit()
        start = (BASE.date()-timedelta(days=1)).isoformat()
        end = (BASE.date()+timedelta(days=1)).isoformat()
        params = dict(fecha_inicio=start, fecha_fin=end)
        value = self.client.get('/api/v1/dashboard/metrics', params=params).json()
        self.assertEqual(value['distancia_total_km'], 10)
        self.assertEqual(value['co2_total_kg'], 2)
        self.assertEqual(value['combustible_ahorrado_l'], .2)
        self.assertEqual(value['cumplimiento_ventanas_porcentaje'], 100)
        self.assertEqual(len(value['dias_sin_informacion']), 2)
        response = self.client.get('/api/v1/reports/sostenibilidad/pdf', params=params)
        self.assertEqual(response.status_code, 200)
        from pypdf import PdfReader
        pdf_text = '\n'.join(page.extract_text() or '' for page in PdfReader(BytesIO(response.content)).pages)
        self.assertIn('Días sin información', pdf_text)
        self.assertIn(start, pdf_text)

    def test_spatial_viewport_uses_rtree_and_stays_synchronized(self):
        self.add_order()
        response = self.client.get('/api/v1/orders/viewport/ids', params=dict(
            south=-12.07, north=-12.06, west=-75.21, east=-75.20))
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), ['o1'])
        with engine.connect() as connection:
            plan = ' '.join(str(row) for row in connection.exec_driver_sql(
                'EXPLAIN QUERY PLAN SELECT * FROM pedidos_geo WHERE min_lat<=-12.06 AND max_lat>=-12.07 '
                'AND min_lng<=-75.20 AND max_lng>=-75.21').all())
        self.assertIn('VIRTUAL TABLE INDEX', plan.upper())


if __name__ == "__main__":
    unittest.main(verbosity=2)
