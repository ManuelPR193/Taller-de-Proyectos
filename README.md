# 🌿 EcoLogística Huancayo 🚛

> **Optimizador de Rutas Sostenibles de Última Milla (VRPTW & Green VRP)** desarrollado para la empresa **"DistriRápido S.A.C."** como Proyecto Final de Asignatura (PFA).

[![CI - Lint, Static Analysis and Build](https://github.com/ManuelPR193/Taller-de-Proyectos/actions/workflows/ci.yml/badge.svg)](https://github.com/ManuelPR193/Taller-de-Proyectos/actions/workflows/ci.yml)
[![Tests - Unit, Integration and Playwright E2E](https://github.com/ManuelPR193/Taller-de-Proyectos/actions/workflows/tests.yml/badge.svg)](https://github.com/ManuelPR193/Taller-de-Proyectos/actions/workflows/tests.yml)
[![Deploy Production](https://github.com/ManuelPR193/Taller-de-Proyectos/actions/workflows/deploy-production.yml/badge.svg)](https://github.com/ManuelPR193/Taller-de-Proyectos/actions/workflows/deploy-production.yml)

---

## 📌 Información del Proyecto

- **Asignatura:** Taller de Proyectos
- **Docente:** Job Daniel Gamarra Moreno
- **Ubicación de Impacto:** Valle del Mantaro (Huancayo, El Tambo, Chilca, Pilcomayo)
- **Integrantes del Equipo:**
  - 👨‍💻 **Manuel Yeferson Parraga Recuay**
  - 👩‍💻 **Sheila Suarez Suarez**
  - 👨‍💻 **David André Guevara Moscoso**
  - 👨‍💻 **Jair Felix Romero**

---

## 🚀 Resumen Ejecutivo

**EcoLogística Huancayo** es una plataforma web para apoyar la planificación de entregas de última milla en el Valle del Mantaro. Combina optimización de rutas con ventanas de tiempo (**VRPTW**) y criterios ambientales (**Green VRP**). El dashboard calcula estimaciones de distancia, combustible y CO₂ a partir de rutas planificadas; el repositorio no acredita reducciones medidas en operación real.

---

## ✨ Características Principales

- 📊 **Dashboard de Sostenibilidad:** Métricas en tiempo real de emisiones de CO₂ (kg), ahorro de combustible (L), porcentaje de puntualidad y estimación de árboles equivalentes para compensación ambiental.
- ⚙️ **Motor de Optimización Inteligente (Google OR-Tools):** Asignación eficiente de pedidos con restricciones de capacidad vehicular (kg/m³), ventanas de tiempo de clientes y jornadas laborales máximas (RN-003).
- 📍 **Mapa Interactivo (Leaflet / OpenStreetMap):** Trazado dinámico de rutas de entrega, secuencia numerada de paradas y alertas geoespaciales para vías de alto riesgo.
- ⚡ **Re-optimización Dinámica (Pedidos Exprés):** Reorganización automática de rutas activas ante la llegada de pedidos urgentes sin alterar entregas ya completadas (RN-004).
- 📲 **Modo Conductor (PWA / Responsive):** Interfaz optimizada para móviles que permite a los repartidores visualizar su ruta, reportar entregas en tiempo real y registrar timestamp con geolocalización (RN-010).
- 📄 **Reportes Ejecutivos en PDF:** Generación e impresión automatizada de informes de huella de carbono y costos operativos mediante ReportLab (RF-006).

---

## 🛠️ Stack Tecnológico

| Capa | Tecnologías Utilizadas |
|---|---|
| **Backend API** | Python 3.12, FastAPI, Uvicorn, SQLAlchemy |
| **Frontend Web** | React 18, Vite, JavaScript (ES6+), Vanilla CSS3 |
| **Motor de Optimización** | Google OR-Tools (`pywrapcp`), Haversine Geo-distance |
| **Mapas y Geoespacial** | Leaflet.js, React-Leaflet, OpenStreetMap |
| **Generación de Reportes** | ReportLab (PDF Engine) |
| **Base de Datos** | SQLite + R*Tree (desarrollo) / PostgreSQL 16 con índice compuesto (staging preparado); PostGIS permanece como evolución proyectada |
| **Seguridad & Auth** | OAuth2 con Tokens JWT, Passlib (Bcrypt hashing) |

---

## 📁 Estructura del Proyecto

```text
Taller-de-Proyectos/
├── backend/                     # API RESTful en FastAPI
│   ├── app/
│   │   ├── api/endpoints/       # Rutas de la API (Auth, Vehículos, Pedidos, Rutas, etc.)
│   │   ├── core/                # Configuración global y seguridad JWT
│   │   ├── db/                  # Sesión de base de datos SQLAlchemy
│   │   ├── models/              # Modelos de entidad ORM (domain.py)
│   │   ├── schemas/             # Esquemas de validación Pydantic
│   │   └── services/            # Solver VRPTW (OR-Tools) y Generador PDF
│   ├── ecologistica.db          # Base de datos SQLite local
│   ├── requirements.txt         # Dependencias de Python
│   └── seed_data.py             # Script de datos semilla para pruebas
├── frontend/                    # Aplicación SPA en React + Vite
│   ├── src/
│   │   ├── components/          # Componentes reutilizables (Navegación, Mapas, Modales)
│   │   ├── context/             # Contexto global de Autenticación
│   │   ├── pages/               # Páginas principales (Dashboard, Rutas, Pedidos, etc.)
│   │   └── services/            # Clientes API HTTP (Axios/Fetch)
│   └── package.json             # Dependencias de Node.js
└── docs/                        # Artefactos y Documentación Formal PFA
    ├── 01 Inicio/               # Fichas de inicio, requisitos, C4 y arquitectura
    └── 02 Planificación/        # Metodología ágil, Jira, riesgos y presupuesto
```

---

## ⚡ Guía de Instalación y Ejecución

### Prerrequisitos
- **Python** 3.11+ instalado.
- **Node.js** 22.12+ y `npm` instalados (requerido por Vite 8).

### 1. Configuración del Backend (FastAPI)

```bash
# Navegar al directorio backend
cd backend

# Crear entorno virtual (opcional pero recomendado)
python -m venv venv
# En Windows (PowerShell):
.\venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt

# Poblar base de datos con datos semilla de prueba
python seed_data.py

# Iniciar servidor de desarrollo
uvicorn app.main:app --reload --port 8000
```
> La API estará disponible en `http://localhost:8000` y la documentación interactiva en `http://localhost:8000/docs`.

### 2. Configuración del Frontend (React + Vite)

```bash
# En una nueva terminal, navegar al directorio frontend
cd frontend

# Instalar dependencias de Node
npm install

# Iniciar servidor de desarrollo Vite
npm run dev
```
> La aplicación web estará disponible en `http://localhost:5173`.

---

## 📚 Documentación Formal del Proyecto

- [Resumen completo de la plataforma](docs/RESUMEN_PLATAFORMA.md)

El proyecto cuenta con una sólida arquitectura documental desarrollada durante las distintas fases del ciclo de vida software:

> **Alcance verificable:** el tráfico mostrado corresponde a observaciones del operador con vigencia de 30 minutos, no a un proveedor de tráfico en tiempo real. Las métricas ambientales son estimaciones calculadas desde rutas y factores configurados. Staging, Jira, pruebas con conductores y firma docente requieren evidencia externa.

### 📋 Fase 01: Inicio del Proyecto
- [01. Selección del enfoque del proyecto](docs/01%20Inicio/01.%20Selecci%C3%B3n%20del%20enfoque%20del%20proyecto%20V_1_0_0.md)
- [02. Acta de constitución](docs/01%20Inicio/02.%20Acta%20de%20constituci%C3%B3n%20V_1_0_0.md)
- [03. Declaración de la visión](docs/01%20Inicio/03.%20Declaraci%C3%B3n%20de%20la%20visi%C3%B3n%20V_1_0_0.md)
- [04. Registro de supuestos y restricciones](docs/01%20Inicio/04.%20Registro%20de%20supuestos%20y%20restricciones%20V_1_0_0.md)
- [05. Registro de interesados](docs/01%20Inicio/05.%20Registro%20de%20interesados%20V_1_0_0.md)
- [06. Requisitos funcionales](docs/01%20Inicio/06.%20Requisitos%20funcionales%20V_1_0_0.md)
- [07. Requisitos no funcionales](docs/01%20Inicio/07.%20Requisitos%20no%20funcionales%20V_1_0_0.md)
- [08. Usuarios](docs/01%20Inicio/08.%20Usuarios%20V_1_0_0.md)
- [09. Reglas de negocio](docs/01%20Inicio/09.%20Reglas%20de%20negocio%20V_1_0_0.md)
- [10. Stack tecnológico](docs/01%20Inicio/10.%20Stack%20tecnol%C3%B3gico%20V_1_0_0.md)
- [11. Base de datos](docs/01%20Inicio/11.%20Base%20de%20datos%20V_1_0_0.md)
- [12. Modelo C4](docs/01%20Inicio/12.%20Modelo%20C4%20V_1_0_0.md)
- [13. Restricciones](docs/01%20Inicio/13.%20Restricciones%20V_1_0_0.md)

### 📅 Fase 02: Planificación del Proyecto
- [01. Transformando a ágil](docs/02%20Planificaci%C3%B3n/01%20Transformando%20a%20%C3%A1gil%20V_1_0_0.md)
- [02. Artefactos Jira](docs/02%20Planificaci%C3%B3n/02%20Artefactos%20Jira%20V_1_0_0.md)
- [03. Registro de riesgos](docs/02%20Planificaci%C3%B3n/03%20Registro%20de%20riesgos%20V_1_0_0.md)
- [04. Presupuesto del proyecto](docs/02%20Planificaci%C3%B3n/04%20Presupuesto%20del%20proyecto%20V_1_0_0.md)

### 📦 Fase 03: Implementación y Cierre del Sprint 4
- [01. Revisión del Sprint (Sprint 4)](docs/03%20Implementacion/Sprint%204/01%20Revisi%C3%B3n%20del%20Sprint%20V_1_0_0.md)
- [02. Retrospectiva del Sprint (Sprint 4)](docs/03%20Implementacion/Sprint%204/02%20Retrospectiva%20del%20Sprint%20V_1_0_0.md)
- [03. Análisis de Pruebas E2E y Monitoreo con Playwright](docs/03%20Implementacion/Sprint%204/03%20Analisis%20PlayWrigth%20V_1_0_0.md)
- [04. Evaluación Cuantitativa de Usabilidad (Escala SUS)](docs/03%20Implementacion/Sprint%204/04%20Usabilidad%20V_1_0_0.md)

### Cierre y evaluación final

- [01. Reporte de Estado](docs/04%20Cierre/01%20Reporte%20de%20Estado%20V_1_1_0.md)
- [02. Reporte de Variación](docs/04%20Cierre/02%20Reporte%20de%20Variaci%C3%B3n%20V_1_1_0.md)
- [03. Análisis de Valor Ganado (EVM)](docs/04%20Cierre/03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_1_1_0.md)
- [04. Tableros de Control Híbridos](docs/04%20Cierre/04%20Tableros%20de%20Control%20-%20H%C3%ADbridos%20V_1_1_0.md)
- [05. Radiadores de Información](docs/04%20Cierre/05%20Radiadores%20de%20Informaci%C3%B3n%20V_1_1_0.md)
- [06. Reporte Final del Proyecto](docs/04%20Cierre/06%20Reporte%20Final%20del%20Proyecto%20V_1_1_0.md)
- [07. Lecciones Aprendidas](docs/04%20Cierre/07%20Reporte%20Final%20de%20Lecciones%20Aprendidas%20V_1_1_0.md)
- [Evidencia audiovisual y guía de grabación](docs/05%20Video%20proyecto/README.md) — MP4 pendiente de grabación.

### Seguimiento y cierre

- [Seguimiento y Control](docs/05%20Seguimiento%20y%20Control/README.md)
- [Cierre](docs/06%20Cierre/README.md)

---

## 📜 Historial de Control de Cambios

### Validación de incrementos

- [Validación general de Sprints](docs/VALIDACION_GENERAL_SPRINTS_20261029.md)
- [Validación del Sprint 1](docs/VALIDACION_SPRINT_1_20261029.md)
- [Validación del Sprint 2](docs/VALIDACION_SPRINT_2_20261029.md)
- [Validación del Sprint 3](docs/VALIDACION_SPRINT_3_20261029.md)
- [Revisión del Sprint 3](docs/03%20Implementacion/Sprint%203/06%20Revision%20del%20Sprint%20V_1_0_0.md)
- [Retrospectiva del Sprint 3](docs/03%20Implementacion/Sprint%203/07%20Retrospectiva%20del%20Sprint%20V_1_0_0.md)
- [Calidad de código del Sprint 3](docs/03%20Implementacion/Sprint%203/03%20Calidad%20de%20c%C3%B3digo%20V_1_0_0.md)
- [Seguridad OWASP del Sprint 3](docs/03%20Implementacion/Sprint%203/04%20OWASP%20V_1_0_0.md)
- [Accesibilidad WCAG del Sprint 3](docs/03%20Implementacion/Sprint%203/05%20WCAG%20V_1_0_0.md)
- [Green Software del Sprint 3](docs/03%20Implementacion/Sprint%203/08%20Green%20Software%20V_1_0_0.md)

| Fecha | Versión | Descripción | Documentos / Módulos Afectados |
|---|---|---|---|
| 28/08/2026 | **v1.0.0** | Creación inicial y aprobación de artefactos formales de las Fases 01 y 02. | `docs/01 Inicio/`, `docs/02 Planificación/` |
| 10/09/2026 | **v1.1.0** | Arquitectura base del Backend en FastAPI, modelos SQLAlchemy y Solver VRPTW con Google OR-Tools. | `backend/app/models/`, `backend/app/services/` |
| 20/09/2026 | **v1.2.0** | Desarrollo de la SPA en React + Vite, mapa interactivo Leaflet y Dashboard de Sostenibilidad. | `frontend/src/pages/`, `frontend/src/components/` |
| 28/09/2026 | **v1.3.0** | Implementación del Modo Conductor, Reglas de Negocio (RN-001 a RN-010) y Generación de Reportes PDF. | `backend/app/api/`, `frontend/src/pages/ModoConductor.jsx` |
| 01/10/2026 | **v1.4.0** | Pruebas de integración E2E, calibración de parámetros Green VRP y actualización integral de documentación README. | Todo el proyecto |
| 12/11/2026 | **v1.5.0** | Verificación de estándares Green Software (ISO/IEC 21031:2024 / GSF SCI), benchmark geoespacial RNF-010 y documentación técnica formal. | `docs/03 Implementacion/Sprint 3/08 Green Software V_1_0_0.md`, `backend/tests/green_software_benchmark.py` |
| 19/11/2026 | **v1.6.0** | Incremento de Sprint 4: Playwright para Chromium/Firefox/WebKit, matriz SUS con promedio calculado de 87,0 pendiente de respaldo de campo, workflows CI/CD y documentación. | `docs/03 Implementacion/Sprint 4/`, `.github/workflows/`, `frontend/e2e/`, `frontend/playwright.config.ts` |
| 23/11/2026 | **v1.7.0** | Rediseño de acceso siguiendo Taste Skill; informes de cierre híbrido y gráficos trazables. EVM, Jira, costos reales, aceptación y video se mantienen pendientes cuando falta evidencia fuente. | `frontend/src/`, `docs/04 Cierre/`, `docs/05 Video proyecto/`, `.gitignore` |

## Inicio local con Docker Compose

Compose ejecuta FastAPI y el frontend React/Vite en servicios separados. Abre `http://localhost:5173`; Nginx sirve la aplicación y reenvía `/api/` al backend, también disponible directamente en `http://localhost:8000`.

SQLite persiste en el volumen nombrado `ecologistica-data`. La base local `backend/ecologistica.db` no se copia ni modifica automáticamente. Al iniciar, el backend crea las tablas que falten y aplica únicamente mantenimiento aditivo sobre la base del volumen; no ejecuta `seed_data.py`, elimina filas ni reinicia información. Las claves se pasan al contenedor en tiempo de ejecución y no se incluyen en las imágenes. Configura `SECRET_KEY` y `DATA_ENCRYPTION_KEY` en `.env` antes de iniciar Compose y conserva sus valores al recrear los servicios.

Variables de puertos disponibles: `APP_PORT` (8000) y `FRONTEND_PORT` (5173). `CORS_ORIGINS` debe incluir los orígenes desde los que se abrirá el frontend.

```powershell
# Genera claves aleatorias con el formato aceptado por el backend.
function New-ComposeSecret {
  $bytes = New-Object byte[] 32
  $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
  $rng.GetBytes($bytes)
  $rng.Dispose()
  [Convert]::ToBase64String($bytes)
}
$env:SECRET_KEY = New-ComposeSecret
$env:DATA_ENCRYPTION_KEY = New-ComposeSecret
# Compose puede leer estas variables directamente desde esta sesión de PowerShell.
# Define APP_PORT, FRONTEND_PORT y CORS_ORIGINS según tu entorno.
docker compose config
docker compose up --build -d
```

Compose exige ambas claves y usa `ENVIRONMENT=production`; no hay claves predeterminadas en el archivo. Para detener los servicios sin borrar la base persistida, usa `docker compose down` (no agregues `-v`).


