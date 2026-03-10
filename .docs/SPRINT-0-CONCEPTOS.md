# Sprint 0 — Conceptos Involucrados

> **Proyecto:** SPS-BI — Sistema de Gestión de Pólizas y Siniestros
> **Sprint:** 0 — Infraestructura y Configuración Base

---

## 1. Contenedorización y Orquestación

### 1.1 Docker

**Concepto:** Plataforma de contenedorización que empaqueta una aplicación y todas sus dependencias en una unidad estandarizada (contenedor) que se ejecuta de forma aislada sobre el sistema operativo del host.

**Aplicación en Sprint 0:**
- **Dockerfile del backend:** imagen basada en `python:3.11-slim` con el driver ODBC 18 de Microsoft instalado a nivel de sistema, necesario para conectar a SQL Server.
- **Dockerfile del frontend:** imagen basada en `node:20-alpine`, ligera y optimizada para desarrollo.
- Los contenedores garantizan que el entorno de desarrollo sea idéntico para todos los miembros del equipo, eliminando el problema "en mi máquina funciona".

### 1.2 Docker Compose

**Concepto:** Herramienta para definir y ejecutar aplicaciones multi-contenedor. Permite declarar servicios, redes, volúmenes y dependencias en un único archivo `docker-compose.yml`.

**Aplicación en Sprint 0:**
- Orquesta 6 servicios: backend, frontend, db, redis, celery-worker, celery-beat.
- **Health checks:** verifican que SQL Server y Redis estén operativos antes de iniciar servicios dependientes (`depends_on` con condición `service_healthy`).
- **Bind mounts:** montan el código fuente del host dentro del contenedor para habilitar hot-reload durante desarrollo.
- **Volúmenes nombrados:** `mssql_data` y `redis_data` persisten datos entre reinicios.

### 1.3 Volúmenes Docker

| Tipo | Ejemplo | Propósito |
|------|---------|-----------|
| Bind mount | `./backend:/app` | Sincronizar código fuente para hot-reload |
| Named volume | `mssql_data` | Persistir datos de BD entre reinicios |
| Anonymous volume | `/app/node_modules` | Aislar `node_modules` del contenedor vs. host |

---

## 2. Arquitectura Backend

### 2.1 FastAPI

**Concepto:** Framework web moderno de Python para construir APIs RESTful. Basado en estándares OpenAPI y JSON Schema. Utiliza type hints de Python para validación automática, serialización y generación de documentación interactiva (Swagger UI).

**Características clave usadas en Sprint 0:**
- **Async/await nativo:** endpoints y dependencias pueden ser funciones asíncronas.
- **Dependency injection:** sistema de inyección de dependencias (usado para sesiones de BD).
- **Middleware:** CORS configurado como middleware de FastAPI.
- **Exception handlers:** registro global de handlers para excepciones personalizadas.
- **Documentación automática:** Swagger UI en `/docs`, ReDoc en `/redoc`.

### 2.2 ASGI y Uvicorn

**ASGI (Asynchronous Server Gateway Interface):** Especificación que define la interfaz entre servidores web asíncronos y aplicaciones Python. Evolución de WSGI para soportar protocolos async (HTTP, WebSockets).

**Uvicorn:** Servidor ASGI de alto rendimiento basado en `uvloop` y `httptools`. Ejecuta la aplicación FastAPI y maneja conexiones concurrentes de forma eficiente.

**Relación:** Uvicorn (servidor) ↔ ASGI (protocolo) ↔ FastAPI (framework).

### 2.3 Pydantic v2 y BaseSettings

**Pydantic:** Librería de validación de datos que utiliza type annotations de Python para definir esquemas. Pydantic v2 está reescrito en Rust (pydantic-core) para mayor rendimiento.

**BaseSettings:** Subclase de Pydantic que carga valores desde variables de entorno y archivos `.env`. Valida tipos automáticamente (e.g., `"24"` → `int(24)`).

**Aplicación en Sprint 0:**
- `Settings(BaseSettings)` centraliza toda la configuración de la aplicación.
- Validación en tiempo de carga: si falta una variable requerida o el tipo es incorrecto, la app no arranca.

---

## 3. Base de Datos

### 3.1 SQL Server 2022

**Concepto:** Sistema de gestión de bases de datos relacional (RDBMS) de Microsoft. Edición Developer usada en desarrollo (gratuita, funcionalidad completa de Enterprise).

**Aplicación en Sprint 0:**
- Contenedor Docker con imagen oficial de Microsoft.
- Autenticación SQL: usuario `sa` con contraseña configurada por variable de entorno.
- Health check: ejecuta `SELECT 1` periódicamente para verificar disponibilidad.
- Puerto estándar: 1433.

### 3.2 SQLAlchemy 2.0 (Async)

**Concepto:** ORM (Object-Relational Mapper) para Python. SQLAlchemy 2.0 introduce un nuevo estilo declarativo y soporte nativo para operaciones asíncronas.

**Componentes usados en Sprint 0:**

| Componente | Descripción |
|------------|-------------|
| `DeclarativeBase` | Clase base para definir modelos como clases Python |
| `create_async_engine` | Crea el motor de conexión asíncrono |
| `async_sessionmaker` | Factory para crear sesiones de BD asíncronas |
| `AsyncSession` | Sesión de BD que soporta `async/await` |
| `Mapped[T]` / `mapped_column()` | Estilo de anotación 2.0 para definir columnas |

**NullPool:** Estrategia de pooling que no mantiene conexiones abiertas. Cada operación abre y cierra su conexión. Necesario con `aioodbc` porque los drivers ODBC async no son thread-safe para pooling compartido.

### 3.3 ODBC (Open Database Connectivity)

**Concepto:** API estándar para acceder a bases de datos independientemente del SGBD. Microsoft provee ODBC Driver 18 para SQL Server.

**Cadena de drivers en el proyecto:**
```
App (Python) → aioodbc (async wrapper) → pyodbc (Python ODBC) → unixODBC (driver manager) → ODBC Driver 18 (Microsoft) → SQL Server
```

**Conversión de URL dinámica:** La misma `DATABASE_URL` se usa para Alembic (sync, `mssql+pyodbc`) y para la app (async, `mssql+aioodbc`). La conversión se hace en `database.py` reemplazando el scheme.

### 3.4 Alembic

**Concepto:** Herramienta de migraciones de esquema para SQLAlchemy. Permite versionar cambios en la estructura de la BD (tablas, columnas, índices) de forma incremental y reversible.

**Flujo de trabajo:**
1. Se modifica un modelo SQLAlchemy.
2. `alembic revision --autogenerate` detecta diferencias entre el modelo Python y la BD real.
3. Genera un archivo de migración con funciones `upgrade()` y `downgrade()`.
4. `alembic upgrade head` aplica las migraciones pendientes.

**Configuración async:** El `env.py` usa `async_engine_from_config` para ejecutar migraciones contra la BD de forma asíncrona, compatible con el driver aioodbc.

---

## 4. Patrones de Diseño

### 4.1 Soft Delete (Eliminación Lógica)

**Concepto:** En lugar de eliminar registros de la BD (`DELETE`), se marcan con un flag booleano (`is_deleted = True`). Los queries normales filtran registros eliminados; los datos permanecen para auditoría o recuperación.

**Justificación:** Requerimiento del sector bancario — toda información debe ser rastreable y recuperable.

**Implementación:** Campo `is_deleted` en `BaseModel` con default `False`.

### 4.2 UUID como Clave Primaria

**Concepto:** Identificador Universalmente Único (UUID v4) de 128 bits generado aleatoriamente. Reemplaza el patrón `AUTO_INCREMENT` / `IDENTITY`.

**Ventajas:**
- No revela el número de registros ni el orden de creación.
- Puede generarse en el cliente sin consultar la BD.
- Sin colisiones en entornos distribuidos o al fusionar datos.

**Desventaja:** Mayor tamaño (16 bytes vs 4 bytes de INT). En SQL Server se almacena como `UNIQUEIDENTIFIER`.

### 4.3 Auditoría de Registro

**Concepto:** Cada registro almacena quién lo creó (`created_by`) y quién lo modificó por última vez (`updated_by`), además de cuándo (`created_at`, `updated_at`).

**Implementación:**
- `created_at` y `updated_at` se generan automáticamente con `func.now()` de SQLAlchemy.
- `created_by` y `updated_by` se populan con el UUID del usuario autenticado (a partir de Sprint 1).

### 4.4 Dependency Injection (FastAPI)

**Concepto:** Patrón donde las dependencias de una función se declaran como parámetros y el framework las resuelve automáticamente. En FastAPI se implementa con `Depends()`.

**Aplicación en Sprint 0:**
```python
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
```

El endpoint declara `db: AsyncSession = Depends(get_db)` y FastAPI gestiona el ciclo de vida de la sesión.

### 4.5 Feature-Based Architecture (Frontend)

**Concepto:** Organización del código por funcionalidad de negocio en lugar de por tipo técnico. Cada feature es un módulo autocontenido con sus componentes, hooks, tipos y servicios.

**Estructura:**
```
features/
├── auth/           # Todo lo relacionado a autenticación
├── policies/       # Todo lo relacionado a pólizas
├── sinisters/      # Todo lo relacionado a siniestros
└── ...
```

**Ventajas:** Alta cohesión dentro del módulo, bajo acoplamiento entre módulos, escalabilidad del equipo (cada desarrollador trabaja en su feature).

---

## 5. Frontend

### 5.1 Vite

**Concepto:** Build tool de nueva generación para aplicaciones web. Utiliza ES modules nativos del navegador durante desarrollo (sin bundling), lo que resulta en arranques casi instantáneos. Para producción, usa Rollup como bundler.

**Funcionalidades usadas:**
- **Dev server con HMR:** Hot Module Replacement — cambios en el código se reflejan instantáneamente sin recargar la página.
- **Proxy:** Redirige peticiones `/api/*` al backend, evitando problemas de CORS en desarrollo.
- **Path aliases:** `@` mapea a `./src` para imports más limpios.

### 5.2 TypeScript

**Concepto:** Superset de JavaScript que agrega tipado estático. El compilador (`tsc`) verifica tipos en tiempo de compilación y transpila a JavaScript estándar.

**Configuración estricta usada:**
- `strict: true` — habilita todas las verificaciones estrictas.
- `noUnusedLocals` / `noUnusedParameters` — error si hay variables o parámetros sin usar.
- Target `ES2020` — soporta optional chaining, nullish coalescing, etc.

### 5.3 Tailwind CSS

**Concepto:** Framework CSS utility-first. En lugar de escribir clases CSS semánticas, se componen estilos directamente en el markup usando clases utilitarias predefinidas.

**Ejemplo:** `<div class="bg-primary-700 text-white p-4 rounded-lg">`

**Personalización en Sprint 0:** Paleta de colores `primary` (azul corporativo) definida en `tailwind.config.ts` con 10 tonos (50-900).

### 5.4 React Router v6

**Concepto:** Librería de routing declarativo para React. Permite definir rutas como componentes y manejar navegación del lado del cliente (SPA).

**Componentes usados:**
- `BrowserRouter` — proveedor de routing basado en History API.
- `Routes` / `Route` — definición declarativa de rutas.

### 5.5 TanStack React Query

**Concepto:** Librería de gestión de estado del servidor para React. Abstrae la lógica de fetching, caching, sincronización y actualización de datos remotos.

**Configuración en Sprint 0:**
- `retry: 1` — un solo reintento en caso de error.
- `refetchOnWindowFocus: false` — no re-fetch automático al volver a la pestaña.

**Ventaja sobre Redux para datos del servidor:** Caching automático, deduplicación de peticiones, invalidación granular, sin boilerplate de actions/reducers.

### 5.6 Axios

**Concepto:** Cliente HTTP basado en Promises para el navegador y Node.js. Soporta interceptores de request/response para lógica transversal.

**Interceptores configurados:**
- **Request:** Inyecta el token JWT desde `localStorage` en el header `Authorization`.
- **Response:** Detecta respuestas `401 Unauthorized` y redirige al usuario a `/login`.

---

## 6. Tareas Asíncronas

### 6.1 Celery

**Concepto:** Sistema de colas de tareas distribuido para Python. Permite ejecutar tareas de forma asíncrona (fuera del ciclo request-response) y programar tareas periódicas.

**Componentes:**

| Componente | Función |
|------------|---------|
| **Worker** | Proceso que consume y ejecuta tareas de la cola |
| **Beat** | Scheduler que publica tareas periódicas según el cronograma |
| **Broker** | Intermediario de mensajes (Redis en este proyecto) |
| **Result backend** | Almacén de resultados de tareas (Redis) |

**Configuración Sprint 0:**
- 4 workers concurrentes
- Serialización JSON
- Timezone `America/Guayaquil` (UTC-5)
- Schedule vacío (se pobla en Sprint 7 con notificaciones y tareas programadas)

### 6.2 Redis

**Concepto:** Base de datos en memoria de tipo clave-valor. Extremadamente rápido, usado como message broker para Celery y como almacén de resultados de tareas.

**Rol dual:**
1. **Message broker:** Celery publica tareas como mensajes en Redis; los workers las consumen.
2. **Result backend:** Los resultados de las tareas se almacenan temporalmente en Redis para consulta posterior.

---

## 7. CI/CD

### 7.1 GitHub Actions

**Concepto:** Plataforma de integración y despliegue continuo (CI/CD) integrada en GitHub. Ejecuta workflows automatizados en respuesta a eventos del repositorio (push, pull request, etc.).

**Conceptos clave:**

| Concepto | Descripción |
|----------|-------------|
| **Workflow** | Archivo YAML que define un proceso automatizado |
| **Job** | Unidad de trabajo que se ejecuta en un runner |
| **Step** | Acción individual dentro de un job |
| **Runner** | Máquina virtual que ejecuta los jobs (`ubuntu-latest`) |
| **Needs** | Dependencia entre jobs (docker-build necesita que lint/test pasen) |

### 7.2 Linting

**Concepto:** Análisis estático del código para detectar errores, inconsistencias de estilo y posibles bugs sin ejecutar el programa.

**Herramientas usadas:**
- **Ruff** (backend): Linter de Python ultra-rápido escrito en Rust. Reemplaza a flake8, isort, pyupgrade y otros.
  - Configuración: target Python 3.11, max line length 120.
- **ESLint** (frontend): Linter estándar de JavaScript/TypeScript.
  - Plugins: react-hooks, react-refresh.

---

## 8. Manejo de Excepciones

### 8.1 Excepciones Controladas vs. No Controladas

| Tipo | Clase | HTTP Status | Detalle |
|------|-------|-------------|---------|
| Controlada | `AppException` | Configurable (400, 404, 409, etc.) | Incluye `message` y `detail` del negocio |
| No controlada | `Exception` | 500 | Detalle solo en modo DEBUG; en producción se oculta |

### 8.2 Formato de Respuesta de Error

```json
{
  "status": "error",
  "message": "Descripción legible del error",
  "detail": "Detalle técnico adicional (opcional)",
  "path": "/api/v1/endpoint",
  "timestamp": "2026-03-04T10:00:00.000000"
}
```

**Principio de seguridad:** En producción (`DEBUG=False`), los errores no controlados nunca exponen stack traces ni información interna del sistema.

---

## 9. Seguridad (Fundamentos en Sprint 0)

### 9.1 CORS (Cross-Origin Resource Sharing)

**Concepto:** Mecanismo de seguridad del navegador que restringe las peticiones HTTP entre dominios distintos. El servidor debe declarar explícitamente qué orígenes están autorizados.

**Configuración:** Solo `localhost:5173` (Vite dev) y `localhost:3000` están permitidos. En producción se restringe al dominio del frontend desplegado.

### 9.2 Variables de Entorno

**Concepto:** Valores de configuración que se pasan al proceso en tiempo de ejecución, sin hardcodear en el código fuente. Permite separar código de configuración y mantener secretos fuera del repositorio.

**Implementación:**
- `.env` (real, en `.gitignore`) contiene los valores de producción/desarrollo.
- `.env.example` (en el repo) documenta todas las variables sin valores sensibles.
- `Settings(BaseSettings)` lee y valida las variables automáticamente.

### 9.3 Preparación para JWT y OIDC

Aunque la implementación completa se realiza en Sprint 1, Sprint 0 prepara:
- Dependencias instaladas: `python-jose`, `authlib`
- Variables de configuración definidas: `JWT_SECRET`, `JWT_ALGORITHM`, `OIDC_*`
- Interceptor de axios configurado para inyectar/manejar tokens

---

## 10. Glosario

| Término | Definición |
|---------|------------|
| **ASGI** | Interfaz estándar async entre servidor web y aplicación Python |
| **Bind mount** | Montaje de directorio del host dentro de un contenedor |
| **Broker** | Intermediario de mensajes entre productores y consumidores |
| **CORS** | Mecanismo del navegador para controlar peticiones cross-origin |
| **HMR** | Hot Module Replacement — actualización en vivo sin full reload |
| **ODBC** | API estándar para conectar a bases de datos |
| **ORM** | Object-Relational Mapper — mapeo entre objetos y tablas |
| **PII** | Personally Identifiable Information — datos personales sensibles |
| **RBAC** | Role-Based Access Control — control de acceso basado en roles |
| **Soft delete** | Eliminación lógica (flag) en lugar de física (DELETE) |
| **SPA** | Single Page Application — app de una sola página |
| **UUID v4** | Identificador único de 128 bits generado aleatoriamente |
