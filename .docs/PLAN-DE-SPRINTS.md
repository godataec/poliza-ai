# Plan de Implementación por Sprints — SPS-BI

> Sistema de Gestión de Pólizas y Siniestros — Banco Internacional
> **Metodología:** Scrum (sprints de 2 semanas)
> **Stack:** Python 3.11+ · FastAPI · React 18 · TypeScript · Tailwind CSS · TanStack Query · React Hook Form · Zod · Zustand · Vite · SQL Server · Celery · Redis · Docker

---

## Resumen Ejecutivo

| Sprint | Nombre | Duración | Módulo Principal |
|--------|--------|----------|------------------|
| 0 | Infraestructura y Configuración Base | 2 semanas | DevOps / Arquitectura |
| 1 | Autenticación y Gestión de Usuarios | 2 semanas | Seguridad |
| 2 | Modelo de Datos y CRUD de Procesos | 2 semanas | Pólizas — Core |
| 3 | Proceso-Póliza y Cuestionarios | 2 semanas | Pólizas — Asignación |
| 4 | Preguntas, Respuestas y Validación Inteligente | 2 semanas | Pólizas — Registro |
| 5 | Archivos Adjuntos y Generación de PDFs | 2 semanas | Pólizas — Documentos |
| 6 | Módulo de Siniestros | 2 semanas | Siniestros |
| 7 | Proveedores, Notificaciones y Tareas Programadas | 2 semanas | Siniestros — Complemento |
| 8 | Reportes, Auditoría y Frontend Avanzado | 2 semanas | Transversal |
| 9 | Integración, QA y Despliegue | 2 semanas | Estabilización |

**Duración total estimada:** 20 semanas (5 meses)

---

## Sprint 0 — Infraestructura y Configuración Base

**Objetivo:** Establecer el entorno de desarrollo, CI/CD, estructura del proyecto y base de datos inicial.

### Tareas

| # | Tarea | Responsable |
|---|-------|-------------|
| 0.1 | Crear repositorio Git con estructura de monorepo (`backend/`, `frontend/`) | DevOps |
| 0.2 | Configurar `docker-compose.yml` con servicios: backend, frontend, db (SQL Server), redis, celery-worker, celery-beat | DevOps |
| 0.3 | Scaffolding backend FastAPI: `main.py`, `core/config.py` (BaseSettings), `core/database.py` (SQLAlchemy async engine) | Backend |
| 0.4 | Scaffolding frontend React: Vite + TypeScript + Tailwind CSS + React Router v6 | Frontend |
| 0.5 | Configurar Alembic para migraciones de BD | Backend |
| 0.6 | Implementar `BaseModel` SQLAlchemy (UUID pk, soft-delete, timestamps, created_by/updated_by) | Backend |
| 0.7 | Configurar pipeline CI/CD (linting, tests, build Docker) | DevOps |
| 0.8 | Crear archivo `.env.example` con todas las variables de entorno documentadas | DevOps |
| 0.9 | Configurar CORS middleware y health check endpoint (`/health`) | Backend |
| 0.10 | Configurar manejo global de excepciones (`AppException`, handlers) | Backend |

### Pruebas — Sprint 0

| ID | Prueba | Tipo | Criterio de Aceptación |
|----|--------|------|------------------------|
| T0.1 | `docker-compose up` levanta todos los servicios sin errores | Infraestructura | Todos los contenedores en estado `healthy` |
| T0.2 | `GET /health` retorna `200 OK` con status del sistema | Integración | Response: `{"status": "ok", "database": "connected"}` |
| T0.3 | `GET /docs` muestra Swagger UI correctamente | Humo | Página Swagger carga sin errores 404 |
| T0.4 | Alembic genera y aplica migración inicial | Integración | `alembic upgrade head` ejecuta sin errores, tablas creadas en SQL Server |
| T0.5 | Frontend en `http://localhost:5173` carga la app React | Humo | Página principal renderiza sin errores de consola |
| T0.6 | Pipeline CI ejecuta linting + tests + build | CI/CD | Pipeline completa en verde |
| T0.7 | `BaseModel` crea registro con UUID, timestamps y soft-delete | Unitaria | `pytest test_base_model.py` — UUID generado, `created_at` no nulo, `is_deleted=False` |

```bash
# Comandos de verificación Sprint 0
docker-compose up -d && docker-compose ps
curl http://localhost:8000/health
curl http://localhost:8000/docs
docker exec backend alembic upgrade head
curl http://localhost:5173
pytest tests/ -v
```

---

## Sprint 1 — Autenticación y Gestión de Usuarios

**Objetivo:** Implementar flujo completo de autenticación OIDC (OpenID Connect) + JWT, gestión de usuarios y RBAC.

### Tareas Backend

| # | Tarea | Responsable |
|---|-------|-------------|
| 1.1 | Implementar `core/security.py`: JWT encode/decode (HS256), `get_current_user`, `require_roles` | Backend |
| 1.2 | Implementar `core/oidc.py`: configuración authlib OAuth client, flujo Authorization Code + PKCE | Backend |
| 1.3 | Crear modelo `User` (SQLAlchemy): email, name, last_name (cifrados AES-256), role, open_user_id, is_active | Backend |
| 1.4 | Implementar `UserService`: CRUD, cifrado/descifrado AES-256 de PII, `verify_and_save()` | Backend |
| 1.5 | Crear endpoints de auth: `GET /auth/login`, `GET /auth/callback`, `POST /auth/token`, `POST /auth/refresh`, `GET /auth/validate`, `GET /auth/me`, `POST /auth/logout` | Backend |
| 1.6 | Implementar logout OIDC (RP-Initiated): redirect al endpoint de logout de Azure AD | Backend |
| 1.7 | Implementar sincronización Azure AD: `POST /settings/sync-azure-ad-users` (Graph API, client_credentials) | Backend |
| 1.8 | Crear endpoints de usuarios: `GET /users`, `GET /users/{open_user_id}` | Backend |

### Tareas Frontend

| # | Tarea | Responsable |
|---|-------|-------------|
| 1.9 | `LoginPage.tsx`: botón "Iniciar sesión con Microsoft" → `window.location.href = '/api/v1/auth/login'` | Frontend |
| 1.10 | `OidcCallbackPage.tsx`: lee `?token=` de URL, decodifica JWT, llama `authStore.setAuth()`, redirige a `/` | Frontend |
| 1.11 | `authStore.ts` (Zustand + persist): `user`, `token`, `isAuthenticated`, `setAuth()`, `logout()` | Frontend |
| 1.12 | `ProtectedRoute.tsx`: si `!isAuthenticated` redirige a `/login`; acepta prop `roles` para RBAC | Frontend |
| 1.13 | `AppLayout.tsx`: sidebar + header con avatar, menú dropdown (perfil, cerrar sesión) | Frontend |
| 1.14 | `Sidebar.tsx`: links con íconos lucide-react, resaltado de ruta activa, colapsable | Frontend |
| 1.15 | `UserListPage.tsx`: tabla de usuarios (solo Admin/SuperAdmin), con nombre, email, rol, estado | Frontend |
| 1.16 | Logout frontend: llamar `/auth/logout`, limpiar localStorage, redirigir a `logout_url` de Azure AD | Frontend |

### Pruebas — Sprint 1

| ID | Prueba | Tipo | Criterio de Aceptación |
|----|--------|------|------------------------|
| T1.1 | Generación de JWT con claims correctos | Unitaria | Token decodificado contiene `sub`, `email`, `roles`, `exp` |
| T1.2 | JWT expirado retorna 401 | Unitaria | `decode()` lanza `ExpiredSignatureError`, endpoint retorna `401` |
| T1.3 | `get_current_user` con token válido retorna el usuario | Unitaria | Usuario retornado con email y roles correctos |
| T1.4 | `require_roles("SUPER_ADMIN")` rechaza usuario con rol `REGISTER_USER` | Unitaria | Retorna `403 Forbidden` |
| T1.5 | Cifrado AES-256 de `user_name` y descifrado idéntico | Unitaria | `decrypt(encrypt("Juan Carlos"))` == `"Juan Carlos"` |
| T1.6 | `GET /auth/callback` con authorization_code válido genera JWT | Integración | Response redirect con `?token=...`, JWT válido |
| T1.7 | `GET /auth/me` sin token retorna 401 | Integración | Response `401 Unauthorized` |
| T1.8 | `GET /auth/me` con token válido retorna perfil del usuario | Integración | Response contiene `email`, `name`, `roles` |
| T1.9 | `GET /users` con rol Admin retorna lista de usuarios | Integración | Response `200` con `{ "users": [...], "total": N }` |
| T1.10 | `GET /users` con rol RegisterUser retorna 403 | Integración | Response `403 Forbidden` |
| T1.11 | Sincronización Azure AD crea/actualiza usuarios | Integración | Usuarios creados con roles mapeados correctamente |
| T1.12 | Frontend: login redirecciona al IdP OIDC de Azure AD | E2E | Click en "Iniciar Sesión" → redirect a `login.microsoftonline.com` |
| T1.13 | Frontend: callback OIDC almacena JWT y redirige al dashboard | E2E | Token en localStorage, usuario en dashboard |
| T1.14 | Frontend: ruta protegida sin auth redirige a login | E2E | Acceso a `/` sin token → redirect a `/login` |
| T1.15 | Frontend: logout limpia token y redirige | E2E | Token eliminado, usuario en página de login |

```python
# tests/test_auth.py
class TestAuth:
    async def test_me_without_token(self, client: AsyncClient):
        response = await client.get("/api/v1/auth/me")
        assert response.status_code == 401

    async def test_me_with_valid_token(self, authenticated_client: AsyncClient):
        response = await authenticated_client.get("/api/v1/auth/me")
        assert response.status_code == 200
        assert "email" in response.json()

    async def test_role_restriction(self, register_user_client: AsyncClient):
        response = await register_user_client.get("/api/v1/users")
        assert response.status_code == 403

class TestEncryption:
    def test_aes_encrypt_decrypt(self):
        from app.services.encryption import encrypt, decrypt
        original = "Juan Carlos Montiel"
        encrypted = encrypt(original)
        assert encrypted != original
        assert decrypt(encrypted) == original
```

```typescript
// frontend: test OidcCallbackPage
// src/features/auth/OidcCallbackPage.test.tsx
import { render } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import OidcCallbackPage from './OidcCallbackPage'

test('stores token and redirects on valid callback', () => {
  // Mock window.location.search = '?token=eyJ...'
  // Verifica que authStore.setAuth fue llamado
  // Verifica redirect a '/'
})
```

---

## Sprint 2 — Modelo de Datos y CRUD de Procesos

**Objetivo:** Implementar los modelos del módulo de pólizas y CRUD completo de Procesos con frontend completamente funcional.

### Tareas Backend

| # | Tarea | Responsable |
|---|-------|-------------|
| 2.1 | Crear modelos SQLAlchemy: `Process`, `Policy` (catálogo), `Questionary` (catálogo), `Question`, `QuestionOption` | Backend |
| 2.2 | Crear schemas Pydantic para Process (Create, Update, Response, Filter) | Backend |
| 2.3 | Implementar `ProcessService`: create, update, delete (soft), filter, validate-closure | Backend |
| 2.4 | Crear migración Alembic con todas las tablas del módulo de pólizas | Backend |
| 2.5 | Implementar endpoints de procesos: `POST`, `PUT`, `GET /filter`, `DELETE`, `GET`, `GET /validate-closure` | Backend |
| 2.6 | Implementar endpoints de catálogo: `GET /policies`, `GET /policies/unassigned`, `GET /questionnaires` | Backend |
| 2.7 | Normalización de fechas: `start_date → 00:00:00`, `end_date → 23:59:59` | Backend |
| 2.8 | Implementar cálculo de porcentaje de avance del proceso | Backend |

### Tareas Frontend

| # | Tarea | Responsable |
|---|-------|-------------|
| 2.9 | `DataTable.tsx`: tabla genérica con paginación, sort, acciones por fila, selección bulk, skeleton rows | Frontend |
| 2.10 | `StatusBadge.tsx`: badge con color + texto + ícono lucide por estado (ACTIVE, RESOLVED, CLOSED, REJECTED) | Frontend |
| 2.11 | `ProgressBar.tsx`: barra con porcentaje, colores adaptativos (verde=100%, azul=normal, amarillo=bajo) | Frontend |
| 2.12 | `SkeletonLoader.tsx`: `Skeleton` base + `TableRowSkeleton` para N columnas | Frontend |
| 2.13 | `EmptyState.tsx`: ícono + título + descripción + botón CTA contextual | Frontend |
| 2.14 | `ConfirmDialog.tsx`: modal de confirmación para acciones destructivas (con opción de texto requerido) | Frontend |
| 2.15 | `Breadcrumb.tsx`: construido desde ruta activa, links clicables a niveles padre | Frontend |
| 2.16 | `ProcessListPage.tsx`: DataTable de procesos, filtros (nombre con debounce 300ms, año), paginación en URL | Frontend |
| 2.17 | `ProcessFormPage.tsx`: formulario RHF + Zod (nombre, subsidiaria, fecha inicio/fin), create y edit | Frontend |
| 2.18 | `ProcessDetailPage.tsx`: datos del proceso + tabs (Pólizas, Archivos) | Frontend |
| 2.19 | `useProcesses.ts` / `useProcessMutations.ts`: hooks TanStack Query para CRUD de procesos | Frontend |
| 2.20 | Filtros en `searchParams`: `?name=X&year=2025&page=1` persistidos en URL | Frontend |

### Pruebas — Sprint 2

| ID | Prueba | Tipo | Criterio de Aceptación |
|----|--------|------|------------------------|
| T2.1 | Crear proceso con datos válidos | Integración | `POST /processes` → `201`, proceso creado con UUID, status=ACTIVE |
| T2.2 | Crear proceso sin nombre retorna error de validación | Integración | `POST /processes` → `422`, detalle del campo faltante |
| T2.3 | Actualizar proceso existente | Integración | `PUT /processes/{id}` → `200`, campos actualizados |
| T2.4 | Soft-delete de proceso | Integración | `DELETE /processes/{id}` → `200`, `is_deleted=True` en BD |
| T2.5 | Proceso eliminado no aparece en listado | Integración | `GET /processes` no incluye procesos con `is_deleted=True` |
| T2.6 | Filtrar procesos por año | Integración | `GET /processes/filter?year=2024` retorna solo procesos del año |
| T2.7 | Paginación funciona correctamente | Integración | `GET /processes/filter?page=1&size=10` retorna máximo 10 items |
| T2.8 | Fechas se normalizan correctamente | Unitaria | `start_date` hora `00:00:00`, `end_date` hora `23:59:59` |
| T2.9 | Validación de cierre: proceso con pólizas abiertas no puede cerrarse | Integración | `GET /validate-closure/{id}` → `{ "can_close": false }` |
| T2.10 | Porcentaje se calcula correctamente | Unitaria | 3 de 5 pólizas resueltas → percentage = 60 |
| T2.11 | Frontend: tabla muestra skeleton mientras carga | E2E | Antes de datos: filas con animación pulse visibles |
| T2.12 | Frontend: EmptyState aparece cuando no hay procesos | E2E | Tabla vacía muestra ilustración + botón "Crear proceso" |
| T2.13 | Frontend: filtros persisten en URL al navegar | E2E | `?name=Rev&year=2025` se mantiene en la URL al paginar |
| T2.14 | Frontend: ConfirmDialog aparece antes de eliminar | E2E | Click "Eliminar" → modal de confirmación visible antes de ejecutar |
| T2.15 | Frontend: crear proceso desde formulario actualiza el listado | E2E | Formulario envía, proceso aparece en DataTable sin reload |

```python
# tests/test_processes.py
class TestProcessCRUD:
    async def test_create_process(self, admin_client: AsyncClient):
        payload = {
            "name": "Revisión 2025-Q1",
            "subsidiary_id": "uuid-subsidiaria",
            "start_date": "2025-01-01",
            "end_date": "2025-03-31"
        }
        response = await admin_client.post("/api/v1/processes", json=payload)
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "ACTIVE"
        assert data["id"] is not None

    async def test_soft_delete_hides_from_list(self, admin_client, created_process):
        await admin_client.delete(f"/api/v1/processes/{created_process['id']}")
        response = await admin_client.get("/api/v1/processes")
        ids = [p["id"] for p in response.json()]
        assert created_process["id"] not in ids

    async def test_date_normalization(self, admin_client):
        payload = {"name": "Test", "start_date": "2025-01-15", "end_date": "2025-06-30"}
        response = await admin_client.post("/api/v1/processes", json=payload)
        data = response.json()
        assert data["start_date"].endswith("T00:00:00")
        assert data["end_date"].endswith("T23:59:59")
```

```typescript
// features/processes/ProcessListPage.test.tsx
import { render, screen, waitFor } from '@testing-library/react'
import { QueryClientProvider } from '@tanstack/react-query'
import { MemoryRouter } from 'react-router-dom'
import ProcessListPage from './ProcessListPage'
import { queryClient } from '../../api/queryClient'

describe('ProcessListPage', () => {
  it('muestra skeleton mientras carga', () => {
    render(
      <QueryClientProvider client={queryClient}>
        <MemoryRouter><ProcessListPage /></MemoryRouter>
      </QueryClientProvider>
    )
    expect(document.querySelectorAll('.animate-pulse').length).toBeGreaterThan(0)
  })

  it('muestra EmptyState cuando no hay procesos', async () => {
    // Mock useProcesses retorna { data: { items: [], total: 0 } }
    await waitFor(() => {
      expect(screen.getByText(/No hay procesos/i)).toBeInTheDocument()
    })
  })
})
```

---

## Sprint 3 — Proceso-Póliza y Cuestionarios

**Objetivo:** Implementar la asignación de pólizas a procesos y cuestionarios a proceso-pólizas, con vista jerárquica en el frontend.

### Tareas Backend

| # | Tarea | Responsable |
|---|-------|-------------|
| 3.1 | Crear modelos: `ProcessPolicy`, `PolicyQuestionary` | Backend |
| 3.2 | Crear schemas Pydantic para ProcessPolicy y PolicyQuestionary | Backend |
| 3.3 | Implementar `ProcessPolicyService`: bulk_create, filter, update, soft-delete | Backend |
| 3.4 | Implementar `PolicyQuestionaryService`: assign (individual + masivo), filter, status update | Backend |
| 3.5 | Implementar creación asíncrona de `UserQuestion` via Celery al asignar cuestionario | Backend |
| 3.6 | Implementar prevención de asignación duplicada | Backend |
| 3.7 | Crear endpoints de process-policies (5 endpoints) | Backend |
| 3.8 | Crear endpoints de policy-questionnaires (11 endpoints) | Backend |
| 3.9 | Implementar cálculo de porcentaje: ProcessPolicy % y PolicyQuestionary % | Backend |

### Tareas Frontend

| # | Tarea | Responsable |
|---|-------|-------------|
| 3.10 | `PolicyListPage.tsx`: tabla de pólizas del proceso con StatusBadge + ProgressBar por póliza | Frontend |
| 3.11 | Modal de asignación masiva de pólizas: lista de disponibles, checkboxes, selección bulk, botón "Asignar N" | Frontend |
| 3.12 | `QuestionnaireListPage.tsx`: cuestionarios por póliza con % de avance y acceso a formulario | Frontend |
| 3.13 | Modal de asignación de cuestionario a proceso-póliza con selector | Frontend |
| 3.14 | `usePolicies.ts`: hooks TanStack Query — `usePoliciesByProcess`, `useBulkAssignPolicies`, `useDeletePolicy` | Frontend |
| 3.15 | `useQuestionnaires.ts`: hooks — `useQuestionnairesByPolicy`, `useAssignQuestionnaire`, `useQuestionnaireStats` | Frontend |
| 3.16 | Breadcrumb jerárquico: `Inicio > Procesos > [Proceso] > Pólizas > [Póliza] > Cuestionarios` | Frontend |
| 3.17 | Badges de estado con íconos diferenciados para `AppStatus` en tablas de pólizas y cuestionarios | Frontend |
| 3.18 | Vista de estado vacío con CTA contextual en cada nivel de la jerarquía | Frontend |

### Pruebas — Sprint 3

| ID | Prueba | Tipo | Criterio de Aceptación |
|----|--------|------|------------------------|
| T3.1 | Asignación masiva de pólizas a proceso | Integración | `POST /process-policies` con array → `201`, todas las asignaciones creadas |
| T3.2 | Asignación duplicada de póliza es rechazada | Integración | `POST /process-policies` con póliza ya asignada → `409 Conflict` |
| T3.3 | Soft-delete de process-policy | Integración | `DELETE /process-policies/{id}` → `200`, `is_deleted=True` |
| T3.4 | Asignar cuestionario individual | Integración | `POST /policy-questionnaires/assign-single` → `201` |
| T3.5 | Asignación masiva de cuestionarios (éxito parcial) | Integración | Response indica cuáles se asignaron y cuáles fallaron |
| T3.6 | Asignación dispara tarea Celery para crear UserQuestions | Integración | Celery worker procesa y crea registros `UserQuestion` |
| T3.7 | Obtener cuestionarios de un proceso-póliza con estadísticas | Integración | `GET /by-process-policy/{id}` retorna lista con status y porcentaje |
| T3.8 | Porcentaje de ProcessPolicy correcto | Unitaria | 2 de 4 cuestionarios RESOLVED → 50% |
| T3.9 | Frontend: pólizas muestran barra de progreso | E2E | Columna avance muestra ProgressBar con porcentaje correcto |
| T3.10 | Frontend: modal de asignación masiva funciona | E2E | Seleccionar 3 pólizas → "Asignar 3 pólizas" → aparecen en listado |
| T3.11 | Frontend: breadcrumb muestra jerarquía correcta | E2E | En cuestionarios: `Inicio > Procesos > Rev. Q1 > BBB > Cuestionarios` |
| T3.12 | Frontend: asignar cuestionario actualiza la vista sin reload | E2E | Cuestionario aparece en lista tras asignación |

```python
# tests/test_process_policies.py
class TestProcessPolicyAssignment:
    async def test_bulk_assign_policies(self, admin_client, process_id, policy_ids):
        payload = {"process_id": process_id, "policy_ids": policy_ids}
        response = await admin_client.post("/api/v1/process-policies", json=payload)
        assert response.status_code == 201
        assert len(response.json()) == len(policy_ids)

    async def test_duplicate_assignment_rejected(self, admin_client, existing_assignment):
        payload = {
            "process_id": existing_assignment["process_id"],
            "policy_ids": [existing_assignment["policy_id"]]
        }
        response = await admin_client.post("/api/v1/process-policies", json=payload)
        assert response.status_code == 409
```

```typescript
// features/policies/PolicyListPage.test.tsx
describe('PolicyListPage', () => {
  it('muestra ProgressBar por cada póliza', async () => {
    // Mock datos con percentage: 65
    await waitFor(() => {
      expect(screen.getAllByRole('progressbar').length).toBeGreaterThan(0)
    })
  })

  it('modal de asignación masiva filtra pólizas ya asignadas', async () => {
    // Abrir modal, verificar que pólizas asignadas no aparecen
  })
})
```

---

## Sprint 4 — Preguntas, Respuestas y Validación Inteligente

**Objetivo:** Implementar el flujo de registro de información por usuarios, con formularios dinámicos, auto-save y validación histórica.

### Tareas Backend

| # | Tarea | Responsable |
|---|-------|-------------|
| 4.1 | Crear modelos: `UserQuestion`, `UserAnswer` | Backend |
| 4.2 | Crear schemas Pydantic para UserQuestion y UserAnswer (incluyendo batch) | Backend |
| 4.3 | Implementar `UserQuestionService`: get, filter, update assignment, update status | Backend |
| 4.4 | Implementar `UserAnswerService`: create (individual + batch), update, prevención de duplicados | Backend |
| 4.5 | Implementar validación inteligente: comparación con respuestas del período anterior, genera `warnings[]` si diferencia > umbral | Backend |
| 4.6 | Implementar cierre automático al alcanzar 100% de completitud | Backend |
| 4.7 | Crear endpoints de user-questions (6 endpoints) | Backend |
| 4.8 | Crear endpoints de user-answers (8 endpoints) | Backend |
| 4.9 | Crear endpoints de question-options: `GET /question-options/question/{id}`, `POST /questions/batch` | Backend |

### Tareas Frontend

| # | Tarea | Responsable |
|---|-------|-------------|
| 4.10 | `FormRenderer.tsx`: componente que selecciona el input según `AnswerType` (NORMAL → text, SELECTOR → select, TABLE → grid, FILE → dropzone) | Frontend |
| 4.11 | `TextInput.tsx`, `SelectInput.tsx`, `TableInput.tsx`: componentes de respuesta por tipo, integrados con RHF | Frontend |
| 4.12 | `DiscrepancyBanner.tsx`: banner amarillo que aparece cuando `warnings[]` no vacío, muestra valor anterior y % diferencia | Frontend |
| 4.13 | Auto-save cada 30s en `localStorage` con key `draft-{questionnaireId}`, recuperación al abrir | Frontend |
| 4.14 | Indicador de completitud en tiempo real: porcentaje actualizado tras cada respuesta guardada | Frontend |
| 4.15 | Validación Zod dinámica por tipo de respuesta (función `buildAnswerSchema(answerType)`) | Frontend |
| 4.16 | Modo solo lectura cuando cuestionario está RESOLVED/CLOSED (campos disabled, banner superior) | Frontend |
| 4.17 | `useAnswers.ts`: hooks — `useUserQuestions`, `useSubmitAnswer`, `useSubmitAnswerBatch`, `useQuestionOptions` | Frontend |
| 4.18 | `FormRendererPage.tsx`: página completa de cuestionario con header (nombre + %) + body (preguntas) + footer (guardar/enviar) | Frontend |

### Pruebas — Sprint 4

| ID | Prueba | Tipo | Criterio de Aceptación |
|----|--------|------|------------------------|
| T4.1 | Enviar una respuesta individual | Integración | `POST /user-answers` → `201`, respuesta almacenada |
| T4.2 | Enviar respuestas en batch | Integración | `POST /user-answers/batch` → `201`, todas creadas |
| T4.3 | Respuesta duplicada es rechazada | Integración | Segunda respuesta en misma `user_question` + `user_assigned` → `409` |
| T4.4 | Validación inteligente detecta discrepancia | Integración | Valor muy diferente al histórico → response incluye `warnings[]` no vacío |
| T4.5 | Sin discrepancia no genera warnings | Integración | Valor igual al histórico → `warnings` vacío |
| T4.6 | Cierre automático al 100% de completitud | Integración | Última respuesta → cuestionario cambia a RESOLVED |
| T4.7 | Usuario no puede responder cuestionario CLOSED | Integración | `POST /user-answers` en cuestionario cerrado → `403` |
| T4.8 | Obtener opciones de pregunta SELECTOR | Integración | `GET /question-options/question/{id}` retorna opciones con label y valor |
| T4.9 | Frontend: FormRenderer renderiza input correcto por AnswerType | E2E | SELECTOR → `<select>`, TABLE → grid de celdas, NORMAL → `<input>` |
| T4.10 | Frontend: banner de discrepancia aparece con warnings | E2E | Al guardar respuesta con warning: banner amarillo visible debajo del campo |
| T4.11 | Frontend: barra de progreso se actualiza tras guardar | E2E | Cada respuesta incrementa el porcentaje en el header |
| T4.12 | Frontend: auto-save guarda borrador en localStorage | E2E | Tras 30s sin acción: `localStorage.getItem('draft-uuid')` no nulo |
| T4.13 | Frontend: cuestionario CLOSED muestra modo solo lectura | E2E | Todos los campos disabled, banner "solo lectura" visible |
| T4.14 | Frontend: batch submit envía todas las respuestas | E2E | Click "Enviar respuestas" → única llamada a `/user-answers/batch` |

```python
# tests/test_user_answers.py
class TestUserAnswers:
    async def test_create_answer(self, register_user_client, user_question_id):
        payload = {"user_question_id": user_question_id, "answer": "1500000", "answer_type": "NORMAL"}
        response = await register_user_client.post("/api/v1/user-answers", json=payload)
        assert response.status_code == 201

    async def test_intelligent_validation_warns(self, register_user_client, user_question_with_history):
        payload = {
            "user_question_id": user_question_with_history["id"],
            "answer": "9999999",
            "answer_type": "NORMAL"
        }
        response = await register_user_client.post("/api/v1/user-answers", json=payload)
        assert response.status_code == 201
        assert len(response.json().get("warnings", [])) > 0

    async def test_auto_close_on_completion(self, register_user_client, questionary_almost_complete):
        payload = {
            "user_question_id": questionary_almost_complete["last_question_id"],
            "answer": "Completado", "answer_type": "NORMAL"
        }
        await register_user_client.post("/api/v1/user-answers", json=payload)
        pq = await register_user_client.get(
            f"/api/v1/policy-questionnaires/by-process-policy/{questionary_almost_complete['pp_id']}"
        )
        statuses = [q["status"] for q in pq.json()]
        assert "RESOLVED" in statuses
```

```typescript
// features/questionnaires/FormRenderer.test.tsx
describe('FormRenderer', () => {
  it('renderiza TextInput para AnswerType NORMAL', () => {
    const question = mockQuestion({ answerType: 'NORMAL' })
    render(<AnswerField question={question} />)
    expect(screen.getByRole('textbox')).toBeInTheDocument()
  })

  it('renderiza Select para AnswerType SELECTOR', () => {
    const question = mockQuestion({ answerType: 'SELECTOR' })
    render(<AnswerField question={question} />)
    expect(screen.getByRole('combobox')).toBeInTheDocument()
  })

  it('muestra DiscrepancyBanner cuando hay warnings', async () => {
    // Mock mutation retorna warnings: [{ differencePercent: 25, historicalValue: '1200000' }]
    // Simular guardado
    await waitFor(() => {
      expect(screen.getByText(/Valor anterior/i)).toBeInTheDocument()
    })
  })
})
```

---

## Sprint 5 — Archivos Adjuntos y Generación de PDFs

**Objetivo:** Implementar subida/descarga de archivos con previsualización y generación de reportes PDF descargables.

### Tareas Backend

| # | Tarea | Responsable |
|---|-------|-------------|
| 5.1 | Crear modelo `Attachment` (data_file VARBINARY, preview VARBINARY, asociaciones polimórficas) | Backend |
| 5.2 | Implementar `AttachmentService`: store (multipart), download, hard-delete, thumbnail generation (Pillow 30x30) | Backend |
| 5.3 | Crear endpoints de attachments (11 endpoints) | Backend |
| 5.4 | Implementar `PDFGeneratorService`: Jinja2 template rendering + WeasyPrint HTML→PDF | Backend |
| 5.5 | Crear plantillas Jinja2: BBB (4), CYBER (5), DO (2) — 11 plantillas total | Backend |
| 5.6 | Crear endpoints de reportes PDF (11 endpoints) | Backend |
| 5.7 | Implementar registro de motivo de justificación al descargar información | Backend |

### Tareas Frontend

| # | Tarea | Responsable |
|---|-------|-------------|
| 5.8 | `FileUpload.tsx` / `Dropzone.tsx`: drag & drop con `react-dropzone`, validación MIME y tamaño, multi-archivo | Frontend |
| 5.9 | Progress bar de subida por archivo (usando `onUploadProgress` de axios) | Frontend |
| 5.10 | Thumbnail previsualización para imágenes PNG/JPG (mostrar `preview` base64 del backend) | Frontend |
| 5.11 | Ícono por tipo de archivo: PDF (rojo), Excel (verde), Word (azul), Imagen (gris) | Frontend |
| 5.12 | Lista de archivos adjuntos con botón de descarga y eliminar por fila | Frontend |
| 5.13 | `ReportsPage.tsx`: tabla de cuestionarios con botón "Generar PDF" + dropdown de tipos BBB/CYBER/DO | Frontend |
| 5.14 | Función `downloadPDF(type, questionnaireId)`: axios blob → URL.createObjectURL → `<a>` auto-click | Frontend |
| 5.15 | Estado `isGenerating` en botón PDF: spinner + texto "Generando..." mientras la petición está en vuelo | Frontend |
| 5.16 | `useAttachments.ts`: hooks — `useAttachments`, `useUploadAttachment`, `useDeleteAttachment`, `useDownloadAttachment` | Frontend |

### Pruebas — Sprint 5

| ID | Prueba | Tipo | Criterio de Aceptación |
|----|--------|------|------------------------|
| T5.1 | Subir archivo asociado a un proceso | Integración | `POST /attachments` (multipart) → `201`, archivo almacenado en BD |
| T5.2 | Subir imagen genera thumbnail 30x30 | Integración | PNG subido → campo `preview` no nulo |
| T5.3 | Descargar archivo retorna bytes correctos | Integración | `GET /attachments/download/{id}` → `200`, bytes idénticos al original |
| T5.4 | Hard-delete elimina permanentemente | Integración | `DELETE /attachments/{id}` → registro no existe en BD |
| T5.5 | Archivo no-imagen no genera thumbnail | Unitaria | `.xlsx` subido → campo `preview` es `null` |
| T5.6 | Generar PDF tipo BBB/AppendixForm | Integración | `GET /reports/appendix/{id}` → `200`, Content-Type `application/pdf`, bytes > 0 |
| T5.7 | Generar PDF tipo CYBER/CyberRiskForm | Integración | `GET /reports/cyberrisk/{id}` → `200`, PDF válido |
| T5.8 | Reporte con ID inexistente retorna 404 | Integración | `GET /reports/appendix/{id_invalido}` → `404` |
| T5.9 | Frontend: drag & drop sube archivo y muestra progreso | E2E | Arrastrar archivo → barra de progreso visible → archivo aparece en lista |
| T5.10 | Frontend: imagen subida muestra thumbnail | E2E | PNG subido → miniatura 30x30 visible en la lista de archivos |
| T5.11 | Frontend: botón "Generar PDF" muestra estado loading | E2E | Click → botón deshabilitado con spinner hasta recibir respuesta |
| T5.12 | Frontend: descarga PDF genera archivo en dispositivo | E2E | Click descarga → archivo `.pdf` descargado en el navegador |
| T5.13 | Frontend: ícono correcto por tipo de archivo | E2E | `.xlsx` → ícono verde, `.pdf` → ícono rojo, `.png` → ícono imagen |

```python
# tests/test_attachments.py
class TestAttachments:
    async def test_upload_file(self, admin_client, process_id):
        files = {"file": ("test.xlsx", b"contenido binario", "application/vnd.ms-excel")}
        data = {"process_id": process_id}
        response = await admin_client.post("/api/v1/attachments", files=files, data=data)
        assert response.status_code == 201
        assert response.json()["name"] == "test.xlsx"
        assert response.json()["preview"] is None  # No es imagen

    async def test_image_generates_thumbnail(self, admin_client, process_id, sample_png_bytes):
        files = {"file": ("foto.png", sample_png_bytes, "image/png")}
        data = {"process_id": process_id}
        response = await admin_client.post("/api/v1/attachments", files=files, data=data)
        assert response.json()["preview"] is not None

# tests/test_reports.py
class TestPDFGeneration:
    async def test_generate_appendix_pdf(self, admin_client, policy_questionary_id):
        response = await admin_client.get(f"/api/v1/reports/appendix/{policy_questionary_id}")
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/pdf"
        assert len(response.content) > 100
```

```typescript
// features/reports/ReportsPage.test.tsx
describe('ReportsPage', () => {
  it('botón Generar PDF queda en estado loading durante la petición', async () => {
    const user = userEvent.setup()
    render(<ReportsPage />)
    const btn = await screen.findByRole('button', { name: /Generar PDF/i })
    await user.click(btn)
    expect(screen.getByText(/Generando/i)).toBeInTheDocument()
  })
})
```

---

## Sprint 6 — Módulo de Siniestros

**Objetivo:** Implementar CRUD completo de siniestros con máquina de estados, timeline visual, comentarios y asignación de proveedor.

### Tareas Backend

| # | Tarea | Responsable |
|---|-------|-------------|
| 6.1 | Crear modelos: `Sinister`, `SinisterAttachment`, `SinisterComment`, `SinisterStatusHistory` | Backend |
| 6.2 | Crear schemas Pydantic para Sinister (Create, Update, Response, Filter) | Backend |
| 6.3 | Implementar `SinisterService`: create (genera código POXXXX/SOXXXX), update, status change, assign provider | Backend |
| 6.4 | Implementar generación automática de código secuencial (PO0001, PO0002... / SO0001, SO0002...) | Backend |
| 6.5 | Implementar máquina de estados: OPEN → PENDING → SENT → CLOSED → PAID | Backend |
| 6.6 | Implementar `SinisterStatusHistory`: registro automático de cada cambio de estado | Backend |
| 6.7 | Implementar `SinisterComment`: agregar/listar comentarios | Backend |
| 6.8 | Crear endpoints de siniestros (10 endpoints) | Backend |
| 6.9 | Implementar validación de monto umbral (`SINISTER_AMOUNT_THRESHOLD`) | Backend |

### Tareas Frontend

| # | Tarea | Responsable |
|---|-------|-------------|
| 6.10 | `SinisterListPage.tsx`: DataTable con filtros (tipo PO/SO, estado, año), búsqueda, paginación en URL | Frontend |
| 6.11 | `SinisterFormPage.tsx`: formulario diferenciado PO vs SO usando `watch('type')` de RHF para mostrar campos condicionales | Frontend |
| 6.12 | `SinisterDetailPage.tsx`: header con datos + `SinisterTimeline` + selector de estado (según rol) + sección comentarios | Frontend |
| 6.13 | `SinisterTimeline.tsx`: componente visual de la línea de tiempo de estados con fechas y estado actual resaltado | Frontend |
| 6.14 | Panel de comentarios: lista con avatar + nombre + fecha + texto; input para agregar nuevo comentario | Frontend |
| 6.15 | Selector de proveedor con búsqueda (`Combobox`): búsqueda debounced 300ms sobre `/providers` | Frontend |
| 6.16 | Validación de transición de estado por rol: botón "Cambiar estado" oculto para roles sin permiso | Frontend |
| 6.17 | `useSinisters.ts`: hooks — `useSinisters`, `useSinister`, `useCreateSinister`, `useChangeSinisterStatus`, `useAddComment`, `useAssignProvider` | Frontend |
| 6.18 | `SinisterStatusBadge.tsx`: variante del StatusBadge para estados de siniestros (OPEN, PENDING, SENT, CLOSED, PAID) | Frontend |

### Pruebas — Sprint 6

| ID | Prueba | Tipo | Criterio de Aceptación |
|----|--------|------|------------------------|
| T6.1 | Crear siniestro tipo PO genera código POXXXX | Integración | `POST /sinisters` type=PO → `201`, `sinister_code` = `PO0001` |
| T6.2 | Crear siniestro tipo SO genera código SOXXXX | Integración | `POST /sinisters` type=SO → `201`, `sinister_code` = `SO0001` |
| T6.3 | Códigos secuenciales son consecutivos | Integración | Segundo PO → `PO0002`, tercer PO → `PO0003` |
| T6.4 | Transición OPEN → PENDING válida | Integración | `PUT /sinisters/{id}/status` body=PENDING → `200` |
| T6.5 | Transición OPEN → CLOSED inválida (salto de estado) | Integración | `PUT /sinisters/{id}/status` body=CLOSED → `400` |
| T6.6 | Transición PAID → OPEN inválida (retroceso) | Integración | `400 Bad Request` |
| T6.7 | Cambio de estado crea registro en historial | Integración | Nueva entrada en `sinister_status_history` |
| T6.8 | Asignar proveedor a siniestro | Integración | `PUT /sinisters/{id}/assign` → `200`, `provider_id` actualizado |
| T6.9 | Agregar comentario al siniestro | Integración | `POST /sinisters/{id}/comments` → `201` |
| T6.10 | Solo Admin/SuperAdmin pueden cerrar siniestro | Integración | RegisterUser → `PUT /status` body=CLOSED → `403` |
| T6.11 | Monto bajo umbral devuelve flag informativo | Unitaria | PO con amount < threshold → `below_threshold: true` en response |
| T6.12 | Frontend: formulario PO muestra campos de PO, SO muestra campos de SO | E2E | Seleccionar tipo → campos condicionales correctos visibles |
| T6.13 | Frontend: timeline muestra historial de estados con fechas | E2E | Detalle del siniestro muestra línea de tiempo con estados completados |
| T6.14 | Frontend: comentario se agrega y aparece en la lista | E2E | Escribir comentario → click "Agregar" → aparece en panel sin reload |

```python
# tests/test_sinisters.py
class TestSinisterCreation:
    async def test_create_po_generates_code(self, admin_client):
        payload = {"type": "PO", "description": "Pérdida en caja", "amount": 5000.00, "subsidiary_id": "uuid-sub"}
        response = await admin_client.post("/api/v1/sinisters", json=payload)
        assert response.status_code == 201
        assert response.json()["sinister_code"].startswith("PO")
        assert response.json()["status"] == "OPEN"

class TestSinisterStateMachine:
    async def test_valid_transition(self, admin_client, open_sinister_id):
        response = await admin_client.put(
            f"/api/v1/sinisters/{open_sinister_id}/status", json={"status": "PENDING"}
        )
        assert response.status_code == 200

    async def test_invalid_skip_transition(self, admin_client, open_sinister_id):
        response = await admin_client.put(
            f"/api/v1/sinisters/{open_sinister_id}/status", json={"status": "CLOSED"}
        )
        assert response.status_code == 400
```

```typescript
// features/sinisters/SinisterFormPage.test.tsx
describe('SinisterFormPage', () => {
  it('muestra campos de PO al seleccionar tipo PO', async () => {
    const user = userEvent.setup()
    render(<SinisterFormPage />)
    await user.selectOptions(screen.getByLabelText(/Tipo/i), 'PO')
    expect(screen.getByLabelText(/Área afectada/i)).toBeInTheDocument()
    expect(screen.queryByLabelText(/Tipo de activo/i)).not.toBeInTheDocument()
  })

  it('muestra campos de SO al seleccionar tipo SO', async () => {
    const user = userEvent.setup()
    render(<SinisterFormPage />)
    await user.selectOptions(screen.getByLabelText(/Tipo/i), 'SO')
    expect(screen.getByLabelText(/Tipo de activo/i)).toBeInTheDocument()
  })
})
```

---

## Sprint 7 — Proveedores, Notificaciones y Tareas Programadas

**Objetivo:** Implementar gestión de proveedores con contactos, notificaciones por email y tareas Celery Beat.

### Tareas Backend

| # | Tarea | Responsable |
|---|-------|-------------|
| 7.1 | Crear modelos: `Provider`, `ProviderContact` | Backend |
| 7.2 | Implementar `ProviderService`: CRUD, agregar/listar contactos | Backend |
| 7.3 | Crear endpoints de proveedores (6 endpoints) | Backend |
| 7.4 | Implementar `EmailService` con fastapi-mail (aiosmtplib) | Backend |
| 7.5 | Crear endpoints de email: `GET /email/test`, `POST /email/send` | Backend |
| 7.6 | Implementar notificación automática al asignar siniestro a proveedor | Backend |
| 7.7 | Configurar Celery Beat con schedule de 4 tareas programadas | Backend |
| 7.8 | Implementar tarea: alerta de expiración de proceso (7, 3, 1 días) | Backend |
| 7.9 | Implementar tarea: notificación de proceso expirado (1-5 días) | Backend |
| 7.10 | Implementar tarea: alerta de expiración de póliza (90, 60, 30, 7, 1 días) | Backend |
| 7.11 | Implementar tarea: notificación de póliza vencida | Backend |
| 7.12 | Implementar toggles de activación/desactivación por tarea via env vars | Backend |

### Tareas Frontend

| # | Tarea | Responsable |
|---|-------|-------------|
| 7.13 | `ProviderListPage.tsx`: tabla de proveedores con nombre, RUC, email, estado (activo/inactivo) | Frontend |
| 7.14 | `ProviderFormPage.tsx`: formulario RHF + Zod (nombre, RUC 13 dígitos, email, teléfono, dirección) | Frontend |
| 7.15 | `ProviderDetailPage.tsx`: datos del proveedor + tabla de contactos + lista de siniestros asignados | Frontend |
| 7.16 | Tabla de contactos editable inline: click en celda para editar nombre/email/teléfono/rol sin modal | Frontend |
| 7.17 | Modal "Agregar Contacto": formulario con campos name, email, phone, role; validación email | Frontend |
| 7.18 | Siniestros del proveedor: lista compacta de siniestros vinculados con StatusBadge y link al detalle | Frontend |
| 7.19 | `useProviders.ts`: hooks — `useProviders`, `useProvider`, `useCreateProvider`, `useUpdateProvider`, `useDeleteProvider`, `useAddProviderContact` | Frontend |
| 7.20 | Validación schema Zod para proveedor y contacto con mensajes en español | Frontend |

### Pruebas — Sprint 7

| ID | Prueba | Tipo | Criterio de Aceptación |
|----|--------|------|------------------------|
| T7.1 | Crear proveedor con datos válidos | Integración | `POST /providers` → `201`, proveedor creado |
| T7.2 | Crear proveedor con RUC inválido | Integración | RUC ≠ 13 dígitos → `422` |
| T7.3 | Agregar contacto a proveedor | Integración | `POST /providers/{id}/contacts` → `201`, contacto agregado |
| T7.4 | Obtener proveedor con contactos | Integración | `GET /providers/{id}` retorna proveedor + array de contactos |
| T7.5 | Soft-delete de proveedor | Integración | `DELETE /providers/{id}` → `200`, `is_active=False` |
| T7.6 | Enviar email de prueba | Integración | `GET /email/test` → `200`, email recibido en MailHog dev |
| T7.7 | Asignar siniestro a proveedor envía notificación | Integración | `PUT /sinisters/{id}/assign` → verificar email enviado |
| T7.8 | Tarea: alerta de expiración a 7 días | Unitaria | Proceso con `end_date` en 7 días → función genera email |
| T7.9 | Tarea: no alerta si proceso ya cerrado | Unitaria | Proceso CLOSED con `end_date` en 3 días → no genera email |
| T7.10 | Toggle global desactiva todas las tareas | Unitaria | `SCHEDULER_GLOBAL_ENABLED=false` → ninguna tarea ejecuta |
| T7.11 | Toggle individual desactiva tarea específica | Unitaria | `PROCESS_EXPIRATION_ENABLED=false` → solo esa tarea no ejecuta |
| T7.12 | Frontend: CRUD de proveedor funciona E2E | E2E | Crear, editar, ver detalle, eliminar proveedor |
| T7.13 | Frontend: tabla de contactos permite edición inline | E2E | Click en celda → input editable → Tab/Enter guarda cambio |
| T7.14 | Frontend: validación RUC muestra mensaje de error | E2E | Escribir 12 dígitos → "RUC debe tener 13 dígitos" bajo el campo |

```python
# tests/test_providers.py
class TestProviders:
    async def test_create_provider(self, admin_client):
        payload = {"name": "Seguros Ecuador", "ruc": "1790123456001", "email": "contacto@segurosecuador.com"}
        response = await admin_client.post("/api/v1/providers", json=payload)
        assert response.status_code == 201

    async def test_add_contact(self, admin_client, provider_id):
        payload = {"name": "María López", "email": "maria@segurosecuador.com", "role": "Gerente"}
        response = await admin_client.post(f"/api/v1/providers/{provider_id}/contacts", json=payload)
        assert response.status_code == 201

# tests/test_scheduled_tasks.py
class TestScheduledTasks:
    def test_process_expiration_warning_7_days(self, db_session):
        from app.tasks.notifications import process_expiration_warning
        process = create_test_process(db_session, end_date=datetime.utcnow() + timedelta(days=7))
        emails = process_expiration_warning()
        assert len(emails) == 1
        assert "7 días" in emails[0]["body"]

    def test_no_alert_for_closed_process(self, db_session):
        from app.tasks.notifications import process_expiration_warning
        process = create_test_process(
            db_session, end_date=datetime.utcnow() + timedelta(days=3), status="CLOSED"
        )
        emails = process_expiration_warning()
        assert len(emails) == 0
```

```typescript
// features/providers/ProviderFormPage.test.tsx
describe('ProviderFormPage', () => {
  it('valida RUC de 13 dígitos', async () => {
    const user = userEvent.setup()
    render(<ProviderFormPage />)
    await user.type(screen.getByLabelText(/RUC/i), '123456789012') // 12 dígitos
    await user.click(screen.getByRole('button', { name: /Guardar/i }))
    expect(await screen.findByText(/RUC debe tener 13 dígitos/i)).toBeInTheDocument()
  })
})
```

---

## Sprint 8 — Reportes, Auditoría y Frontend Avanzado

**Objetivo:** Implementar reportes exportables, sistema de auditoría, dashboard con KPIs y funcionalidades avanzadas del frontend.

### Tareas Backend

| # | Tarea | Responsable |
|---|-------|-------------|
| 8.1 | Implementar `AuditMiddleware`: intercepta POST/PUT/PATCH/DELETE exitosos y registra en `audit_history` | Backend |
| 8.2 | Crear modelo `AuditHistory` y endpoints de auditoría (6 endpoints) | Backend |
| 8.3 | Implementar reporte de siniestros con filtros (año, mes, tipo, proveedor) — `GET /sinisters/reports/filter` | Backend |
| 8.4 | Implementar exportación de reportes de siniestros: PDF, Excel (`openpyxl`), CSV | Backend |
| 8.5 | Implementar acciones de proceso: `POST /process-actions` (REOPEN/CLOSED con cascada completa) | Backend |
| 8.6 | Implementar cascada de estado: Process → ProcessPolicy → PolicyQuestionary → UserQuestion → UserAnswer | Backend |
| 8.7 | Implementar procesamiento Excel multi-riesgos (upload + validación + agrupación asíncrona Celery) | Backend |
| 8.8 | Implementar endpoint de métricas del dashboard: `GET /dashboard/metrics` | Backend |

### Tareas Frontend

| # | Tarea | Responsable |
|---|-------|-------------|
| 8.9 | `DashboardPage.tsx`: 4 tarjetas KPI (procesos activos, pólizas por vencer, siniestros abiertos, % completitud promedio) | Frontend |
| 8.10 | Tabla de procesos recientes en dashboard (5 filas, no paginada, con StatusBadge y ProgressBar) | Frontend |
| 8.11 | Accesos rápidos en dashboard: botones con íconos a las acciones más frecuentes | Frontend |
| 8.12 | `AuditPage.tsx`: tabla paginada de audit_history con filtros (entidad, acción, rango de fechas) | Frontend |
| 8.13 | Modal de detalle de entrada de auditoría: muestra JSON del request_data formateado | Frontend |
| 8.14 | `ReportsPage.tsx` ampliado: sección de siniestros con filtros (año, mes, tipo, proveedor) + botones exportar Excel/CSV/PDF | Frontend |
| 8.15 | `BulkUploadPage.tsx`: Dropzone Excel multi-riesgos + tabla previsualización + validación de estructura + importación | Frontend |
| 8.16 | Botones de exportación: `downloadBlob(url, filename)` reutilizable para Excel/CSV/PDF | Frontend |
| 8.17 | `useDashboard.ts`: `useDashboardMetrics()` con `staleTime: 2 * 60 * 1000` | Frontend |
| 8.18 | `useAudit.ts`: hooks — `useAuditLog(filters)` con paginación y filtros en URL | Frontend |

### Pruebas — Sprint 8

| ID | Prueba | Tipo | Criterio de Aceptación |
|----|--------|------|------------------------|
| T8.1 | Middleware registra operación POST exitosa | Integración | `POST /processes` → `audit_history` contiene entrada con action=CREATE |
| T8.2 | Middleware no registra en operaciones GET | Integración | `GET /processes` → no crea entrada en audit_history |
| T8.3 | Middleware no registra en operaciones fallidas (4xx) | Integración | `POST /processes` con datos inválidos (422) → no crea entrada |
| T8.4 | Consultar auditoría por entidad | Integración | `GET /audit/entity/Process` retorna historial de procesos |
| T8.5 | Consultar auditoría por rango de fechas | Integración | `GET /audit/date-range?from=X&to=Y` retorna entradas en rango |
| T8.6 | Acción REOPEN propaga cascada completa | Integración | `POST /process-actions` REOPEN → Process, ProcessPolicies, PolicyQuestionnaires, UserQuestions, UserAnswers vuelven a ACTIVE |
| T8.7 | Acción CLOSED propaga cascada completa | Integración | Toda la jerarquía cambia a CLOSED |
| T8.8 | Reporte siniestros filtrado por año y tipo | Integración | `GET /sinisters/reports/filter?year=2025&type=PO` → solo PO de 2025 |
| T8.9 | Exportar reporte a Excel | Integración | `GET /sinisters/reports/export?format=xlsx` → Content-Type xlsx, archivo válido |
| T8.10 | Exportar reporte a CSV | Integración | `GET /sinisters/reports/export?format=csv` → Content-Type csv |
| T8.11 | Upload Excel multi-riesgos formato válido | Integración | `POST` con Excel válido → `202 Accepted`, tarea Celery en cola |
| T8.12 | Upload Excel multi-riesgos formato inválido | Integración | `POST` con Excel sin columnas requeridas → `400` con detalle |
| T8.13 | Endpoint métricas dashboard retorna datos correctos | Integración | `GET /dashboard/metrics` → `{ activeProcesses, policiesExpiringSoon, openSinisters, averageCompletion }` |
| T8.14 | Frontend: dashboard muestra KPIs con datos reales | E2E | Dashboard carga y muestra conteos correctos de procesos y siniestros |
| T8.15 | Frontend: exportar siniestros descarga archivo Excel | E2E | Click "Exportar Excel" → descarga archivo `.xlsx` |
| T8.16 | Frontend: tabla de auditoría filtra por entidad | E2E | Seleccionar "Process" en filtro → solo filas de Process visibles |

```python
# tests/test_audit.py
class TestAuditMiddleware:
    async def test_post_creates_audit_entry(self, admin_client, db_session):
        await admin_client.post("/api/v1/processes", json={
            "name": "Audit Test", "start_date": "2025-01-01", "end_date": "2025-12-31"
        })
        from app.models.audit_history import AuditHistory
        from sqlalchemy import select
        entries = await db_session.execute(
            select(AuditHistory).where(AuditHistory.entity_name == "Process")
        )
        assert len(entries.scalars().all()) >= 1

    async def test_get_no_audit(self, admin_client, db_session):
        count_before = await count_audit_entries(db_session)
        await admin_client.get("/api/v1/processes")
        count_after = await count_audit_entries(db_session)
        assert count_after == count_before

# tests/test_cascade.py
class TestCascadeActions:
    async def test_reopen_cascade(self, admin_client, closed_process_hierarchy):
        process_id = closed_process_hierarchy["process_id"]
        response = await admin_client.post("/api/v1/process-actions", json={
            "process_id": process_id, "action": "REOPEN"
        })
        assert response.status_code == 200
        process = await admin_client.get(f"/api/v1/processes/{process_id}")
        assert process.json()["status"] == "ACTIVE"
        pps = await admin_client.get(f"/api/v1/process-policies/filter?process_id={process_id}")
        for pp in pps.json()["items"]:
            assert pp["status"] == "ACTIVE"
```

```typescript
// features/dashboard/DashboardPage.test.tsx
describe('DashboardPage', () => {
  it('muestra 4 tarjetas KPI', async () => {
    // Mock useDashboardMetrics retorna datos de ejemplo
    render(<DashboardPage />)
    await waitFor(() => {
      expect(screen.getByText(/Procesos Activos/i)).toBeInTheDocument()
      expect(screen.getByText(/Pólizas por Vencer/i)).toBeInTheDocument()
      expect(screen.getByText(/Siniestros Abiertos/i)).toBeInTheDocument()
      expect(screen.getByText(/Completitud Promedio/i)).toBeInTheDocument()
    })
  })
})

// features/audit/AuditPage.test.tsx
describe('AuditPage', () => {
  it('filtra por entidad al seleccionar en dropdown', async () => {
    const user = userEvent.setup()
    render(<AuditPage />)
    await user.selectOptions(screen.getByLabelText(/Entidad/i), 'Process')
    await waitFor(() => {
      // Verificar que la query se actualiza con entity=Process
      expect(mockUseAuditLog).toHaveBeenCalledWith(
        expect.objectContaining({ entity: 'Process' })
      )
    })
  })
})
```

---

## Sprint 9 — Integración, QA y Despliegue

**Objetivo:** Pruebas E2E completas de flujos críticos, auditoría de accesibilidad, optimización de rendimiento, Docker multi-stage y preparación para producción.

### Tareas Backend

| # | Tarea | Responsable |
|---|-------|-------------|
| 9.1 | Optimizar consultas N+1 con `selectinload` / `joinedload` en SQLAlchemy | Backend |
| 9.2 | Agregar índices en SQL Server: `processes(status, end_date)`, `sinisters(type, status, created_at)` | Backend |
| 9.3 | Configurar Uvicorn con `workers=4` en Dockerfile de producción | DevOps |
| 9.4 | Crear script de seeding de datos iniciales (catálogos, usuarios de prueba) | Backend |
| 9.5 | Documentar todos los endpoints en Swagger con ejemplos de request/response | Backend |
| 9.6 | Pruebas de seguridad: inyección SQL, tokens expirados, RBAC completo | Seguridad |
| 9.7 | Preparar runbook de despliegue y rollback | DevOps |

### Tareas Frontend

| # | Tarea | Responsable |
|---|-------|-------------|
| 9.8 | Pruebas E2E Playwright: flujo login → crear proceso → asignar póliza → asignar cuestionario → completar formulario → generar PDF | QA / Frontend |
| 9.9 | Pruebas E2E Playwright: flujo siniestro → asignar proveedor → cambiar estados → agregar comentario → cerrar → pagar | QA / Frontend |
| 9.10 | Auditoría de accesibilidad con `axe-core`: cada página principal debe pasar sin violaciones críticas | Frontend |
| 9.11 | Lighthouse audit: score > 85 en Performance, Accessibility, Best Practices | Frontend |
| 9.12 | Dockerfile frontend multi-stage: `node:20-alpine` (build) → `nginx:alpine` (serve) | DevOps |
| 9.13 | Configurar Nginx: gzip, cache de assets estáticos (1 año), `try_files` para SPA routing | DevOps |
| 9.14 | Variables de entorno frontend documentadas: `VITE_API_URL`, `VITE_APP_VERSION` | DevOps |
| 9.15 | Checklist de go-live: CORS, JWT_SECRET, DATABASE_URL, OIDC credenciales, HTTPS, backups BD | DevOps |

### Pruebas — Sprint 9

| ID | Prueba | Tipo | Criterio de Aceptación |
|----|--------|------|------------------------|
| T9.1 | Flujo completo de pólizas E2E | E2E | Admin crea proceso → asigna pólizas → asigna cuestionarios → usuario responde → 100% completitud → genera PDF → descarga exitosa |
| T9.2 | Flujo completo de siniestros E2E | E2E | Admin crea siniestro PO → asigna proveedor (email enviado) → comentario → admin cierra → admin marca pagado → historial completo |
| T9.3 | Rendimiento: CRUD < 500ms | Carga | 100 requests concurrentes a `GET /processes` → P95 < 500ms |
| T9.4 | Rendimiento: PDF < 5s | Carga | Generación de PDF con cuestionario de 50 preguntas → tiempo < 5s |
| T9.5 | Seguridad: tokens expirados → 401 | Seguridad | Request con JWT expirado → `401`, sin filtración de información |
| T9.6 | Seguridad: inyección SQL | Seguridad | `?name='; DROP TABLE--` → `422` o resultado vacío, sin error de BD |
| T9.7 | Seguridad: XSS en comentarios | Seguridad | `<script>alert(1)</script>` → se almacena escapado, no ejecuta |
| T9.8 | Seguridad: RBAC completo | Seguridad | Cada endpoint validado con todos los roles |
| T9.9 | Concurrencia: respuestas simultáneas | Carga | 10 usuarios respondiendo el mismo cuestionario → sin duplicados |
| T9.10 | Notificaciones: email de expiración E2E | E2E | Proceso a 1 día de expirar → Celery ejecuta → email en MailHog |
| T9.11 | Cascada: cierre de proceso completo | E2E | Cerrar proceso con 3 pólizas, 5 cuestionarios, 100 preguntas → toda la jerarquía CLOSED |
| T9.12 | Accesibilidad: sin violaciones críticas axe-core | Accesibilidad | `axe.run()` en cada página principal → 0 violations de nivel crítico |
| T9.13 | Lighthouse: score > 85 | Performance | `lighthouse --output json` → performance > 85, accessibility > 90 |
| T9.14 | Responsive: usabilidad en mobile | E2E | Viewport 375px → tablas colapsan a cards, formularios usables |
| T9.15 | UAT: flujo de usuario de registro | Aceptación | Usuario del banco completa cuestionario sin asistencia técnica |
| T9.16 | UAT: flujo de proveedor | Aceptación | Proveedor accede, ve siniestros asignados, agrega comentarios |

```python
# tests/test_e2e_full_flow.py
class TestFullPolicyFlow:
    async def test_complete_policy_lifecycle(self, admin_client, register_user_client):
        # 1. Crear proceso
        process = await admin_client.post("/api/v1/processes", json={
            "name": "Revisión Anual 2025", "start_date": "2025-01-01", "end_date": "2025-12-31"
        })
        process_id = process.json()["id"]

        # 2. Asignar póliza
        policies = await admin_client.get("/api/v1/policies")
        policy_id = policies.json()[0]["id"]
        pp = await admin_client.post("/api/v1/process-policies", json={
            "process_id": process_id, "policy_ids": [policy_id]
        })
        pp_id = pp.json()[0]["id"]

        # 3. Asignar cuestionario
        questionnaires = await admin_client.get(f"/api/v1/questionnaires/by-policy/{policy_id}")
        q_id = questionnaires.json()[0]["id"]
        pq = await admin_client.post("/api/v1/policy-questionnaires/assign-single", json={
            "process_policy_id": pp_id, "questionary_id": q_id
        })
        pq_id = pq.json()["id"]

        # 4. Esperar creación asíncrona de UserQuestions
        import asyncio
        await asyncio.sleep(2)

        # 5. Responder todas las preguntas en batch
        questions = await register_user_client.get(
            f"/api/v1/user-questions/policy-questionary/{pq_id}"
        )
        answers = [
            {"user_question_id": q["id"], "answer": "Respuesta test", "answer_type": "NORMAL"}
            for q in questions.json()
        ]
        await register_user_client.post("/api/v1/user-answers/batch", json=answers)

        # 6. Verificar completitud 100%
        stats = await admin_client.get(f"/api/v1/policy-questionnaires/{pq_id}/user-questions/stats")
        assert stats.json()["percentage"] == 100

        # 7. Generar PDF
        pdf = await admin_client.get(f"/api/v1/reports/{pq_id}")
        assert pdf.status_code == 200
        assert pdf.headers["content-type"] == "application/pdf"
```

```typescript
// tests/e2e/policy-flow.spec.ts (Playwright)
import { test, expect } from '@playwright/test'

test('flujo completo: login → proceso → póliza → cuestionario → respuestas → PDF', async ({ page }) => {
  // 1. Login
  await page.goto('/login')
  // Simular callback OIDC con token de prueba
  await page.goto('/auth/callback?token=MOCK_JWT_TOKEN')
  await expect(page).toHaveURL('/')

  // 2. Navegar a Procesos
  await page.click('text=Procesos')
  await expect(page).toHaveURL('/processes')

  // 3. Crear proceso
  await page.click('text=Nuevo Proceso')
  await page.fill('[name="name"]', 'Revisión E2E 2025')
  await page.fill('[name="startDate"]', '2025-01-01')
  await page.fill('[name="endDate"]', '2025-12-31')
  await page.click('button[type="submit"]')
  await expect(page.locator('text=Proceso creado exitosamente')).toBeVisible()

  // 4. Verificar que el proceso aparece en la tabla
  await expect(page.locator('text=Revisión E2E 2025')).toBeVisible()

  // 5. Navegar a pólizas del proceso
  await page.click('text=Revisión E2E 2025')
  await page.click('text=Pólizas')

  // 6. Asignar póliza
  await page.click('text=Asignar Pólizas')
  await page.check('[data-testid="policy-checkbox-0"]')
  await page.click('text=Asignar 1 póliza')
  await expect(page.locator('[role="status"]')).toBeVisible()

  // 7. Ir a cuestionarios y generar PDF
  await page.click('text=Ver cuestionarios')
  await page.click('text=Generar PDF')
  const download = await page.waitForEvent('download')
  expect(download.suggestedFilename()).toMatch(/\.pdf$/)
})

// tests/e2e/accessibility.spec.ts
import { test, expect } from '@playwright/test'
import AxeBuilder from '@axe-core/playwright'

test('Dashboard no tiene violaciones de accesibilidad críticas', async ({ page }) => {
  await page.goto('/')
  const results = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa'])
    .analyze()
  const criticalViolations = results.violations.filter(v => v.impact === 'critical')
  expect(criticalViolations).toHaveLength(0)
})
```

### Checklist de Go-Live

| Item | Responsable | Verificación |
|---|---|---|
| `JWT_SECRET` con valor fuerte (>= 32 chars aleatorios) | DevOps | `openssl rand -hex 32` |
| `ENCRYPTION_KEY` configurado en producción | DevOps | Variable presente en `.env` |
| `DATABASE_URL` apunta a BD de producción | DevOps | Conexión verificada con `alembic upgrade head` |
| `OIDC_CLIENT_ID` / `OIDC_CLIENT_SECRET` de Azure AD prod | DevOps | Flujo OIDC probado en staging |
| `CORS_ALLOWED_ORIGINS` solo incluye dominio de producción | DevOps | No incluye `localhost` |
| HTTPS configurado en Nginx (certificado TLS) | DevOps | `curl -I https://sps-bi.bancointer.com` → 200 |
| Backup de BD configurado y probado | DevOps | Restore de backup exitoso en entorno aislado |
| `DEBUG=false` en producción | DevOps | No se exponen stacktraces en errores 500 |
| Usuarios iniciales sincronizados desde Azure AD | Backend | `POST /settings/sync-azure-ad-users` ejecutado |
| Catálogos (pólizas, cuestionarios, preguntas) cargados | Backend | Script de seeding ejecutado |
| Lighthouse score > 85 en URL de producción | Frontend | `npx lighthouse https://sps-bi.bancointer.com` |
| Monitoreo de errores configurado (Sentry o similar) | DevOps | Errores de producción llegan a dashboard de alertas |

---

## Resumen de Métricas de Pruebas

| Sprint | Unitarias | Integración | E2E | Total |
|--------|-----------|-------------|-----|-------|
| Sprint 0 | 1 | 3 | 2 | **7** |
| Sprint 1 | 4 | 7 | 4 | **15** (acum. 22) |
| Sprint 2 | 2 | 8 | 5 | **15** (acum. 37) |
| Sprint 3 | 1 | 8 | 4 | **13** (acum. 50) |
| Sprint 4 | 0 | 8 | 6 | **14** (acum. 64) |
| Sprint 5 | 1 | 8 | 4 | **13** (acum. 77) |
| Sprint 6 | 1 | 10 | 3 | **14** (acum. 91) |
| Sprint 7 | 4 | 7 | 3 | **14** (acum. 105) |
| Sprint 8 | 0 | 11 | 5 | **16** (acum. 121) |
| Sprint 9 | 0 | 2 | 14 | **16** (acum. 137) |
| **Total** | **14** | **72** | **50** | **137** |

---

## Herramientas de Testing

| Herramienta | Uso |
|-------------|-----|
| **pytest** + **httpx** (AsyncClient) | Tests unitarios e integración del backend |
| **Vitest** + **React Testing Library** | Tests unitarios de componentes React |
| **Playwright** | Tests E2E del frontend (flujos críticos) |
| **@axe-core/playwright** | Auditoría de accesibilidad automatizada |
| **Locust** o **k6** | Tests de carga y rendimiento |
| **MailHog** | Servidor SMTP mock para verificar emails en dev |
| **pytest-celery** | Testing de tareas Celery |
| **Factory Boy** | Generación de datos de prueba (fixtures) |
| **Lighthouse CI** | Auditoría de performance en CI/CD |

---

## Criterios de Definition of Done (DoD)

Cada sprint se considera completado cuando:

1. Todas las tareas del sprint están implementadas
2. Todas las pruebas del sprint pasan (verde)
3. Cobertura de código backend >= 80%
4. Sin errores críticos o bloqueantes abiertos
5. Code review aprobado por al menos un par
6. Documentación de API actualizada en Swagger
7. Demo exitosa al Product Owner
8. Frontend: sin violaciones axe-core de nivel crítico en páginas del sprint
9. Frontend: filtros de listados persisten correctamente en URL

---

## Dependencias entre Sprints

```
Sprint 0 (Infraestructura)
    │
    ├── Sprint 1 (Auth + Usuarios) ──────────────────────┐
    │       │                                             │
    │       ├── Sprint 2 (Procesos)                       │
    │       │       │                                     │
    │       │       └── Sprint 3 (Proceso-Póliza)         │
    │       │               │                             │
    │       │               └── Sprint 4 (Preguntas)      │
    │       │                       │                     │
    │       │                       └── Sprint 5 (Adjuntos + PDF)
    │       │                                             │
    │       └── Sprint 6 (Siniestros) ◄───────────────────┘
    │               │
    │               └── Sprint 7 (Proveedores + Notificaciones)
    │
    └── Sprint 8 (Reportes + Auditoría + UI Avanzado) ◄── depende de Sprints 1-7
            │
            └── Sprint 9 (Integración + QA + Deploy)
```

> **Nota:** Los sprints 6 y 7 (Siniestros y Proveedores) pueden ejecutarse en paralelo con los sprints 3-5 (Pólizas) si se dispone de dos equipos de desarrollo, ya que comparten únicamente la dependencia del Sprint 1 (Autenticación).
