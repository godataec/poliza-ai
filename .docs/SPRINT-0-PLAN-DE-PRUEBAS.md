# Sprint 0 — Plan de Pruebas

> **Proyecto:** SPS-BI — Sistema de Gestión de Pólizas y Siniestros
> **Sprint:** 0 — Infraestructura y Configuración Base
> **Fecha:** Marzo 2026

---

## 1. Objetivo del Plan de Pruebas

Verificar que toda la infraestructura del Sprint 0 funciona correctamente: servicios Docker operativos, backend responde, frontend renderiza, migraciones ejecutan, CI/CD pasa en verde, y el modelo base cumple con los patrones definidos.

---

## 2. Estrategia de Pruebas

### 2.1 Tipos de Prueba Aplicados

| Tipo | Descripción | Herramienta | Cantidad |
|------|-------------|-------------|----------|
| Infraestructura | Verificar que servicios Docker arrancan y se comunican | Docker Compose + curl | 1 |
| Integración | Validar interacción entre componentes (API ↔ DB) | pytest + httpx AsyncClient | 2 |
| Humo (Smoke) | Verificar que componentes clave responden | curl / navegador | 2 |
| Unitaria | Validar lógica aislada del BaseModel | pytest | 1 |
| CI/CD | Verificar que el pipeline completa exitosamente | GitHub Actions | 1 |

### 2.2 Entorno de Pruebas

| Componente | Detalle |
|------------|---------|
| **SO runner CI** | Ubuntu Latest (GitHub Actions) |
| **SO desarrollo** | Linux / macOS / Windows con Docker Desktop |
| **Python** | 3.11 |
| **Node.js** | 20 LTS |
| **Base de datos** | SQL Server 2022 Developer (contenedor Docker) |
| **Redis** | 7 Alpine (contenedor Docker) |

### 2.3 Precondiciones Generales

- Docker y Docker Compose instalados en el entorno de desarrollo.
- Archivo `.env` creado a partir de `.env.example` con valores válidos.
- Puertos 8000, 5173, 1433 y 6379 disponibles en el host.
- Conexión a internet para descargar imágenes Docker (primera ejecución).

---

## 3. Casos de Prueba

### T0.1 — Docker Compose Levanta Todos los Servicios

| Campo | Valor |
|-------|-------|
| **ID** | T0.1 |
| **Tipo** | Infraestructura |
| **Prioridad** | Crítica |
| **Precondiciones** | Docker instalado, `.env` configurado, puertos libres |

**Pasos:**

| # | Acción | Resultado Esperado |
|---|--------|--------------------|
| 1 | Ejecutar `docker compose up -d` | Todos los contenedores inician sin errores |
| 2 | Ejecutar `docker compose ps` | 6 servicios listados: backend, frontend, db, redis, celery-worker, celery-beat |
| 3 | Verificar estado de `db` | Estado: `healthy` (health check `SELECT 1` exitoso) |
| 4 | Verificar estado de `redis` | Estado: `healthy` (health check `redis-cli ping` retorna `PONG`) |
| 5 | Verificar que backend inició | Logs muestran `Uvicorn running on http://0.0.0.0:8000` |
| 6 | Verificar que frontend inició | Logs muestran `VITE vX.X.X ready` en puerto 5173 |
| 7 | Verificar celery-worker | Logs muestran `celery@<hostname> ready` |
| 8 | Verificar celery-beat | Logs muestran `beat: Starting...` |

**Criterio de aceptación:** Los 6 contenedores en estado `Up` o `healthy`. Sin errores fatales en logs.

**Comandos de verificación:**
```bash
docker compose up -d
docker compose ps
docker compose logs backend --tail 20
docker compose logs frontend --tail 20
docker compose logs db --tail 20
docker compose logs redis --tail 10
docker compose logs celery-worker --tail 10
docker compose logs celery-beat --tail 10
```

**Cleanup:**
```bash
docker compose down
```

---

### T0.2 — Health Check Endpoint

| Campo | Valor |
|-------|-------|
| **ID** | T0.2 |
| **Tipo** | Integración |
| **Prioridad** | Crítica |
| **Precondiciones** | Servicios backend y db levantados y healthy |

**Pasos:**

| # | Acción | Resultado Esperado |
|---|--------|--------------------|
| 1 | Enviar `GET http://localhost:8000/health` | Status code: `200 OK` |
| 2 | Verificar campo `status` en response | `"ok"` |
| 3 | Verificar campo `database` en response | `"connected"` |
| 4 | Verificar campo `version` en response | `"1.0.0"` |

**Response esperado:**
```json
{
  "status": "ok",
  "database": "connected",
  "version": "1.0.0"
}
```

**Caso negativo — DB no disponible:**

| # | Acción | Resultado Esperado |
|---|--------|--------------------|
| 1 | Detener contenedor db: `docker compose stop db` | Contenedor db parado |
| 2 | Enviar `GET http://localhost:8000/health` | Status code: `200 OK` |
| 3 | Verificar campo `status` | `"degraded"` |
| 4 | Verificar campo `database` | `"disconnected"` |
| 5 | Reiniciar db: `docker compose start db` | Restaurar estado |

**Prueba automatizada existente:** `backend/tests/test_health.py`

```python
# tests/test_health.py
@pytest.mark.asyncio
async def test_health_endpoint(client):
    """T0.2: GET /health retorna 200 con status, database y version"""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "database" in data
    assert "version" in data
```

**Comando:**
```bash
curl -s http://localhost:8000/health | python -m json.tool
```

---

### T0.3 — Swagger UI Carga Correctamente

| Campo | Valor |
|-------|-------|
| **ID** | T0.3 |
| **Tipo** | Humo (Smoke) |
| **Prioridad** | Media |
| **Precondiciones** | Servicio backend levantado |

**Pasos:**

| # | Acción | Resultado Esperado |
|---|--------|--------------------|
| 1 | Abrir `http://localhost:8000/docs` en navegador | Página Swagger UI carga sin errores |
| 2 | Verificar título de la página | Muestra "SPS-BI API" |
| 3 | Verificar versión | Muestra "1.0.0" |
| 4 | Verificar endpoint `/health` listado | Aparece `GET /health` con esquema de response |
| 5 | Probar "Try it out" en `/health` | Ejecuta la petición y muestra response 200 |
| 6 | Abrir `http://localhost:8000/redoc` | Página ReDoc carga como alternativa |

**Criterio de aceptación:** Swagger UI y ReDoc cargan sin errores 404 ni errores de JavaScript en consola.

**Comando:**
```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/docs
# Esperado: 200
```

---

### T0.4 — Alembic Genera y Aplica Migración Inicial

| Campo | Valor |
|-------|-------|
| **ID** | T0.4 |
| **Tipo** | Integración |
| **Prioridad** | Alta |
| **Precondiciones** | Servicio db healthy, Alembic configurado |

**Pasos:**

| # | Acción | Resultado Esperado |
|---|--------|--------------------|
| 1 | Ejecutar `alembic revision --autogenerate -m "initial"` dentro del contenedor backend | Archivo de migración creado en `alembic/versions/` |
| 2 | Verificar que el archivo contiene funciones `upgrade()` y `downgrade()` | Ambas funciones presentes |
| 3 | Ejecutar `alembic upgrade head` | Migración aplicada sin errores |
| 4 | Verificar tabla `alembic_version` en SQL Server | Contiene el revision ID de la migración |
| 5 | Ejecutar `alembic downgrade -1` | Migración revertida sin errores |
| 6 | Ejecutar `alembic upgrade head` de nuevo | Re-aplicar migración sin errores (idempotencia) |

**Criterio de aceptación:** `alembic upgrade head` ejecuta sin errores y las tablas se crean en SQL Server.

**Comandos:**
```bash
# Dentro del contenedor backend
docker compose exec backend alembic revision --autogenerate -m "initial"
docker compose exec backend alembic upgrade head
docker compose exec backend alembic current
docker compose exec backend alembic downgrade -1
docker compose exec backend alembic upgrade head
```

---

### T0.5 — Frontend React Carga en el Navegador

| Campo | Valor |
|-------|-------|
| **ID** | T0.5 |
| **Tipo** | Humo (Smoke) |
| **Prioridad** | Alta |
| **Precondiciones** | Servicio frontend levantado |

**Pasos:**

| # | Acción | Resultado Esperado |
|---|--------|--------------------|
| 1 | Abrir `http://localhost:5173` en navegador | Página carga sin pantalla en blanco |
| 2 | Verificar título visible | "SPS-BI" renderizado en pantalla |
| 3 | Verificar subtítulo | "Sistema de Gestión de Pólizas y Siniestros" visible |
| 4 | Verificar pie | "Banco Internacional" visible |
| 5 | Abrir consola del navegador (F12) | Sin errores de JavaScript |
| 6 | Verificar pestaña Network | Sin peticiones con status 4xx o 5xx |
| 7 | Verificar responsive (resize ventana) | Layout se adapta sin overflow |

**Criterio de aceptación:** Página principal renderiza completamente sin errores de consola.

**Comando:**
```bash
curl -s -o /dev/null -w "%{http_code}" http://localhost:5173
# Esperado: 200
```

---

### T0.6 — Pipeline CI Completa en Verde

| Campo | Valor |
|-------|-------|
| **ID** | T0.6 |
| **Tipo** | CI/CD |
| **Prioridad** | Alta |
| **Precondiciones** | Código pusheado a rama `main` o `develop`, o PR abierto a `main` |

**Pasos:**

| # | Acción | Resultado Esperado |
|---|--------|--------------------|
| 1 | Push a `main` o abrir PR | Workflow CI se dispara automáticamente |
| 2 | Job `backend-lint-test` | `ruff check .` pasa sin errores |
| 3 | (continuación) | `pytest tests/ -v` pasa todos los tests |
| 4 | Job `frontend-lint-build` | `npm run lint` pasa sin errores |
| 5 | (continuación) | `npm run build` genera bundle sin errores |
| 6 | (continuación) | `npm run test -- --run` pasa todos los tests |
| 7 | Job `docker-build` | `docker build ./backend` construye imagen exitosamente |
| 8 | (continuación) | `docker build ./frontend` construye imagen exitosamente |
| 9 | Verificar resultado global | Los 3 jobs en estado "passed" (verde) |

**Criterio de aceptación:** Pipeline completa en verde sin intervención manual.

**Verificación local (pre-push):**
```bash
# Backend
cd backend && ruff check . && pytest tests/ -v --tb=short

# Frontend
cd frontend && npm run lint && npm run build && npm run test -- --run
```

---

### T0.7 — BaseModel con UUID, Timestamps y Soft Delete

| Campo | Valor |
|-------|-------|
| **ID** | T0.7 |
| **Tipo** | Unitaria |
| **Prioridad** | Alta |
| **Precondiciones** | Dependencias instaladas |

**Subcasos:**

#### T0.7.1 — UUID como Clave Primaria

| # | Verificación | Resultado Esperado |
|---|-------------|-------------------|
| 1 | Campo `id` existe en BaseModel | Presente |
| 2 | Tipo de `id` | `UNIQUEIDENTIFIER` (UUID) |
| 3 | `id` es clave primaria | `primary_key=True` |
| 4 | Default genera UUID v4 | `default=uuid.uuid4` |

#### T0.7.2 — Soft Delete

| # | Verificación | Resultado Esperado |
|---|-------------|-------------------|
| 1 | Campo `is_deleted` existe | Presente |
| 2 | Tipo de `is_deleted` | `Boolean` |
| 3 | Default de `is_deleted` | `False` |

#### T0.7.3 — Timestamps

| # | Verificación | Resultado Esperado |
|---|-------------|-------------------|
| 1 | Campo `created_at` existe | Presente |
| 2 | Campo `updated_at` existe | Presente |
| 3 | Tipo de ambos | `DateTime` |
| 4 | `created_at` tiene server_default | `func.now()` |
| 5 | `updated_at` tiene onupdate | `func.now()` |

#### T0.7.4 — Campos de Auditoría

| # | Verificación | Resultado Esperado |
|---|-------------|-------------------|
| 1 | Campo `created_by` existe | Presente |
| 2 | Campo `updated_by` existe | Presente |
| 3 | Tipo de ambos | `UNIQUEIDENTIFIER` (UUID) |
| 4 | Ambos son nullable | `nullable=True` |

**Pruebas automatizadas existentes:** `backend/tests/test_base_model.py`

```python
# tests/test_base_model.py
def test_base_model_has_uuid_primary_key():
    """T0.7.1: BaseModel tiene UUID como PK"""
    id_column = BaseModel.__table__.columns["id"]
    assert id_column.primary_key

def test_base_model_has_soft_delete():
    """T0.7.2: BaseModel tiene campo is_deleted"""
    col = BaseModel.__table__.columns["is_deleted"]
    assert isinstance(col.type, Boolean)

def test_base_model_has_timestamps():
    """T0.7.3: BaseModel tiene created_at y updated_at"""
    assert "created_at" in BaseModel.__table__.columns
    assert "updated_at" in BaseModel.__table__.columns

def test_base_model_has_audit_fields():
    """T0.7.4: BaseModel tiene created_by y updated_by"""
    assert "created_by" in BaseModel.__table__.columns
    assert "updated_by" in BaseModel.__table__.columns
```

**Comando:**
```bash
cd backend && python -m pytest tests/test_base_model.py -v
```

---

## 4. Matriz de Trazabilidad

Relación entre tareas del sprint y pruebas que las validan:

| Tarea | Descripción | Pruebas |
|-------|-------------|---------|
| 0.1 | Repositorio y estructura monorepo | T0.1 (estructura implícita), T0.6 (CI valida estructura) |
| 0.2 | Docker Compose | T0.1 |
| 0.3 | Scaffolding backend | T0.2, T0.3 |
| 0.4 | Scaffolding frontend | T0.5 |
| 0.5 | Alembic migraciones | T0.4 |
| 0.6 | BaseModel SQLAlchemy | T0.7 |
| 0.7 | Pipeline CI/CD | T0.6 |
| 0.8 | `.env.example` | T0.1 (Docker requiere .env) |
| 0.9 | CORS y health check | T0.2, T0.3 |
| 0.10 | Manejo de excepciones | T0.2 (response degradada), T0.3 |

---

## 5. Pruebas Adicionales Recomendadas

Pruebas complementarias que refuerzan la cobertura del Sprint 0:

### T0.8 — Manejo de Excepciones Controladas

| Campo | Valor |
|-------|-------|
| **ID** | T0.8 |
| **Tipo** | Unitaria |
| **Prioridad** | Media |

**Verificaciones:**

| # | Acción | Resultado Esperado |
|---|--------|--------------------|
| 1 | Lanzar `AppException(404, "No encontrado", "Detalle")` | Response con status 404 |
| 2 | Verificar body de la response | Contiene `status`, `message`, `detail`, `path`, `timestamp` |
| 3 | Lanzar excepción genérica con `DEBUG=False` | Response 500 sin stack trace |
| 4 | Lanzar excepción genérica con `DEBUG=True` | Response 500 con detalle del error |

```python
# tests/test_exceptions.py
@pytest.mark.asyncio
async def test_app_exception_returns_custom_status(client):
    """T0.8: AppException retorna el status code configurado"""
    # Requiere endpoint de prueba que lance AppException
    ...

@pytest.mark.asyncio
async def test_generic_exception_hides_detail_in_production(client):
    """T0.8: Excepción genérica no expone detalle en producción"""
    ...
```

---

### T0.9 — Configuración Carga Correctamente

| Campo | Valor |
|-------|-------|
| **ID** | T0.9 |
| **Tipo** | Unitaria |
| **Prioridad** | Media |

**Verificaciones:**

| # | Acción | Resultado Esperado |
|---|--------|--------------------|
| 1 | Instanciar `Settings()` con `.env` válido | Objeto Settings creado sin errores |
| 2 | Verificar `settings.APP_NAME` | `"SPS-BI API"` |
| 3 | Verificar `settings.API_V1_PREFIX` | `"/api/v1"` |
| 4 | Verificar que `CORS_ALLOWED_ORIGINS` se parsea | Lista con al menos un origen |
| 5 | Verificar `settings.JWT_ALGORITHM` | `"HS256"` |

```python
# tests/test_config.py
def test_settings_loads_defaults():
    """T0.9: Settings carga valores por defecto correctamente"""
    from app.core.config import settings
    assert settings.APP_NAME == "SPS-BI API"
    assert settings.API_V1_PREFIX == "/api/v1"
    assert settings.JWT_ALGORITHM == "HS256"
```

---

### T0.10 — Enums Definidos Correctamente

| Campo | Valor |
|-------|-------|
| **ID** | T0.10 |
| **Tipo** | Unitaria |
| **Prioridad** | Baja |

**Verificaciones:**

| # | Acción | Resultado Esperado |
|---|--------|--------------------|
| 1 | `UserRole` tiene 6 roles | SUPER_ADMIN, ADMIN, REGISTER_USER, VIEW_USER, SINISTER_REGISTER_USER, PROVIDER_USER |
| 2 | `PolicyStatus` tiene 5 estados | ACTIVE, RESOLVED, CLOSED, REJECTED, EXPIRED |
| 3 | `SinisterStatus` tiene 5 estados | OPEN, PENDING, SENT, CLOSED, PAID |
| 4 | `AuditAction` tiene 3 acciones | CREATE, UPDATE, DELETE |

```python
# tests/test_enums.py
def test_user_roles_defined():
    """T0.10: UserRole contiene todos los roles esperados"""
    from app.models.enums import UserRole
    assert len(UserRole) == 6
    assert UserRole.SUPER_ADMIN.value == "SUPER_ADMIN"

def test_policy_statuses_defined():
    """T0.10: PolicyStatus contiene todos los estados"""
    from app.models.enums import PolicyStatus
    assert len(PolicyStatus) == 5
```

---

## 6. Criterios de Salida del Sprint 0

El Sprint 0 se considera **completado** cuando se cumplen TODOS los siguientes criterios:

| # | Criterio | Método de Verificación |
|---|----------|----------------------|
| 1 | `docker compose up -d` levanta 6 servicios sin errores | T0.1 |
| 2 | `GET /health` retorna `200` con `status: "ok"` | T0.2 |
| 3 | Swagger UI accesible en `/docs` | T0.3 |
| 4 | Alembic genera y aplica migraciones | T0.4 |
| 5 | Frontend carga en `localhost:5173` | T0.5 |
| 6 | Pipeline CI completa en verde | T0.6 |
| 7 | Tests unitarios del BaseModel pasan | T0.7 |
| 8 | Código sin errores de linting (ruff + eslint) | T0.6 |
| 9 | `.env.example` documenta todas las variables | Revisión manual |
| 10 | Estructura de directorios completa (backend + frontend) | Revisión manual |

---

## 7. Resumen de Ejecución

**Comando rápido para validar Sprint 0 completo:**

```bash
# 1. Levantar servicios
docker compose up -d --build

# 2. Esperar a que estén healthy (30-60 segundos)
docker compose ps

# 3. Validar backend
curl -s http://localhost:8000/health | python -m json.tool
curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/docs

# 4. Validar frontend
curl -s -o /dev/null -w "%{http_code}" http://localhost:5173

# 5. Validar migraciones
docker compose exec backend alembic upgrade head

# 6. Ejecutar tests backend
docker compose exec backend pytest tests/ -v --tb=short

# 7. Ejecutar tests frontend
docker compose exec frontend npm run test -- --run

# 8. Linting
docker compose exec backend ruff check .
docker compose exec frontend npm run lint

# 9. Cleanup
docker compose down
```
