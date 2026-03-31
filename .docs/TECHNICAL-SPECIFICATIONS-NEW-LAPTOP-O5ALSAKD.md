# Especificaciones Técnicas — SPS-BI (Sistema de Gestión de Pólizas y Siniestros)

> Plataforma de gestión de pólizas de seguros y siniestros para Banco Internacional.
> **Stack:** Python 3.11+ · FastAPI · React 18+ · SQL Server · OIDC (OpenID Connect) / JWT · Docker

---

## Tabla de Contenidos

1. [Visión General del Sistema](#1-visión-general-del-sistema)
2. [Jerarquía de Entidades](#2-jerarquía-de-entidades)
3. [Flujos de Negocio](#3-flujos-de-negocio)
4. [Flujo de Autenticación y Autorización](#4-flujo-de-autenticación-y-autorización)
5. [Catálogo de Endpoints de la API](#5-catálogo-de-endpoints-de-la-api)
6. [Especificaciones Frontend — Arquitectura](#6-especificaciones-frontend--arquitectura)
7. [Especificaciones Funcionales Frontend por Módulo](#7-especificaciones-funcionales-frontend-por-módulo)
8. [Componentes UI Compartidos](#8-componentes-ui-compartidos)
9. [Patrones UX — Mejores Prácticas Aplicadas](#9-patrones-ux--mejores-prácticas-aplicadas)
10. [Tipos TypeScript (Interfaces)](#10-tipos-typescript-interfaces)
11. [Servicios API — axios y TanStack Query](#11-servicios-api--axios-y-tanstack-query)
12. [Tareas Programadas](#12-tareas-programadas)
13. [Aspectos Transversales](#13-aspectos-transversales)
14. [Resumen de Configuración](#14-resumen-de-configuración)
15. [Enums y Modelo de Estados](#15-enums-y-modelo-de-estados)

---

## 1. Visión General del Sistema

### 1.1 Diagrama de Arquitectura

```
┌──────────────────┐   OIDC / OAuth 2.0  ┌───────────────────────┐      JWT Bearer       ┌──────────────────┐
│   Azure AD /     │◄────────────────────►│   FastAPI Backend     │◄──────────────────────│  React Frontend  │
│   Entra ID (IdP) │                      │   (Uvicorn + Docker)  │                       │  (Vite + Nginx)  │
└──────────────────┘                      └──────────┬────────────┘                       └──────────────────┘
                                                     │                                           :5173 (dev)
                                          ┌──────────▼────────────┐                              :80 (prod)
                                          │      SQL Server       │
                                          │     (bipolizas)       │
                                          └──────────┬────────────┘
                                                     │
                                          ┌──────────▼────────────┐
                                          │    Celery Workers     │
                                          │  (Redis como broker)  │
                                          └───────────────────────┘
```

### 1.2 Stack Tecnológico Actualizado

| Componente | Tecnología Anterior (Legacy) | Tecnología Nueva |
|---|---|---|
| **Lenguaje Backend** | Java 8 | **Python 3.11+** |
| **Framework Backend** | Spring Boot 2.7.18 | **FastAPI 0.110+** |
| **ORM** | Spring Data JPA + Hibernate | **SQLAlchemy 2.0 + Alembic** |
| **Autenticación (IdP)** | SAML 2.0 via Azure AD | **OIDC via Azure AD / Entra ID** |
| **Autenticación (API)** | JWT (HS256, JJWT) | **JWT (HS256, python-jose)** |
| **Mapeo de Datos** | MapStruct + Lombok | **Pydantic v2** |
| **Generación de PDF** | Thymeleaf + openhtmltopdf | **Jinja2 + WeasyPrint** |
| **Tareas Asíncronas** | @Async (Spring) | **Celery + Redis** |
| **Frontend Framework** | Angular | **React 18+ (Vite)** |
| **CSS** | Angular Material | **Tailwind CSS** |
| **Estado/Datos Frontend** | RxJS + HttpClient | **TanStack Query (React Query)** |
| **Pruebas Backend** | JUnit | **pytest + httpx** |
| **Pruebas Frontend** | Karma/Jasmine | **Vitest + React Testing Library** |

### 1.3 Despliegue con Docker

```yaml
services:
  backend:
    build: ./backend
    ports: ["8000:8000"]
    depends_on: [db, redis]
  frontend:
    build: ./frontend
    ports: ["80:80"]
  db:
    image: mcr.microsoft.com/mssql/server:2022-latest
    ports: ["1433:1433"]
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
  celery-worker:
    build: ./backend
    command: celery -A app.celery_app worker --loglevel=info
  celery-beat:
    build: ./backend
    command: celery -A app.celery_app beat --loglevel=info
```

### 1.4 Estructura del Proyecto Backend (FastAPI)

```
backend/
├── app/
│   ├── main.py
│   ├── core/
│   │   ├── config.py              # Settings (Pydantic BaseSettings)
│   │   ├── security.py            # JWT, OIDC, permisos
│   │   ├── database.py            # Engine SQLAlchemy, SessionLocal
│   │   └── exceptions.py          # Excepciones globales + handlers
│   ├── models/
│   │   ├── base.py                # BaseModel (UUID pk, soft-delete, timestamps)
│   │   ├── process.py
│   │   ├── process_policy.py
│   │   ├── policy_questionary.py
│   │   ├── user_question.py
│   │   ├── user_answer.py
│   │   ├── attachment.py
│   │   ├── audit_history.py
│   │   ├── user.py
│   │   └── sinister.py
│   ├── schemas/
│   ├── api/v1/
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── process.py
│   │   ├── process_policy.py
│   │   ├── policy_questionary.py
│   │   ├── user_questions.py
│   │   ├── user_answers.py
│   │   ├── attachments.py
│   │   ├── reports.py
│   │   ├── audit.py
│   │   ├── sinisters.py
│   │   └── providers.py
│   ├── services/
│   ├── tasks/
│   │   ├── celery_app.py
│   │   ├── notifications.py
│   │   └── user_questions.py
│   └── templates/
│       ├── BBB/
│       ├── CYBER/
│       └── DO/
├── alembic/
├── tests/
└── requirements.txt
```

---

## 2. Jerarquía de Entidades

Todas las entidades usan **UUID como llave primaria** y **borrado lógico** (`is_deleted: bool`).

### 2.1 Modelo Base (SQLAlchemy)

```python
class BaseModel(Base):
    __abstract__ = True
    id = Column(UNIQUEIDENTIFIER, primary_key=True, default=uuid.uuid4)
    is_deleted = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by = Column(UNIQUEIDENTIFIER, nullable=True)
    updated_by = Column(UNIQUEIDENTIFIER, nullable=True)
```

### 2.2 Jerarquía en Cascada — Módulo de Pólizas

```
Process (período de revisión de seguros)
│   Campos: name, subsidiary_id, start_date, end_date, status, percentage
│
└── ProcessPolicy (enlace Proceso ↔ Plantilla de Póliza)
    │   Campos: process_id (FK), policy_id (FK), status, percentage, start_date, end_date
    │
    └── PolicyQuestionary
        │   Campos: process_policy_id (FK), questionary_id (FK), status, start_date, end_date
        │
        └── UserQuestion
            │   Campos: policy_questionary_id (FK), question_id (FK), user_assigned, status
            │
            └── UserAnswer
                │   Campos: user_question_id (FK), answer, answer_type, user_assigned
                │
                └── Attachment (data_file VARBINARY, preview VARBINARY)
```

### 2.3 Entidades — Módulo de Siniestros

```
Sinister
│   Campos: sinister_code (POXXXX/SOXXXX), type (PO/SO), status, amount, provider_id
│
├── SinisterAttachment
├── SinisterComment  (sinister_id FK, user_id FK, comment, created_at)
└── SinisterStatusHistory (previous_status, new_status, changed_by, changed_at)

Provider
│   Campos: name, ruc, email, phone, address, is_active
└── ProviderContact (name, email, phone, role)
```

---

## 3. Flujos de Negocio

### 3.1 Ciclo de Vida del Proceso

```
crear ──► ACTIVE ──► RESOLVED ──► CLOSED
            ▲                        │
            └──────── REOPEN ────────┘
```

1. Crear Proceso → normaliza fechas (start: 00:00:00, end: 23:59:59)
2. Asignar Pólizas → bulk, valida existencia previa
3. Asignar Cuestionarios → previene duplicados, crea UserQuestions vía Celery
4. Usuarios Responden → batch o individual, prevención duplicados
5. Porcentajes auto-calculados en cascada
6. Cerrar/Reabrir → cascada completa por toda la jerarquía
7. Borrado lógico → cascada de soft-delete a ProcessPolicy hijos

### 3.2 Ciclo de Vida de Siniestros

```
OPEN ──► PENDING ──► SENT ──► CLOSED ──► PAID
```

### 3.3 Generación de PDFs

`GET /api/v1/reports/{type}/{policy_questionary_id}` → Jinja2 render → WeasyPrint → `application/pdf`

**11 plantillas:** BBB (4), CYBER (5), DO (2)

### 3.4 Flujo de Archivos Adjuntos

`POST /api/v1/attachments` (multipart) → almacena VARBINARY en SQL Server. Imágenes PNG/JPEG generan thumbnail 30x30 con Pillow. Hard delete (excepción a soft-delete del proyecto).

---

## 4. Flujo de Autenticación y Autorización

### 4.1 Flujo OIDC + JWT

```
React ──► FastAPI /auth/login ──► Azure AD (login UI)
                                        │
                              authorization_code
                                        │
FastAPI /auth/callback ◄────────────────┘
    │  Token Exchange → id_token + access_token
    │  Upsert usuario en BD
    │  Genera JWT interno (HS256, 24h)
    │
    └──► RedirectResponse /auth/callback?token=JWT
              │
           React almacena JWT en localStorage
           Todas las peticiones: Authorization: Bearer JWT
```

### 4.2 Reglas de Autorización por Ruta

| Patrón de Ruta | Roles Permitidos |
|---|---|
| `/docs`, `/redoc`, `/health` | Público |
| `/api/v1/auth/**` | Público |
| `/api/v1/users/**` | SuperAdmin, Admin |
| `/api/v1/register-user/**` | RegisterUser |
| `/api/v1/sinisters/**` (lectura) | SuperAdmin, Admin, RegisterUser, ProviderUser |
| `/api/v1/sinisters/**` (escritura) | SuperAdmin, Admin, SinisterRegisterUser |
| Resto de `/api/v1/**` | SuperAdmin, Admin, RegisterUser |

### 4.3 Implementación JWT (Backend)

```python
# app/core/security.py
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
        user_id = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token inválido")
    user = await db.get(User, user_id)
    if not user or user.is_deleted:
        raise HTTPException(status_code=401, detail="Usuario no encontrado")
    return user

def require_roles(*roles: str):
    async def role_checker(current_user: User = Depends(get_current_user)):
        if current_user.role not in roles:
            raise HTTPException(status_code=403, detail="Permisos insuficientes")
        return current_user
    return role_checker
```

### 4.4 Cifrado de Datos de Usuario

| Campo | Algoritmo |
|---|---|
| `user_name` | AES-256 (PBKDF2WithHmacSHA256) |
| `user_last_name` | AES-256 (PBKDF2WithHmacSHA256) |

---

## 5. Catálogo de Endpoints de la API

> Todos los endpoints están bajo `/api/v1/`. Documentación interactiva en `/docs` (Swagger UI).

| Dominio | Endpoints |
|---|---|
| Autenticación y Seguridad | 12 |
| Configuración y Usuarios | 5 |
| Gestión de Procesos | 6 |
| Acciones de Proceso | 3 |
| Proceso-Póliza | 5 |
| Cuestionarios de Póliza | 11 |
| Preguntas de Usuario | 6 |
| Respuestas de Usuario | 8 |
| Archivos Adjuntos | 11 |
| Catálogo / Plantillas | 7 |
| Auditoría | 6 |
| Reportes (PDF) | 11 |
| Email | 2 |
| Siniestros | 10 |
| Proveedores | 6 |
| **Total** | **~109** |

> Ver documento original para el detalle completo de cada endpoint por dominio.

---

## 6. Especificaciones Frontend — Arquitectura

### 6.1 Estructura de Directorios

```
frontend/src/
├── main.tsx                     # Entry: QueryClientProvider + BrowserRouter
├── App.tsx                      # Routes raíz
├── api/
│   └── queryClient.ts           # Instancia QueryClient (staleTime, retry config)
├── services/
│   └── api.ts                   # Axios instance + JWT interceptor + 401 handler
├── stores/
│   ├── authStore.ts             # Zustand: user, token, isAuthenticated, logout
│   └── uiStore.ts               # Zustand: sidebarOpen, toasts, modals
├── hooks/
│   ├── useAuth.ts               # Acceso a authStore tipado
│   ├── useToast.ts              # Disparar notificaciones toast
│   ├── useDebounce.ts           # Debounce para búsquedas (300ms)
│   └── usePagination.ts         # Estado de paginación con URL sync
├── types/
│   ├── auth.ts                  # JWTPayload, User, AuthContextType
│   ├── process.ts               # Process, ProcessPolicy, ProcessFilter
│   ├── questionnaire.ts         # PolicyQuestionary, UserQuestion, UserAnswer
│   ├── sinister.ts              # Sinister, SinisterComment, SinisterStatusHistory
│   ├── provider.ts              # Provider, ProviderContact
│   ├── attachment.ts            # Attachment
│   └── common.ts                # PaginatedResponse, ApiError, Status enums
├── routes/
│   └── index.tsx                # Definición centralizada de rutas
├── utils/
│   ├── formatters.ts            # formatDate, formatCurrency, formatStatus
│   └── validators.ts            # Funciones helper para esquemas Zod
├── features/
│   ├── auth/
│   │   ├── LoginPage.tsx
│   │   ├── OidcCallbackPage.tsx
│   │   └── ProtectedRoute.tsx
│   ├── dashboard/
│   │   └── DashboardPage.tsx
│   ├── processes/
│   │   ├── ProcessListPage.tsx
│   │   ├── ProcessFormPage.tsx
│   │   ├── ProcessDetailPage.tsx
│   │   └── hooks/
│   │       ├── useProcesses.ts
│   │       └── useProcessMutations.ts
│   ├── policies/
│   │   ├── PolicyListPage.tsx
│   │   ├── PolicyFormPage.tsx
│   │   └── hooks/
│   │       └── usePolicies.ts
│   ├── questionnaires/
│   │   ├── QuestionnaireListPage.tsx
│   │   ├── QuestionManagerPage.tsx
│   │   ├── BulkUploadPage.tsx
│   │   ├── FormRendererPage.tsx
│   │   └── hooks/
│   │       ├── useQuestionnaires.ts
│   │       └── useAnswers.ts
│   ├── sinisters/
│   │   ├── SinisterListPage.tsx
│   │   ├── SinisterFormPage.tsx
│   │   ├── SinisterDetailPage.tsx
│   │   └── hooks/
│   │       └── useSinisters.ts
│   ├── providers/
│   │   ├── ProviderListPage.tsx
│   │   ├── ProviderFormPage.tsx
│   │   ├── ProviderDetailPage.tsx
│   │   └── hooks/
│   │       └── useProviders.ts
│   ├── reports/
│   │   └── ReportsPage.tsx
│   ├── users/
│   │   └── UserListPage.tsx
│   └── audit/
│       └── AuditPage.tsx
└── components/
    ├── ui/
    │   ├── Button.tsx
    │   ├── Modal.tsx
    │   ├── Badge.tsx
    │   ├── Toast.tsx
    │   ├── Skeleton.tsx
    │   ├── Input.tsx
    │   ├── Select.tsx
    │   └── Spinner.tsx
    ├── layout/
    │   ├── AppLayout.tsx
    │   ├── Sidebar.tsx
    │   ├── Header.tsx
    │   └── Breadcrumb.tsx
    └── shared/
        ├── DataTable.tsx
        ├── StatusBadge.tsx
        ├── ProgressBar.tsx
        ├── FileUpload.tsx
        ├── ConfirmDialog.tsx
        ├── EmptyState.tsx
        └── MultiStepForm.tsx
```

### 6.2 Stack Tecnológico Frontend

| Librería | Versión | Propósito |
|---|---|---|
| react | 18.3 | UI framework, hooks, concurrent features |
| react-dom | 18.3 | Renderizado DOM |
| react-router-dom | 6.x | Routing SPA, nested routes, searchParams |
| @tanstack/react-query | 5.x | Server state: cache, refetch, optimistic updates |
| axios | 1.x | HTTP client con interceptores JWT |
| react-hook-form | 7.x | Formularios performantes con mínimo re-render |
| zod | 3.x | Validación de esquemas TypeScript-first |
| @hookform/resolvers | 3.x | Integración react-hook-form + zod |
| zustand | 4.x | Estado global client-side (auth, UI) |
| tailwindcss | 3.x | Utility-first CSS, diseño responsivo |
| lucide-react | latest | Iconos SVG consistentes |
| react-dropzone | 14.x | Drag & drop de archivos, validación MIME |
| vitest | 1.x | Test runner (compatible con Vite) |
| @testing-library/react | 14.x | Testing de componentes desde perspectiva usuario |
| typescript | 5.6 | Tipado estático, interfaces, generics |
| vite | 6.x | Build tool, HMR, proxy dev |

### 6.3 Patrones Arquitectónicos

**Feature-based folder structure:** cada módulo de negocio contiene sus páginas, componentes específicos y hooks. Los componentes genéricos viven en `components/`.

**Custom hooks como capa de datos:** cada feature expone hooks que encapsulan las llamadas TanStack Query. Las páginas consumen hooks, no llaman a `api.ts` directamente.

**Optimistic updates:** las mutaciones de TanStack Query actualizan el cache local antes de recibir confirmación del servidor. En caso de error, se revierte automáticamente.

**TanStack Query caching:** `staleTime: 5 * 60 * 1000` (5 min) para datos de catálogo; `staleTime: 0` para datos que cambian frecuentemente (respuestas, estados).

**URL como estado de filtros:** los filtros de listados se persisten en `searchParams` (react-router) para permitir compartir URLs y mantener estado al navegar.

**Zustand solo para estado client-side:** auth, apertura de sidebar, cola de toasts. Todo lo que viene del servidor se gestiona con TanStack Query.

### 6.4 Configuración de Rutas

| Ruta | Componente | Auth | Roles | Descripción |
|---|---|---|---|---|
| `/login` | `LoginPage` | No | — | Pantalla de inicio de sesión |
| `/auth/callback` | `OidcCallbackPage` | No | — | Recibe JWT desde backend OIDC |
| `/` | `DashboardPage` | Si | Todos | Dashboard con KPIs |
| `/processes` | `ProcessListPage` | Si | Admin, SuperAdmin | Listado de procesos |
| `/processes/new` | `ProcessFormPage` | Si | Admin, SuperAdmin | Crear proceso |
| `/processes/:id` | `ProcessDetailPage` | Si | Todos | Detalle del proceso |
| `/processes/:id/edit` | `ProcessFormPage` | Si | Admin, SuperAdmin | Editar proceso |
| `/processes/:processId/policies` | `PolicyListPage` | Si | Todos | Pólizas del proceso |
| `/processes/:processId/policies/new` | `PolicyFormPage` | Si | Admin, SuperAdmin | Asignar póliza |
| `/processes/:processId/policies/:policyId/questionnaires` | `QuestionnaireListPage` | Si | Todos | Cuestionarios de la póliza |
| `/processes/:processId/policies/:policyId/questionnaires/:id` | `FormRendererPage` | Si | Todos | Formulario de respuestas |
| `/questionnaires/:id/questions` | `QuestionManagerPage` | Si | Admin, SuperAdmin | Árbol de preguntas |
| `/questionnaires/bulk-upload` | `BulkUploadPage` | Si | Admin, SuperAdmin | Carga masiva Excel |
| `/sinisters` | `SinisterListPage` | Si | Todos | Listado de siniestros |
| `/sinisters/new` | `SinisterFormPage` | Si | Admin, SuperAdmin, SinisterRegisterUser | Registrar siniestro |
| `/sinisters/:id` | `SinisterDetailPage` | Si | Todos | Detalle + timeline + comentarios |
| `/providers` | `ProviderListPage` | Si | Admin, SuperAdmin | Listado proveedores |
| `/providers/new` | `ProviderFormPage` | Si | Admin, SuperAdmin | Crear proveedor |
| `/providers/:id` | `ProviderDetailPage` | Si | Admin, SuperAdmin | Detalle + contactos |
| `/reports` | `ReportsPage` | Si | Admin, SuperAdmin | Generación y descarga |
| `/users` | `UserListPage` | Si | Admin, SuperAdmin | Gestión usuarios |
| `/audit` | `AuditPage` | Si | SuperAdmin | Log de auditoría |

### 6.5 Gestión de Estado

**authStore (Zustand):**

```typescript
// stores/authStore.ts
import { create } from 'zustand'
import { persist } from 'zustand/middleware'

interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  setAuth: (user: User, token: string) => void
  logout: () => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      setAuth: (user, token) => {
        localStorage.setItem('access_token', token)
        set({ user, token, isAuthenticated: true })
      },
      logout: () => {
        localStorage.removeItem('access_token')
        set({ user: null, token: null, isAuthenticated: false })
      },
    }),
    { name: 'auth-storage' }
  )
)
```

**TanStack Query (server state):**

```typescript
// api/queryClient.ts
import { QueryClient } from '@tanstack/react-query'

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000,
      retry: (failureCount, error: any) => {
        if (error?.response?.status === 401) return false
        return failureCount < 2
      },
    },
  },
})
```

---

## 7. Especificaciones Funcionales Frontend por Módulo

### 7.1 Autenticación

**Descripción:** Flujo OIDC delegado al backend. El frontend inicia el redirect, recibe el JWT en la URL de callback y lo almacena.

**Wireframe textual — LoginPage:**

```
┌─────────────────────────────────────────────┐
│              [Logo Banco Internacional]      │
│                                             │
│         Sistema de Pólizas y Siniestros     │
│                                             │
│  ┌─────────────────────────────────────┐    │
│  │  [Icono Microsoft]  Iniciar sesión  │    │
│  │        con Microsoft                │    │
│  └─────────────────────────────────────┘    │
│                                             │
│      v2.0.0 · Banco Internacional           │
└─────────────────────────────────────────────┘
```

**Componentes:**
- `LoginPage.tsx`: botón que hace `window.location.href = '/api/v1/auth/login'`
- `OidcCallbackPage.tsx`: lee `?token=` de la URL, llama `setAuth()`, redirige a `/`
- `ProtectedRoute.tsx`: verifica `isAuthenticated`, redirige a `/login` si no hay sesión

**Datos:**

```typescript
// Extraído del JWT en OidcCallbackPage
interface JWTPayload {
  sub: string
  email: string
  name: string
  roles: string[]
  exp: number
}
```

**UX patterns:**
- Loading spinner mientras se procesa el callback
- Si el token llega inválido: toast de error + redirect a `/login`
- El botón de inicio de sesión tiene estado `disabled` + spinner durante la redirección

---

### 7.2 Layout Principal

**Descripción:** Shell de la aplicación que envuelve todas las páginas autenticadas.

**Wireframe textual:**

```
┌─────────────────────────────────────────────────────────┐
│ [Logo]  SPS-BI                    [Usuario] [Cerrar]    │  ← Header
├──────────────────┬──────────────────────────────────────┤
│                  │  Inicio > Procesos > Detalle          │  ← Breadcrumb
│  Dashboard       │                                       │
│  Procesos        │                                       │
│  Siniestros      │         (contenido de página)         │
│  Proveedores     │                                       │
│  Reportes        │                                       │
│  Usuarios        │                                       │
│  Auditoría       │                                       │
│                  │                                       │
└──────────────────┴──────────────────────────────────────┘
```

**Componentes:**
- `AppLayout.tsx`: estructura flex row, gestiona `sidebarOpen` desde `uiStore`
- `Sidebar.tsx`: nav links con íconos lucide-react, activo resaltado, colapsable en mobile
- `Header.tsx`: avatar con iniciales del usuario, menú dropdown (perfil + logout)
- `Breadcrumb.tsx`: construido desde la ruta activa, links clicables a niveles superiores

**Hooks:** `useAuth()`, `useLocation()` para breadcrumb activo

---

### 7.3 Dashboard Admin

**Descripción:** Pantalla de bienvenida con métricas del sistema y accesos rápidos.

**Wireframe textual:**

```
┌─────────────────────────────────────────────────────────┐
│  Bienvenido, [Nombre]                    [fecha actual]  │
├──────────────┬──────────────┬──────────────┬────────────┤
│ Procesos     │ Pólizas      │ Siniestros   │ Completitud│
│ Activos      │ Por Vencer   │ Abiertos     │ Promedio   │
│   [N]        │   [N]        │   [N]        │   [N]%     │
├──────────────┴──────────────┴──────────────┴────────────┤
│  Procesos Recientes                          [Ver todos] │
│  ┌─────────────────────────────────────────────────┐    │
│  │ Nombre           Estado   Avance   Vencimiento  │    │
│  │ Revisión 2025-Q1 ACTIVE   [===75%] 31/03/2025   │    │
│  └─────────────────────────────────────────────────┘    │
│                                                         │
│  Accesos Rápidos                                        │
│  [+ Nuevo Proceso]  [+ Siniestro]  [Ver Reportes]       │
└─────────────────────────────────────────────────────────┘
```

**Componentes:** `MetricCard`, `DataTable` (5 filas, no paginado), `ProgressBar`, `StatusBadge`

**Queries TanStack Query:**

```typescript
const { data: metrics } = useQuery({
  queryKey: ['dashboard', 'metrics'],
  queryFn: () => api.get('/dashboard/metrics').then(r => r.data),
  staleTime: 2 * 60 * 1000,
})
```

**Interfaces:**

```typescript
interface DashboardMetrics {
  activeProcesses: number
  policiesExpiringSoon: number
  openSinisters: number
  averageCompletion: number
  recentProcesses: ProcessSummary[]
}
```

---

### 7.4 Gestión de Procesos

**Descripción:** CRUD completo de procesos con filtros, paginación y gestión de archivos adjuntos.

**Wireframe textual — Listado:**

```
┌─────────────────────────────────────────────────────────┐
│  Procesos                              [+ Nuevo Proceso] │
├─────────────────────────────────────────────────────────┤
│  [Buscar por nombre...]  [Año: 2025 ▼]  [Limpiar]       │
├─────────────────────────────────────────────────────────┤
│  Nombre          Período         Estado   Avance  Acc.  │
│  Rev. 2025-Q1    01/01-31/03/25  ACTIVE  [=75%]  [...]  │
│  Rev. 2024-Q4    01/10-31/12/24  CLOSED  [100%]  [...]  │
├─────────────────────────────────────────────────────────┤
│  Mostrando 1-10 de 23   [< 1 2 3 >]                     │
└─────────────────────────────────────────────────────────┘
```

**Componentes principales:**
- `ProcessListPage`: `DataTable` + filtros en URL params
- `ProcessFormPage`: formulario RHF + Zod, campos: nombre, subsidiaria, fecha inicio/fin
- `ProcessDetailPage`: datos + tabs (Pólizas, Archivos)
- `ConfirmDialog`: para soft-delete

**Hooks y queries:**

```typescript
// features/processes/hooks/useProcesses.ts
export function useProcesses(filters: ProcessFilter) {
  return useQuery({
    queryKey: ['processes', filters],
    queryFn: () => api.get('/processes/filter', { params: filters }).then(r => r.data),
  })
}

export function useCreateProcess() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (data: CreateProcessDTO) =>
      api.post('/processes', data).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['processes'] })
      toast.success('Proceso creado exitosamente')
    },
  })
}
```

**Validación Zod:**

```typescript
const processSchema = z.object({
  name: z.string().min(3, 'Nombre debe tener al menos 3 caracteres').max(200),
  subsidiaryId: z.string().uuid('Subsidiaria requerida'),
  startDate: z.string().datetime({ message: 'Fecha inicio inválida' }),
  endDate: z.string().datetime({ message: 'Fecha fin inválida' }),
}).refine(data => new Date(data.endDate) > new Date(data.startDate), {
  message: 'Fecha fin debe ser posterior a fecha inicio',
  path: ['endDate'],
})
```

**UX patterns:**
- Filtros en URL: `?name=Rev&year=2025&page=1`
- Debounce 300ms en búsqueda por nombre
- SkeletonLoader mientras carga la tabla
- EmptyState con botón "Crear primer proceso"
- Acciones por fila: Ver, Editar, Eliminar (con ConfirmDialog)
- StatusBadge con color e ícono por estado
- ProgressBar del avance del proceso

---

### 7.5 Gestión de Pólizas (ProcessPolicy)

**Descripción:** Pólizas asignadas a un proceso específico. Accesible desde el detalle del proceso.

**Wireframe textual:**

```
┌─────────────────────────────────────────────────────────┐
│  Inicio > Procesos > Rev. 2025-Q1 > Pólizas             │
│  Pólizas del Proceso                [+ Asignar Pólizas] │
├─────────────────────────────────────────────────────────┤
│  [Filtrar por estado ▼]  [Buscar...]                    │
├─────────────────────────────────────────────────────────┤
│  [✓] Póliza BBB    ACTIVE  [=60%]  01/01-31/12/25  [...] │
│  [✓] Póliza CYBER  ACTIVE  [=80%]  01/01-31/12/25  [...] │
│  [✓] Póliza D&O    CLOSED  [100%]  01/01-31/03/25  [...] │
├─────────────────────────────────────────────────────────┤
│  1 seleccionado   [Eliminar seleccionados]               │
└─────────────────────────────────────────────────────────┘
```

**Componentes:** `DataTable` con checkbox bulk, `ProgressBar`, `StatusBadge`, modal de asignación masiva

**Modal de asignación masiva:**
- Lista de pólizas disponibles (no asignadas al proceso)
- Checkboxes con selección múltiple
- Vista previa de pólizas a asignar
- Botón "Asignar N pólizas"

**Link a cuestionarios:** cada fila tiene acción "Ver cuestionarios" → navega a `/processes/:processId/policies/:policyId/questionnaires`

**Queries:**

```typescript
export function usePoliciesByProcess(processId: string) {
  return useQuery({
    queryKey: ['policies', 'by-process', processId],
    queryFn: () => api.get('/process-policies/filter', {
      params: { process_id: processId }
    }).then(r => r.data),
    enabled: !!processId,
  })
}
```

---

### 7.6 Gestión de Cuestionarios

**Descripción:** Vista de cuestionarios asignados a una póliza de proceso, con porcentaje de avance y acceso al gestor de preguntas.

**Wireframe textual — Listado:**

```
┌─────────────────────────────────────────────────────────┐
│  Inicio > Procesos > Rev. Q1 > Póliza BBB > Cuestionarios│
│  Cuestionarios                     [+ Asignar Cuestionario]│
├─────────────────────────────────────────────────────────┤
│  Cuestionario         Estado    Avance        Acciones  │
│  Formulario BBB       ACTIVE    [=====65%]    [Ver][...]│
│  Formulario Cyber     RESOLVED  [=======100%] [Ver][...]│
├─────────────────────────────────────────────────────────┤
│  Carga Masiva Excel                                      │
│  [Arrastrar archivo Excel aquí o hacer click]            │
└─────────────────────────────────────────────────────────┘
```

**Componentes:**
- `QuestionnaireListPage`: tabla con ProgressBar circular + StatusBadge
- `QuestionManagerPage`: árbol de preguntas con drag & drop de orden
- `BulkUploadPage`: Dropzone + validación previa + tabla de previsualización

**Árbol de preguntas (QuestionManagerPage):**

```
┌─────────────────────────────────────────────────────────┐
│  Preguntas del Cuestionario            [+ Añadir Pregunta]│
├─────────────────────────────────────────────────────────┤
│  1. ¿Cuál es el capital asegurado?  [NORMAL]  [Editar]  │
│  2. Tipo de cobertura               [SELECTOR][Editar]  │
│     └─ 2.1. Detalle de cobertura   [NORMAL]  [Editar]  │
│  3. Empleados en planilla           [TABLE]  [Editar]   │
│  4. Adjuntar póliza anterior        [FILE]   [Editar]   │
└─────────────────────────────────────────────────────────┘
```

**Carga masiva Excel — UX:**
1. Drag & drop del archivo
2. Validación de estructura (columnas requeridas)
3. Tabla de previsualización con errores resaltados en rojo
4. Botón "Importar N preguntas válidas"
5. Progreso de importación con porcentaje

---

### 7.7 Formulario Dinámico de Respuestas

**Descripción:** Renderizador de formularios que adapta el componente de entrada según el `AnswerType` de cada pregunta.

**Wireframe textual:**

```
┌─────────────────────────────────────────────────────────┐
│  Cuestionario BBB — Formulario de Respuestas             │
│  Completitud: [===========73%]  Guardado: hace 30s      │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  1. ¿Capital asegurado total? [NORMAL]                  │
│     [$ 1,500,000              ]                         │
│     ⚠ Valor anterior: $1,200,000 (cambio +25%)          │  ← Banner amarillo
│                                                         │
│  2. Tipo de cobertura [SELECTOR]                        │
│     [Cobertura Total ▼        ]                         │
│                                                         │
│  3. Distribución por sucursal [TABLE]                   │
│  ┌──────────────────┬──────────────┬──────────────┐    │
│  │ Sucursal         │ N. Empleados │ Capital      │    │
│  │ Quito            │ [150      ]  │ [800,000   ] │    │
│  │ Guayaquil        │ [200      ]  │ [700,000   ] │    │
│  └──────────────────┴──────────────┴──────────────┘    │
│                                                         │
│  4. Adjuntar póliza anterior [FILE]                     │
│     [Arrastrar archivo aquí]                            │
│                                                         │
│  [Guardar borrador]               [Enviar respuestas]   │
└─────────────────────────────────────────────────────────┘
```

**Componente FormRenderer — lógica de renderizado por tipo:**

```typescript
// features/questionnaires/FormRenderer.tsx
function AnswerField({ question }: { question: UserQuestion }) {
  switch (question.answerType) {
    case 'NORMAL':
    case 'OPTIONALNORMAL':
      return <TextInput question={question} />
    case 'SELECTOR':
    case 'SELECTOREXCEL':
    case 'SELECTORNORMAL':
      return <SelectInput question={question} />
    case 'TABLE':
      return <TableInput question={question} />
    case 'DES':
    case 'SUB':
    case 'SUBOPTIONAL':
      return <TextareaInput question={question} />
    case 'OPTIONAL':
    case 'MULTIPLE':
      return <CheckboxGroupInput question={question} />
    default:
      return <TextInput question={question} />
  }
}
```

**Auto-save cada 30 segundos:**

```typescript
useEffect(() => {
  const interval = setInterval(() => {
    const draft = getValues()
    localStorage.setItem(`draft-${questionnaireId}`, JSON.stringify(draft))
    setLastSaved(new Date())
  }, 30_000)
  return () => clearInterval(interval)
}, [questionnaireId, getValues])
```

**Banner de discrepancia histórica:**

```typescript
// Mostrar si el valor difiere > 20% del histórico
function DiscrepancyBanner({ current, historical }: { current: number; historical: number }) {
  const diff = Math.abs((current - historical) / historical) * 100
  if (diff < 20) return null
  return (
    <div className="bg-yellow-50 border border-yellow-300 rounded p-2 text-sm text-yellow-800">
      Valor anterior: {formatCurrency(historical)} (cambio {diff.toFixed(0)}%)
    </div>
  )
}
```

**Validación Zod dinámica por tipo:**

```typescript
function buildAnswerSchema(answerType: AnswerType) {
  switch (answerType) {
    case 'NORMAL':
      return z.string().min(1, 'Respuesta requerida')
    case 'SELECTOR':
      return z.string().min(1, 'Seleccione una opción')
    case 'TABLE':
      return z.array(z.record(z.string())).min(1, 'Tabla no puede estar vacía')
    default:
      return z.string()
  }
}
```

**UX patterns:**
- Indicador de completitud en tiempo real (se actualiza al guardar cada respuesta)
- Modo de solo lectura cuando el cuestionario está RESOLVED o CLOSED (campos deshabilitados, respuestas resaltadas en azul)
- Botón "Guardar borrador" siempre visible en footer fijo
- Batch submit: envía todas las respuestas en una sola llamada

---

### 7.8 Encuestas de Usuario (RegisterUser)

**Descripción:** Vista simplificada para usuarios de registro. Solo ven los cuestionarios que tienen asignados.

**Wireframe textual:**

```
┌─────────────────────────────────────────────────────────┐
│  Mis Cuestionarios Asignados                            │
├─────────────────────────────────────────────────────────┤
│  Cuestionario     Proceso       Avance    Vence         │
│  Formulario BBB   Rev. 2025-Q1  [=50%]   31/03/2025    │
│  Formulario Cyber Rev. 2025-Q1  [=0%]    31/03/2025    │
├─────────────────────────────────────────────────────────┤
│  Pendientes: 2   Completados: 0                         │
└─────────────────────────────────────────────────────────┘
```

**Diferencias respecto a Admin:**
- Sin opciones de crear/editar cuestionarios
- Sin acceso al árbol de preguntas
- Sin botón de carga masiva
- Acceso solo a sus `user_questions` via `/policy-questionnaires/user/{user_id}`

---

### 7.9 Siniestros

**Descripción:** CRUD de siniestros con máquina de estados, timeline visual y sección de comentarios.

**Wireframe textual — Detalle de Siniestro:**

```
┌─────────────────────────────────────────────────────────┐
│  Siniestro PO0042                          [OPEN]       │
├─────────────────────────────────────────────────────────┤
│  Descripción: Pérdida en operación de caja              │
│  Monto: $15,000.00    Proveedor: Seguros Ecuador        │
│  Subsidiaria: Quito   Reportado por: Juan Montiel       │
├─────────────────────────────────────────────────────────┤
│  HISTORIAL DE ESTADOS                                   │
│  [OPEN] ──[30/03]──► [PENDING] ──[02/04]──► [SENT]     │
│    ●                     ○                    ○          │
├─────────────────────────────────────────────────────────┤
│  Cambiar Estado: [PENDING ▼]  [Aplicar Cambio]          │
├─────────────────────────────────────────────────────────┤
│  COMENTARIOS                                            │
│  Juan M. (30/03): Siniestro registrado en sistema       │
│  María L. (02/04): Inspección en proceso                │
│  ─────────────────────────────────────────────────────  │
│  [Escribir comentario...]            [Agregar]          │
└─────────────────────────────────────────────────────────┘
```

**Formulario PO vs SO diferenciado:**

| Campo | PO (Pérdida Operativa) | SO (Robo/Daño) |
|---|---|---|
| Descripción | Si | Si |
| Monto de pérdida | Si | Si |
| Área afectada | Si | No |
| Tipo de activo | No | Si |
| Fecha de robo/daño | No | Si |

**Timeline visual de estados:**

```typescript
// components/shared/SinisterTimeline.tsx
const STATUS_ORDER: SinisterStatus[] = ['OPEN', 'PENDING', 'SENT', 'CLOSED', 'PAID']

function SinisterTimeline({ history, currentStatus }: SinisterTimelineProps) {
  return (
    <div className="flex items-center gap-2">
      {STATUS_ORDER.map((status, idx) => {
        const historyEntry = history.find(h => h.newStatus === status)
        const isCompleted = STATUS_ORDER.indexOf(currentStatus) >= idx
        return (
          <div key={status} className="flex items-center">
            <div className={`w-8 h-8 rounded-full flex items-center justify-center
              ${isCompleted ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-500'}`}>
              {isCompleted ? <CheckIcon size={16} /> : idx + 1}
            </div>
            <span className="text-xs mt-1">{STATUS_LABELS[status]}</span>
            {historyEntry && (
              <span className="text-xs text-gray-400">{formatDate(historyEntry.changedAt)}</span>
            )}
            {idx < STATUS_ORDER.length - 1 && (
              <div className={`h-0.5 w-12 ${isCompleted ? 'bg-blue-600' : 'bg-gray-200'}`} />
            )}
          </div>
        )
      })}
    </div>
  )
}
```

**Queries:**

```typescript
export function useSinisterDetail(id: string) {
  return useQuery({
    queryKey: ['sinisters', id],
    queryFn: () => api.get(`/sinisters/${id}`).then(r => r.data),
    enabled: !!id,
  })
}

export function useSinisterComments(id: string) {
  return useQuery({
    queryKey: ['sinisters', id, 'comments'],
    queryFn: () => api.get(`/sinisters/${id}/comments`).then(r => r.data),
  })
}
```

---

### 7.10 Proveedores

**Descripción:** CRUD de proveedores con gestión de múltiples contactos.

**Wireframe textual — Detalle:**

```
┌─────────────────────────────────────────────────────────┐
│  Proveedor: Seguros Ecuador S.A.           [Editar]     │
│  RUC: 1790123456001  Email: info@seguros.com            │
├─────────────────────────────────────────────────────────┤
│  CONTACTOS                          [+ Agregar Contacto]│
│  ┌──────────────────┬──────────────┬───────────────┐   │
│  │ Nombre           │ Email        │ Rol           │   │
│  │ María López      │ ml@seg.com   │ Gerente       │   │
│  │ Carlos Ruiz      │ cr@seg.com   │ Técnico       │   │
│  └──────────────────┴──────────────┴───────────────┘   │
├─────────────────────────────────────────────────────────┤
│  SINIESTROS ASIGNADOS                                   │
│  PO0042 OPEN  PO0038 CLOSED  SO0015 PENDING             │
└─────────────────────────────────────────────────────────┘
```

**Componentes:** `ProviderDetailPage`, tabla de contactos con edición inline, lista de siniestros vinculados

**Validación Zod:**

```typescript
const providerSchema = z.object({
  name: z.string().min(2),
  ruc: z.string().regex(/^\d{13}$/, 'RUC debe tener 13 dígitos'),
  email: z.string().email('Email inválido'),
  phone: z.string().optional(),
  address: z.string().optional(),
})
```

---

### 7.11 Reportes y PDFs

**Descripción:** Generación y descarga de reportes PDF por tipo de póliza.

**Wireframe textual:**

```
┌─────────────────────────────────────────────────────────┐
│  Reportes y Documentos                                  │
├─────────────────────────────────────────────────────────┤
│  Filtros: [Proceso ▼]  [Póliza ▼]  [Tipo ▼]  [Buscar]  │
├─────────────────────────────────────────────────────────┤
│  Cuestionario       Tipo   Estado   Acciones            │
│  Form. BBB Q1-2025  BBB    RESOLVED [Generar PDF] [↓]   │
│  Form. Cyber Q1     CYBER  ACTIVE   [Generar PDF] [↓]   │
├─────────────────────────────────────────────────────────┤
│  Exportar Siniestros: [Excel] [CSV] [PDF]               │
└─────────────────────────────────────────────────────────┘
```

**Lógica de descarga PDF:**

```typescript
async function downloadPDF(type: ReportType, questionnaireId: string) {
  setLoading(true)
  try {
    const response = await api.get(`/reports/${type}/${questionnaireId}`, {
      responseType: 'blob',
    })
    const url = URL.createObjectURL(response.data)
    const a = document.createElement('a')
    a.href = url
    a.download = `reporte-${type}-${questionnaireId}.pdf`
    a.click()
    URL.revokeObjectURL(url)
  } finally {
    setLoading(false)
  }
}
```

**UX:** botón con estado loading mientras se genera, toast de error si falla la generación

---

### 7.12 Auditoría

**Descripción:** Log de acciones del sistema, solo accesible por SuperAdmin.

**Wireframe textual:**

```
┌─────────────────────────────────────────────────────────┐
│  Log de Auditoría                                       │
├─────────────────────────────────────────────────────────┤
│  [Entidad ▼]  [Acción ▼]  [Desde]  [Hasta]  [Buscar]   │
├─────────────────────────────────────────────────────────┤
│  Fecha         Usuario       Entidad   Acción  Detalle  │
│  25/03 14:30   juan@bi.com   Process   CREATE  [Ver]    │
│  25/03 14:28   ana@bi.com    Sinister  UPDATE  [Ver]    │
├─────────────────────────────────────────────────────────┤
│  Mostrando 1-20 de 1,542   [< 1 2 3 ... 78 >]          │
└─────────────────────────────────────────────────────────┘
```

**Queries:** filtros en URL params, paginación servidor, modal de detalle con JSON del request

---

## 8. Componentes UI Compartidos

### 8.1 StatusBadge

Muestra estado con color de fondo, texto e ícono. Nunca solo color (accesibilidad).

```typescript
const STATUS_CONFIG: Record<string, { label: string; className: string; icon: LucideIcon }> = {
  ACTIVE:   { label: 'Activo',    className: 'bg-green-100 text-green-800',   icon: CheckCircle },
  RESOLVED: { label: 'Resuelto',  className: 'bg-blue-100 text-blue-800',    icon: CheckCircle2 },
  CLOSED:   { label: 'Cerrado',   className: 'bg-gray-100 text-gray-700',    icon: XCircle },
  REJECTED: { label: 'Rechazado', className: 'bg-red-100 text-red-800',      icon: AlertCircle },
  OPEN:     { label: 'Abierto',   className: 'bg-orange-100 text-orange-800', icon: Circle },
  PENDING:  { label: 'Pendiente', className: 'bg-yellow-100 text-yellow-800', icon: Clock },
  SENT:     { label: 'Enviado',   className: 'bg-indigo-100 text-indigo-800', icon: Send },
  PAID:     { label: 'Pagado',    className: 'bg-emerald-100 text-emerald-800', icon: DollarSign },
}

export function StatusBadge({ status }: { status: string }) {
  const config = STATUS_CONFIG[status] ?? { label: status, className: 'bg-gray-100', icon: Circle }
  const Icon = config.icon
  return (
    <span className={`inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium ${config.className}`}
          role="status" aria-label={config.label}>
      <Icon size={12} aria-hidden="true" />
      {config.label}
    </span>
  )
}
```

### 8.2 ProgressBar

```typescript
interface ProgressBarProps {
  value: number        // 0-100
  size?: 'sm' | 'md'
  showLabel?: boolean
  colorThreshold?: { warning: number; danger: number }
}

export function ProgressBar({ value, size = 'md', showLabel = true, colorThreshold }: ProgressBarProps) {
  const color = !colorThreshold ? 'bg-blue-600'
    : value >= 100 ? 'bg-green-500'
    : value >= colorThreshold.warning ? 'bg-blue-600'
    : value >= colorThreshold.danger ? 'bg-yellow-500'
    : 'bg-red-500'

  return (
    <div className="flex items-center gap-2">
      <div className={`bg-gray-200 rounded-full w-full ${size === 'sm' ? 'h-1.5' : 'h-2.5'}`}>
        <div className={`${color} h-full rounded-full transition-all duration-300`}
             style={{ width: `${Math.min(100, Math.max(0, value))}%` }}
             role="progressbar" aria-valuenow={value} aria-valuemin={0} aria-valuemax={100} />
      </div>
      {showLabel && <span className="text-xs text-gray-600 w-10 text-right">{value}%</span>}
    </div>
  )
}
```

### 8.3 DataTable

Tabla genérica con paginación servidor, filtros, sort, acciones por fila y selección bulk.

```typescript
interface DataTableProps<T> {
  data: T[]
  columns: ColumnDef<T>[]
  total: number
  page: number
  pageSize: number
  onPageChange: (page: number) => void
  onSort?: (field: string, direction: 'asc' | 'desc') => void
  selectable?: boolean
  onSelectionChange?: (selected: T[]) => void
  isLoading?: boolean
  emptyState?: ReactNode
  rowActions?: (row: T) => ReactNode
}
```

**Características:**
- Skeleton rows (N filas de placeholder) mientras `isLoading`
- Checkbox en columna header para selección total de página
- Barra de acciones bulk aparece al seleccionar (fixed bottom)
- Sort indicator (flecha) en headers clicables
- Responsive: en viewport < 768px colapsa a cards

### 8.4 FileUpload / Dropzone

```typescript
interface FileUploadProps {
  accept: Record<string, string[]>   // e.g. { 'image/*': ['.png', '.jpg'] }
  maxSize?: number                    // bytes
  multiple?: boolean
  onUpload: (files: File[]) => Promise<void>
  showPreview?: boolean
}
```

**UX:**
- Área de drop con borde punteado, cambia a azul al arrastrar
- Barra de progreso por archivo durante la subida
- Thumbnail para imágenes (PNG/JPG)
- Ícono por tipo de archivo (PDF, Excel, Word)
- Botón de eliminar por archivo
- Toast de error si el archivo supera `maxSize` o tipo no permitido

### 8.5 ConfirmDialog

```typescript
interface ConfirmDialogProps {
  open: boolean
  title: string
  description: string
  confirmLabel?: string       // Default: "Confirmar"
  confirmVariant?: 'danger' | 'warning'
  onConfirm: () => void
  onCancel: () => void
  requireTypedConfirmation?: string  // Texto que el usuario debe escribir para confirmar
}
```

Para acciones destructivas irreversibles, `requireTypedConfirmation` muestra un input donde el usuario debe escribir el nombre exacto del recurso.

### 8.6 Toast Notifications

```typescript
// stores/uiStore.ts
interface Toast {
  id: string
  type: 'success' | 'error' | 'warning' | 'info'
  title: string
  description?: string
  duration?: number  // ms, default 4000
}

// hooks/useToast.ts
export function useToast() {
  const addToast = useUiStore(s => s.addToast)
  return {
    success: (title: string, description?: string) =>
      addToast({ type: 'success', title, description }),
    error: (title: string, description?: string) =>
      addToast({ type: 'error', title, description, duration: 8000 }),
    warning: (title: string, description?: string) =>
      addToast({ type: 'warning', title, description }),
    info: (title: string, description?: string) =>
      addToast({ type: 'info', title, description }),
  }
}
```

**Posición:** esquina superior derecha. Apilados con animación slide-in. Auto-dismiss con barra de progreso temporal.

### 8.7 SkeletonLoader

```typescript
// Skeleton genérico
export function Skeleton({ className }: { className?: string }) {
  return <div className={`animate-pulse bg-gray-200 rounded ${className}`} />
}

// Skeleton de fila de tabla
export function TableRowSkeleton({ cols }: { cols: number }) {
  return (
    <tr>
      {Array.from({ length: cols }).map((_, i) => (
        <td key={i} className="px-4 py-3">
          <Skeleton className="h-4 w-full" />
        </td>
      ))}
    </tr>
  )
}
```

### 8.8 EmptyState

```typescript
interface EmptyStateProps {
  icon?: LucideIcon
  title: string
  description?: string
  action?: {
    label: string
    onClick: () => void
  }
}

export function EmptyState({ icon: Icon = FileQuestion, title, description, action }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <Icon size={48} className="text-gray-300 mb-4" aria-hidden="true" />
      <h3 className="text-lg font-medium text-gray-900">{title}</h3>
      {description && <p className="text-gray-500 mt-1 max-w-sm">{description}</p>}
      {action && (
        <button onClick={action.onClick}
                className="mt-4 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
          {action.label}
        </button>
      )}
    </div>
  )
}
```

### 8.9 Breadcrumb

```typescript
// Construido automáticamente desde el contexto de ruta
export function Breadcrumb() {
  const location = useLocation()
  const { processId, policyId } = useParams()
  // Resolución de labels desde queries TanStack
  const { data: process } = useProcess(processId)

  const crumbs = buildCrumbs(location.pathname, { process, policyId })
  // Ejemplo: [{ label: 'Inicio', to: '/' }, { label: 'Rev. 2025-Q1', to: '/processes/uuid' }, ...]

  return (
    <nav aria-label="Breadcrumb" className="flex items-center gap-1 text-sm text-gray-500 mb-4">
      {crumbs.map((crumb, i) => (
        <Fragment key={crumb.to}>
          {i > 0 && <ChevronRight size={14} aria-hidden="true" />}
          {i < crumbs.length - 1
            ? <Link to={crumb.to} className="hover:text-gray-900">{crumb.label}</Link>
            : <span className="text-gray-900 font-medium" aria-current="page">{crumb.label}</span>
          }
        </Fragment>
      ))}
    </nav>
  )
}
```

### 8.10 MultiStepForm

```typescript
interface MultiStepFormProps {
  steps: Array<{
    label: string
    description?: string
    component: ReactNode
    schema: ZodSchema
  }>
  onComplete: (data: Record<string, unknown>) => void
}
```

**UX:** indicador de pasos en la parte superior (Step 1 de N), botones Anterior/Siguiente, validación Zod del paso actual antes de avanzar, datos acumulados entre pasos.

---

## 9. Patrones UX — Mejores Prácticas Aplicadas

### 9.1 Feedback Inmediato — Optimistic Updates

Las mutaciones de TanStack Query actualizan el cache local antes de la confirmación del servidor:

```typescript
useMutation({
  mutationFn: updateProcessStatus,
  onMutate: async (newStatus) => {
    await queryClient.cancelQueries({ queryKey: ['processes', id] })
    const previous = queryClient.getQueryData(['processes', id])
    queryClient.setQueryData(['processes', id], (old: Process) => ({
      ...old, status: newStatus
    }))
    return { previous }
  },
  onError: (err, vars, context) => {
    queryClient.setQueryData(['processes', id], context?.previous)
    toast.error('Error al actualizar estado')
  },
  onSettled: () => {
    queryClient.invalidateQueries({ queryKey: ['processes', id] })
  },
})
```

### 9.2 Loading States — Skeleton Screens

No se usan spinners genéricos de página completa. Cada sección muestra su propio skeleton con la forma aproximada del contenido final (tabla, cards, formulario).

### 9.3 Validación Inline en Tiempo Real

React Hook Form con `mode: 'onChange'` para validación al escribir. Los mensajes de error aparecen debajo del campo afectado, en rojo, con texto específico (no genérico).

### 9.4 Empty States Contextuales

Cada listado tiene su propio EmptyState con mensaje y CTA relevante al contexto:
- Procesos vacíos → "No hay procesos. Crea el primero."
- Búsqueda sin resultados → "Sin resultados para 'X'. Ajusta los filtros."

### 9.5 Jerarquía Visual — Breadcrumb Permanente

El Breadcrumb se muestra en todas las páginas dentro del AppLayout, siempre visible bajo el header. Muestra la ruta completa: `Inicio > Procesos > Rev. 2025-Q1 > Póliza BBB > Cuestionario`.

### 9.6 Accesibilidad

- `StatusBadge`: texto + ícono (no solo color); `role="status"`, `aria-label`
- Todos los íconos decorativos: `aria-hidden="true"`
- Focus visible en todos los elementos interactivos (Tailwind `focus:ring-2`)
- ARIA labels en barras de progreso (`aria-valuenow`, `aria-valuemin`, `aria-valuemax`)
- Tab order lógico; no se rompe con `tabIndex > 0` arbitrario
- Mensajes de error de formulario enlazados con `aria-describedby`

### 9.7 Búsqueda y Filtros

- Debounce de 300ms en todos los inputs de búsqueda de texto
- Filtros persistidos en URL (`?name=X&year=2025&page=1`)
- Botón "Limpiar filtros" visible cuando hay filtros activos

### 9.8 Acciones Bulk

Checkbox por fila en DataTable. Al seleccionar al menos uno, aparece una barra fija en la parte inferior de la tabla con acciones contextuales: "Eliminar N seleccionados", "Cambiar estado". Se deshabilita la paginación mientras hay selección activa.

### 9.9 Auto-save de Borradores

En el formulario de respuestas de cuestionarios, el estado se guarda en `localStorage` con clave `draft-{questionnaireId}` cada 30 segundos. Al abrir el formulario, si existe un borrador guardado, se muestra un banner de recuperación.

### 9.10 Confirmación Destructiva

Todo borrado, archivado o acción irreversible pasa por `ConfirmDialog`. Para recursos importantes (eliminar proceso con pólizas), se requiere que el usuario escriba el nombre del recurso para confirmar.

### 9.11 Formularios Multi-paso

Flujos complejos como "Crear cuestionario con preguntas" usan `MultiStepForm` con indicador de progreso. Validación por paso antes de avanzar. Los datos se acumulan entre pasos y se envían en el último.

### 9.12 Responsive

- Tablas colapsan a vista de cards en viewports < 768px
- Sidebar se convierte en drawer (overlay) en mobile
- Formularios de columna única en mobile, multi-columna en desktop

### 9.13 Banner de Discrepancia Histórica

Cuando el backend retorna `warnings[]` en la respuesta de una respuesta guardada, se muestra un banner amarillo bajo el campo afectado indicando el valor anterior y el porcentaje de diferencia.

### 9.14 Navegación por Teclado

- Tab order lógico en formularios (izquierda a derecha, arriba a abajo)
- Modales atrapan el foco mientras están abiertos (`focus-trap`)
- Atajos: `Escape` cierra modales, `Enter` envía formularios de un solo campo

### 9.15 Modo de Revisión en Cuestionarios

Cuando el cuestionario está en estado RESOLVED o CLOSED, el `FormRenderer` muestra todos los campos como `disabled` con fondo gris. Las respuestas se resaltan en azul claro. Un banner superior indica "Cuestionario cerrado — solo lectura".

---

## 10. Tipos TypeScript (Interfaces)

```typescript
// types/common.ts
export type AppStatus = 'ACTIVE' | 'RESOLVED' | 'CLOSED' | 'REJECTED'
export type SinisterStatus = 'OPEN' | 'PENDING' | 'SENT' | 'CLOSED' | 'PAID'
export type SinisterType = 'PO' | 'SO'
export type UserRole = 'SUPER_ADMIN' | 'ADMIN' | 'REGISTER_USER' | 'VIEW_USER' | 'SINISTER_REGISTER_USER' | 'PROVIDER_USER'
export type AnswerType = 'NORMAL' | 'DES' | 'SUB' | 'OPTIONAL' | 'SELECTOR' | 'OPTIONALNORMAL' | 'MULTIPLE' | 'SUBOPTIONAL' | 'SELECTOREXCEL' | 'SELECTORNORMAL' | 'TABLE'

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  size: number
  pages: number
}

export interface ApiError {
  status: number
  message: string
  detail?: string
  path: string
  timestamp: string
}

// types/auth.ts
export interface JWTPayload {
  sub: string
  email: string
  name: string
  roles: UserRole[]
  exp: number
}

export interface User {
  id: string
  openUserId: string
  email: string
  name: string
  lastName?: string
  role: UserRole
  isActive: boolean
}

// types/process.ts
export interface Process {
  id: string
  name: string
  subsidiaryId: string
  startDate: string        // ISO 8601
  endDate: string
  status: AppStatus
  percentage: number
  isDeleted: boolean
  createdAt: string
  updatedAt: string
  createdBy?: string
}

export interface ProcessFilter {
  name?: string
  year?: number
  subsidiaryId?: string
  status?: AppStatus
  page?: number
  size?: number
}

export interface ProcessPolicy {
  id: string
  processId: string
  policyId: string
  policyName: string
  status: AppStatus
  percentage: number
  startDate: string
  endDate: string
  createdAt: string
}

// types/questionnaire.ts
export interface PolicyQuestionary {
  id: string
  processPolicyId: string
  questionaryId: string
  questionaryName: string
  status: AppStatus
  percentage: number
  startDate: string
  endDate: string
}

export interface Question {
  id: string
  text: string
  answerType: AnswerType
  order: number
  parentId?: string
  isRequired: boolean
  helpText?: string
  options?: QuestionOption[]
}

export interface QuestionOption {
  id: string
  questionId: string
  label: string
  value: string
}

export interface UserQuestion {
  id: string
  policyQuestionaryId: string
  questionId: string
  question: Question
  userAssigned: string
  status: AppStatus
  answer?: UserAnswer
}

export interface UserAnswer {
  id: string
  userQuestionId: string
  answer: string
  answerType: AnswerType
  userAssigned: string
  createdBy: string
  createdAt: string
  warnings?: AnswerWarning[]
}

export interface AnswerWarning {
  field: string
  currentValue: string
  historicalValue: string
  differencePercent: number
}

// types/attachment.ts
export interface Attachment {
  id: string
  name: string
  mimeType: string
  sizeBytes: number
  preview?: string     // base64 thumbnail para imágenes
  processId?: string
  processPolicyId?: string
  policyQuestionaryId?: string
  userAnswerId?: string
  createdAt: string
}

// types/sinister.ts
export interface Sinister {
  id: string
  sinisterCode: string    // POXXXX o SOXXXX
  type: SinisterType
  status: SinisterStatus
  description: string
  amount: number
  subsidiaryId: string
  reportedBy: string
  providerId?: string
  provider?: Provider
  createdAt: string
  updatedAt: string
}

export interface SinisterComment {
  id: string
  sinisterId: string
  userId: string
  userName: string
  comment: string
  createdAt: string
}

export interface SinisterStatusHistory {
  id: string
  sinisterId: string
  previousStatus: SinisterStatus
  newStatus: SinisterStatus
  changedBy: string
  changedAt: string
}

// types/provider.ts
export interface Provider {
  id: string
  name: string
  ruc: string
  email: string
  phone?: string
  address?: string
  isActive: boolean
  contacts: ProviderContact[]
}

export interface ProviderContact {
  id: string
  providerId: string
  name: string
  email: string
  phone?: string
  role?: string
}
```

---

## 11. Servicios API — axios y TanStack Query

### 11.1 Cliente axios con Interceptores

```typescript
// services/api.ts
import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '/api/v1',
  headers: { 'Content-Type': 'application/json' },
})

// Inyectar JWT en cada request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Manejo global de errores
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('access_token')
      window.location.href = '/login'
      return Promise.reject(error)
    }
    if (error.response?.status === 422) {
      const detail = error.response.data?.detail
      // Toast de validación automático
      useUiStore.getState().addToast({
        type: 'error',
        title: 'Error de validación',
        description: Array.isArray(detail)
          ? detail.map((d: any) => d.msg).join(', ')
          : detail,
      })
    }
    return Promise.reject(error)
  }
)

export default api
```

### 11.2 Patrón de Query Keys

```typescript
// Convención: ['entidad', scope, id?, filtros?]
const processKeys = {
  all: ['processes'] as const,
  lists: () => [...processKeys.all, 'list'] as const,
  list: (filters: ProcessFilter) => [...processKeys.lists(), filters] as const,
  detail: (id: string) => [...processKeys.all, 'detail', id] as const,
}

const policyKeys = {
  all: ['policies'] as const,
  byProcess: (processId: string) => [...policyKeys.all, 'by-process', processId] as const,
}

const questionnaireKeys = {
  all: ['questionnaires'] as const,
  byPolicy: (policyId: string) => [...questionnaireKeys.all, 'by-policy', policyId] as const,
  stats: (id: string) => [...questionnaireKeys.all, id, 'stats'] as const,
}
```

### 11.3 Patrón de Custom Hooks por Entidad

```typescript
// features/processes/hooks/useProcesses.ts

// --- Queries ---
export function useProcesses(filters: ProcessFilter = {}) {
  return useQuery({
    queryKey: processKeys.list(filters),
    queryFn: () => api.get<PaginatedResponse<Process>>('/processes/filter', {
      params: filters
    }).then(r => r.data),
  })
}

export function useProcess(id: string) {
  return useQuery({
    queryKey: processKeys.detail(id),
    queryFn: () => api.get<Process>(`/processes/${id}`).then(r => r.data),
    enabled: !!id,
  })
}

// --- Mutations ---
export function useCreateProcess() {
  const queryClient = useQueryClient()
  const toast = useToast()
  return useMutation({
    mutationFn: (data: CreateProcessDTO) =>
      api.post<Process>('/processes', data).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: processKeys.lists() })
      toast.success('Proceso creado', 'El proceso fue creado exitosamente')
    },
    onError: (error: AxiosError<ApiError>) => {
      toast.error('Error', error.response?.data?.message ?? 'Error al crear proceso')
    },
  })
}

export function useUpdateProcess(id: string) {
  const queryClient = useQueryClient()
  const toast = useToast()
  return useMutation({
    mutationFn: (data: UpdateProcessDTO) =>
      api.put<Process>(`/processes/${id}`, data).then(r => r.data),
    onSuccess: (updated) => {
      queryClient.setQueryData(processKeys.detail(id), updated)
      queryClient.invalidateQueries({ queryKey: processKeys.lists() })
      toast.success('Proceso actualizado')
    },
  })
}

export function useDeleteProcess() {
  const queryClient = useQueryClient()
  const toast = useToast()
  return useMutation({
    mutationFn: (id: string) => api.delete(`/processes/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: processKeys.lists() })
      toast.success('Proceso eliminado')
    },
  })
}
```

```typescript
// features/sinisters/hooks/useSinisters.ts
export function useSinisters(filters: SinisterFilter = {}) {
  return useQuery({
    queryKey: ['sinisters', 'list', filters],
    queryFn: () => api.get<PaginatedResponse<Sinister>>('/sinisters', {
      params: filters
    }).then(r => r.data),
  })
}

export function useChangeSinisterStatus(sinisterId: string) {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (status: SinisterStatus) =>
      api.put(`/sinisters/${sinisterId}/status`, { status }).then(r => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['sinisters', sinisterId] })
    },
  })
}
```

```typescript
// features/questionnaires/hooks/useAnswers.ts
export function useSubmitAnswerBatch() {
  const queryClient = useQueryClient()
  const toast = useToast()
  return useMutation({
    mutationFn: (answers: CreateAnswerDTO[]) =>
      api.post<UserAnswer[]>('/user-answers/batch', answers).then(r => r.data),
    onSuccess: (data, variables) => {
      // Revisar si hay warnings en la respuesta
      const withWarnings = data.filter(a => a.warnings && a.warnings.length > 0)
      if (withWarnings.length > 0) {
        toast.warning(
          'Discrepancias detectadas',
          `${withWarnings.length} campo(s) difieren del período anterior`
        )
      }
      queryClient.invalidateQueries({ queryKey: ['questionnaires'] })
      toast.success('Respuestas guardadas')
    },
  })
}
```

---

## 12. Tareas Programadas

### 12.1 Infraestructura Celery Beat

```python
# app/tasks/celery_app.py
celery_app.conf.beat_schedule = {
    "process-expiration-warning": {
        "task": "app.tasks.notifications.process_expiration_warning",
        "schedule": crontab(hour=8, minute=0),
    },
    "expired-process-notification": {
        "task": "app.tasks.notifications.expired_process_notification",
        "schedule": crontab(hour=9, minute=0),
    },
    "policy-expiration-warning": {
        "task": "app.tasks.notifications.policy_expiration_warning",
        "schedule": crontab(hour=10, minute=0),
    },
    "overdue-policy-notification": {
        "task": "app.tasks.notifications.overdue_policy_notification",
        "schedule": crontab(hour=11, minute=0),
    },
}
```

### 12.2 Detalle de Tareas

| Tarea | Cron | Lógica |
|---|---|---|
| Alerta expiración proceso | 8:00 AM diario | Email a 7, 3, 1 días de `end_date` de procesos ACTIVE |
| Notificación proceso expirado | 9:00 AM diario | Email para procesos expirados hace 1-5 días |
| Alerta expiración póliza | 10:00 AM diario | Email a 90, 60, 30, 7, 1 días de `end_date` en ProcessPolicy |
| Notificación póliza vencida | 11:00 AM diario | Email para ProcessPolicies pasadas de `end_date` en estado OPEN |

---

## 13. Aspectos Transversales

### 13.1 Auditoría (Audit Trail)

Middleware FastAPI intercepta POST/PUT/PATCH/DELETE exitosos y registra en `audit_history`: `entity_name`, `entity_id`, `action`, `request_data` (JSON), `timestamp`, `user_id`.

### 13.2 Manejo Global de Excepciones

**Formato estándar de error:**

```json
{
  "status": 404,
  "message": "Proceso no encontrado",
  "detail": "No existe un proceso con ID a1b2c3d4-...",
  "path": "/api/v1/processes/a1b2c3d4-...",
  "timestamp": "2025-03-25T14:30:00Z"
}
```

| Código HTTP | Uso |
|---|---|
| `400` | Datos de entrada inválidos |
| `401` | Token JWT ausente, expirado o inválido |
| `403` | Rol insuficiente |
| `404` | Entidad no encontrada o eliminada |
| `409` | Conflicto (duplicado, estado inconsistente) |
| `422` | Error de validación FastAPI |
| `500` | Error interno no controlado |

### 13.3 CORS

```python
app.add_middleware(CORSMiddleware,
    allow_origins=settings.CORS_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
)
```

---

## 14. Resumen de Configuración

### 14.1 Variables de Entorno

| Variable | Propósito |
|---|---|
| `DATABASE_URL` | Conexión SQL Server (`mssql+pyodbc://...`) |
| `JWT_SECRET` | Clave de firma HS256 |
| `JWT_EXPIRATION_HOURS` | Validez del token (default: 24) |
| `ENCRYPTION_KEY` | Clave AES para PII de usuarios |
| `CORS_ALLOWED_ORIGINS` | Orígenes CORS separados por coma |
| `OIDC_CLIENT_ID` | Client ID Azure AD |
| `OIDC_CLIENT_SECRET` | Client Secret Azure AD |
| `OIDC_REDIRECT_URI` | URL callback OIDC |
| `AZURE_AD_TENANT_ID` | Tenant ID Azure AD |
| `FRONTEND_URL` | URL base del frontend |
| `SMTP_HOST` / `SMTP_PORT` | Servidor email |
| `SMTP_USER` / `SMTP_PASSWORD` | Credenciales email |
| `EMAIL_SENDING_ENABLED` | Toggle email |
| `NOTIFICATION_EMAILS` | Destinatarios notificaciones automáticas |
| `SCHEDULER_GLOBAL_ENABLED` | Toggle master tareas programadas |
| `REDIS_URL` | Broker Celery |
| `DEBUG` | Modo debug (default: false) |
| `SINISTER_AMOUNT_THRESHOLD` | Monto umbral para PO como siniestro |
| `VITE_API_URL` | URL base API para el frontend |

---

## 15. Enums y Modelo de Estados

### 15.1 Ciclo de Vida de Entidades

```
ACTIVE  ──►  RESOLVED  ──►  CLOSED
  ▲                              │
  └──────────── REOPEN ──────────┘
                          REJECTED (excepcional)
```

### 15.2 Estados de Siniestros

```
OPEN  ──►  PENDING  ──►  SENT  ──►  CLOSED  ──►  PAID
```

### 15.3 Tabla de Enums

| Enum | Valores | Usado por |
|---|---|---|
| `AppStatus` | `ACTIVE`, `RESOLVED`, `CLOSED`, `REJECTED` | Process, ProcessPolicy, PolicyQuestionary, UserQuestion, UserAnswer |
| `PolicyStatus` | `ACTIVE`, `RESOLVED`, `CLOSED`, `REJECTED`, `EXPIRED` | Flujos específicos de póliza |
| `SinisterStatus` | `OPEN`, `PENDING`, `SENT`, `CLOSED`, `PAID` | Sinister |
| `SinisterType` | `PO`, `SO` | Sinister |
| `ActionTypes` | `REOPEN`, `CLOSED` | Acciones de proceso |
| `AnswerTypes` | `NORMAL`, `DES`, `SUB`, `OPTIONAL`, `SELECTOR`, `OPTIONALNORMAL`, `MULTIPLE`, `SUBOPTIONAL`, `SELECTOREXCEL`, `SELECTORNORMAL`, `TABLE` | UserAnswer |
| `AuditAction` | `CREATE`, `UPDATE`, `DELETE` | audit_history |
| `UserRole` | `SUPER_ADMIN`, `ADMIN`, `REGISTER_USER`, `VIEW_USER`, `SINISTER_REGISTER_USER`, `PROVIDER_USER` | Roles de seguridad |

---

## Apéndice: Migración desde Stack Legacy

| Concepto Java/Spring | Equivalente Python/FastAPI |
|---|---|
| `@RestController` | `APIRouter` de FastAPI |
| `@Service` | Clase de servicio inyectada como dependencia |
| `@Repository` (Spring Data JPA) | SQLAlchemy `AsyncSession` |
| `@Entity` + `@Table` | Modelo SQLAlchemy declarativo |
| `@Aspect` + `@AfterReturning` (AOP) | Middleware Starlette |
| `@Async` + `TaskExecutor` | `BackgroundTasks` o tarea Celery |
| `@Scheduled` (cron) | Celery Beat schedule |
| `MapStruct` DTO mapping | Schemas Pydantic con `model_validate()` |
| SAML 2.0 | **OIDC** (authlib) — Authorization Code Flow + PKCE |
| `Thymeleaf` + `openhtmltopdf` | `Jinja2` + `WeasyPrint` |
| `WAR/EAR` en JBoss EAP | Docker con Uvicorn |
