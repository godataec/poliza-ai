# Sprint 1 — Especificación Técnica

> **Proyecto:** SPS-BI — Sistema de Gestión de Pólizas y Siniestros
> **Sprint:** 1 — Autenticación y Gestión de Usuarios
> **Duración:** 2 semanas
> **Módulo:** Seguridad / Autenticación / RBAC

---

## 1. Objetivo

Implementar el flujo completo de autenticación mediante **OIDC (OpenID Connect) con Azure AD / Entra ID**, emitir un JWT interno (HS256) para autorizar peticiones a la API, y construir el módulo de gestión de usuarios con control de acceso basado en roles (RBAC). Al finalizar este sprint, el sistema tendrá login funcional, rutas protegidas y administración básica de usuarios.

---

## 2. Alcance

### 2.1 Incluido

- Flujo OIDC Authorization Code + PKCE contra Azure AD / Entra ID
- Emisión y validación de JWT interno (HS256, 24 h de expiración)
- Modelo de datos `User` con cifrado AES-256 de PII (email, name, last_name)
- RBAC con 6 roles: `SUPER_ADMIN`, `ADMIN`, `REGISTER_USER`, `VIEW_USER`, `SINISTER_REGISTER_USER`, `PROVIDER_USER`
- 7 endpoints de autenticación (`/auth/login`, `/auth/callback`, `/auth/token`, `/auth/refresh`, `/auth/validate`, `/auth/me`, `/auth/logout`)
- 2 endpoints de usuarios (`GET /users`, `GET /users/{open_user_id}`)
- Sincronización de usuarios desde Azure AD vía Microsoft Graph API
- Frontend: página de login, callback OIDC, `AuthContext`, `ProtectedRoute`, página de gestión de usuarios, logout
- Migración Alembic para la tabla `users`

### 2.2 Excluido

- Módulo de pólizas (Sprint 2+)
- Módulo de siniestros (Sprint 6+)
- CRUD completo de usuarios desde frontend (solo lectura en este sprint)
- Invitación de usuarios por email

---

## 3. Flujo de Autenticación OIDC

### 3.1 Diagrama de Flujo

```
┌──────────┐  1. Click "Iniciar Sesión"   ┌──────────────┐  2. Authorization Request   ┌──────────────┐
│  React   │─────────────────────────────►│   FastAPI     │──────(redirect)────────────►│  Azure AD    │
│ Frontend │                              │  (authlib)    │   + code_challenge (PKCE)   │  (Entra ID)  │
└──────────┘                              └──────────────┘                              └──────────────┘
     ▲                                           │                                             │
     │                                           │   3. Usuario se autentica                   │
     │  7. Bearer JWT en                         │      en Azure AD (login UI)                 │
     │     peticiones API                        │                                             │
     │                                           │   4. Redirect con authorization_code        │
     │  6. Redirect a /auth/callback             │      a /api/v1/auth/callback                │
     │     con ?token=<JWT interno>              │◄────────────────────────────────────────────┘
     │                                           │
     │                                           │   5. Token Exchange:
     │                                           │      POST /oauth2/v2.0/token
     │                                           │      → code + code_verifier
     │                                           │      ← id_token + access_token
     │                                           │
     └───────────────────────────────────────────┘
                        6b. Genera JWT interno (HS256, 24h)
                            Claims: sub, email, name, user, roles
```

### 3.2 Descripción del Flujo

| Paso | Actor | Descripción |
|------|-------|-------------|
| 1 | Frontend | Usuario hace clic en "Iniciar Sesión" → `GET /api/v1/auth/login` |
| 2 | Backend | Genera `code_verifier` + `code_challenge` (PKCE/S256), redirige a Azure AD |
| 3 | Azure AD | Usuario ingresa credenciales corporativas (MFA gestionada por Azure AD) |
| 4 | Azure AD | Redirige a `/api/v1/auth/callback?code=...&state=...` |
| 5 | Backend | Intercambia `code` + `code_verifier` por `id_token` y `access_token` |
| 6 | Backend | Extrae claims del `id_token`, upsert del usuario en BD, emite JWT interno |
| 6b | Backend | Redirige al frontend: `{FRONTEND_URL}/auth/callback?token=<JWT>` |
| 7 | Frontend | Almacena JWT en `localStorage`, redirige al dashboard |

### 3.3 Capas de Seguridad

| Capa | Rutas | Mecanismo |
|------|-------|-----------|
| Público | `/health`, `/docs`, `/redoc`, `/openapi.json` | Sin autenticación |
| OIDC | `/api/v1/auth/login`, `/api/v1/auth/callback`, `/api/v1/auth/logout` | Manejo OIDC (authlib) |
| JWT Bearer | Resto de `/api/v1/**` | `Authorization: Bearer <token>` |

---

## 4. Especificación por Tarea

### 4.1 Tarea 1.1 — `app/core/security.py`

**Descripción:** Módulo central de seguridad: generación/validación de JWT y dependencias de autorización FastAPI.

**Funciones a implementar:**

| Función | Firma | Descripción |
|---------|-------|-------------|
| `create_access_token` | `(data: dict, expires_delta: timedelta \| None) → str` | Genera JWT HS256 con `exp` |
| `decode_access_token` | `(token: str) → dict` | Decodifica JWT, lanza `JWTError` si inválido/expirado |
| `get_current_user` | `async (credentials, db) → User` | Dependencia FastAPI: extrae usuario del Bearer token |
| `require_roles` | `(*roles: str) → Depends` | Fábrica de dependencias para verificar roles |

**Claims del JWT:**

```json
{
  "sub":   "<uuid del usuario>",
  "email": "juan.montiel@godata.com.ec",
  "name":  "Juan Carlos",
  "user":  "jcmontie",
  "roles": ["ADMIN"],
  "exp":   20291231
}
```

**Implementación de referencia:**

```python
# app/core/security.py
from datetime import datetime, timedelta
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.api.deps import get_db

bearer_scheme = HTTPBearer()

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(hours=settings.JWT_EXPIRATION_HOURS))
    to_encode["exp"] = expire
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

def decode_access_token(token: str) -> dict:
    return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
):
    from app.models.user import User
    try:
        payload = decode_access_token(credentials.credentials)
        user_id: str = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido o expirado")
    user = await db.get(User, user_id)
    if not user or user.is_deleted or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario no encontrado o inactivo")
    return user

def require_roles(*roles: str):
    async def role_checker(current_user=Depends(get_current_user)):
        if current_user.role not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Permisos insuficientes")
        return current_user
    return role_checker
```

---

### 4.2 Tarea 1.2 — `app/core/oidc.py`

**Descripción:** Configura el cliente OAuth/OIDC usando `authlib` para integrarse con Azure AD / Entra ID.

**Implementación de referencia:**

```python
# app/core/oidc.py
from authlib.integrations.starlette_client import OAuth
from app.core.config import settings

oauth = OAuth()
oauth.register(
    name="azure",
    client_id=settings.OIDC_CLIENT_ID,
    client_secret=settings.OIDC_CLIENT_SECRET,
    server_metadata_url=(
        f"https://login.microsoftonline.com/{settings.AZURE_AD_TENANT_ID}"
        f"/v2.0/.well-known/openid-configuration"
    ),
    client_kwargs={
        "scope": "openid email profile",
        "code_challenge_method": "S256",  # PKCE
    },
)
```

**Requisitos:**
- `authlib` ya está en `requirements.txt` (1.4.1)
- Requiere `itsdangerous` para firmar la sesión de estado OIDC (Starlette middleware)
- Agregar `SessionMiddleware` en `main.py` con `SECRET_KEY` desde `settings.JWT_SECRET`

---

### 4.3 Tarea 1.3 — Modelo `User` (SQLAlchemy)

**Archivo:** `app/models/user.py`

**Campos:**

| Campo | Tipo SQL Server | Tipo Python | Nullable | Descripción |
|-------|----------------|-------------|----------|-------------|
| `id` | `UNIQUEIDENTIFIER` | `uuid.UUID` | NO (PK) | Heredado de BaseModel |
| `open_user_id` | `VARCHAR(255)` | `str` | NO | Object ID de Azure AD (único) |
| `email` | `VARCHAR(500)` | `str` | NO | Email cifrado AES-256 |
| `name` | `VARCHAR(500)` | `str` | NO | Nombre cifrado AES-256 |
| `last_name` | `VARCHAR(500)` | `str` | YES | Apellido cifrado AES-256 |
| `role` | `VARCHAR(50)` | `UserRole` | NO | Rol del usuario (enum) |
| `is_active` | `BIT` | `bool` | NO (def: True) | Estado activo/inactivo |
| `is_deleted` | `BIT` | `bool` | NO (def: False) | Heredado de BaseModel |
| `created_at` | `DATETIME` | `datetime` | NO | Heredado de BaseModel |
| `updated_at` | `DATETIME` | `datetime` | YES | Heredado de BaseModel |
| `created_by` | `UNIQUEIDENTIFIER` | `uuid.UUID` | YES | Heredado de BaseModel |
| `updated_by` | `UNIQUEIDENTIFIER` | `uuid.UUID` | YES | Heredado de BaseModel |

**Restricciones:**
- `UNIQUE` sobre `open_user_id`
- `UNIQUE` sobre `email` (valor cifrado; unicidad en texto claro garantizada por Azure AD)
- Índice sobre `email` para búsquedas

**Implementación de referencia:**

```python
# app/models/user.py
from sqlalchemy import Column, String, Boolean
from app.models.base import BaseModel
from app.models.enums import UserRole

class User(BaseModel):
    __tablename__ = "users"

    open_user_id = Column(String(255), unique=True, nullable=False, index=True)
    email        = Column(String(500), unique=True, nullable=False)
    name         = Column(String(500), nullable=False)
    last_name    = Column(String(500), nullable=True)
    role         = Column(String(50),  nullable=False, default=UserRole.VIEW_USER)
    is_active    = Column(Boolean,     nullable=False, default=True)
```

---

### 4.4 Tarea 1.4 — `UserService` + `EncryptionService`

#### 4.4.1 `app/services/encryption.py`

Módulo de cifrado/descifrado AES-256-CBC para campos PII.

| Función | Descripción |
|---------|-------------|
| `encrypt(value: str) → str` | Cifra el texto y retorna base64 url-safe |
| `decrypt(value: str) → str` | Descifra base64 url-safe y retorna texto plano |

**Dependencias:** `cryptography` (ya incluida transitivamente por `python-jose[cryptography]`)

**Algoritmo:** AES-256-CBC con IV aleatorio de 16 bytes prefijado al ciphertext.

#### 4.4.2 `app/services/user_service.py`

| Método | Firma | Descripción |
|--------|-------|-------------|
| `verify_and_save` | `async (db, email, name, roles, open_user_id) → User` | Upsert: busca por `open_user_id`, crea si no existe, actualiza si cambió |
| `get_all` | `async (db, skip, limit) → list[User]` | Lista usuarios activos (no eliminados) |
| `get_by_open_user_id` | `async (db, open_user_id) → User \| None` | Busca por ID de Azure AD |
| `deactivate` | `async (db, user_id) → User` | Soft-deactivate: `is_active = False` |

**Reglas de `verify_and_save`:**
1. Cifrar `email`, `name` antes de persistir.
2. Si el usuario no existe → crear con rol `VIEW_USER` por defecto.
3. Si el usuario ya existe → actualizar `name`, `last_name` si cambiaron.
4. El `role` solo se modifica mediante el endpoint de administración, nunca en el login.

---

### 4.5 Tarea 1.5 — Endpoints de Autenticación

**Prefijo:** `/api/v1/auth`
**Router:** `app/api/v1/auth.py`

| Método | Ruta | Auth requerida | Descripción |
|--------|------|----------------|-------------|
| `GET` | `/login` | No | Redirige al IdP de Azure AD (inicia OIDC) |
| `GET` | `/callback` | No | Recibe `code`, intercambia tokens, emite JWT interno |
| `POST` | `/token` | No | Recibe `id_token` directamente (SPA flow alternativo) |
| `POST` | `/refresh` | JWT válido | Renueva el JWT interno antes de que expire |
| `GET` | `/validate` | JWT válido | Valida que el token actual es válido (retorna 200 o 401) |
| `GET` | `/me` | JWT válido | Retorna el perfil del usuario autenticado |
| `POST` | `/logout` | JWT válido | Retorna la URL de logout de Azure AD (RP-Initiated) |

**Response de `GET /auth/me`:**

```json
{
  "id": "uuid-del-usuario",
  "email": "juan.montiel@bancointernacional.com",
  "name": "Juan Carlos",
  "last_name": "Montiel",
  "role": "ADMIN",
  "is_active": true
}
```

**Response de `POST /auth/logout`:**

```json
{
  "logout_url": "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/logout?post_logout_redirect_uri=..."
}
```

---

### 4.6 Tarea 1.6 — Logout OIDC (RP-Initiated)

**Descripción:** Al hacer logout, la app redirige al endpoint de logout de Azure AD para invalidar la sesión del usuario en el IdP.

**URL de logout de Azure AD:**

```
https://login.microsoftonline.com/{AZURE_AD_TENANT_ID}/oauth2/v2.0/logout
  ?post_logout_redirect_uri={OIDC_POST_LOGOUT_REDIRECT_URI}
```

**Flujo:**
1. Frontend llama `POST /api/v1/auth/logout`
2. Backend retorna la `logout_url`
3. Frontend elimina el JWT de `localStorage`
4. Frontend redirige al usuario a la `logout_url`
5. Azure AD cierra la sesión y redirige a `OIDC_POST_LOGOUT_REDIRECT_URI` (ej: `/login`)

---

### 4.7 Tarea 1.7 — Sincronización Azure AD

**Endpoint:** `POST /api/v1/settings/sync-azure-ad-users`
**Roles requeridos:** `SUPER_ADMIN`, `ADMIN`
**Router:** `app/api/v1/settings.py`

**Flujo:**
1. Backend obtiene un token de Microsoft Graph API usando `client_credentials` flow.
2. Llama `GET https://graph.microsoft.com/v1.0/users` para obtener usuarios del tenant.
3. Por cada usuario de Azure AD → llama `user_service.verify_and_save()`.
4. Retorna resumen: `{ "created": N, "updated": N, "total": N }`.

**Dependencias:** `httpx` (ya en `requirements.txt`)

**Variables de entorno usadas:** `AZURE_AD_TENANT_ID`, `AZURE_AD_CLIENT_ID`, `AZURE_AD_CLIENT_SECRET`

---

### 4.8 Tarea 1.8 — Endpoints de Usuarios

**Prefijo:** `/api/v1/users`
**Router:** `app/api/v1/users.py`
**Roles requeridos:** `SUPER_ADMIN`, `ADMIN`

| Método | Ruta | Descripción |
|--------|------|-------------|
| `GET` | `/users` | Lista paginada de usuarios activos |
| `GET` | `/users/{open_user_id}` | Detalle de un usuario por su ID de Azure AD |

**Response de `GET /users`:**

```json
{
  "users": [
    {
      "id": "uuid",
      "open_user_id": "azure-object-id",
      "email": "juan@bancointernacional.com",
      "name": "Juan Carlos",
      "last_name": "Montiel",
      "role": "ADMIN",
      "is_active": true
    }
  ],
  "total": 42,
  "skip": 0,
  "limit": 20
}
```

---

### 4.9 Tarea 1.9 — Frontend: Login, Callback OIDC, AuthContext

**Archivos a crear:**

| Archivo | Descripción |
|---------|-------------|
| `features/auth/pages/LoginPage.tsx` | Página de login con botón "Iniciar Sesión con Microsoft" |
| `features/auth/pages/CallbackPage.tsx` | Extrae `?token=` de la URL, almacena en localStorage, redirige |
| `features/auth/context/AuthContext.tsx` | Context + Provider: expone `user`, `token`, `login()`, `logout()` |
| `features/auth/hooks/useAuth.ts` | Hook de conveniencia: `const { user, logout } = useAuth()` |
| `features/auth/services/authService.ts` | Funciones: `getMe()`, `logout()` usando `api.ts` |
| `types/auth.ts` | Tipos TypeScript: `User`, `AuthContextType`, `JWTPayload` |

**Flujo del frontend:**
1. `LoginPage` → clic → `window.location.href = '/api/v1/auth/login'`
2. Redirect a Azure AD → usuario se autentica
3. Redirect a `/auth/callback?token=<JWT>` (ruta React)
4. `CallbackPage` → `localStorage.setItem('access_token', token)` → redirect a `/`
5. `AuthContext` → lee token de localStorage → decodifica claims → expone `user`

**Actualización de `App.tsx`:**

```
/ (dashboard)          → ProtectedRoute → DashboardPage
/login                 → LoginPage
/auth/callback         → CallbackPage
/users                 → ProtectedRoute (roles: SUPER_ADMIN, ADMIN) → UsersPage
```

---

### 4.10 Tarea 1.10 — Frontend: `ProtectedRoute`

**Archivo:** `components/shared/ProtectedRoute.tsx`

**Comportamiento:**
- Si no hay token en localStorage → redirect a `/login`
- Si el token está expirado (verificar `exp` del JWT decodificado) → limpiar token → redirect a `/login`
- Si `allowedRoles` está definido y el rol del usuario no está en la lista → mostrar `403 Forbidden` o redirect
- Si todo OK → renderizar `<Outlet />` o `children`

---

### 4.11 Tarea 1.11 — Frontend: Página de Gestión de Usuarios

**Archivo:** `features/users/pages/UsersPage.tsx`

**Funcionalidad:**
- Tabla con listado de usuarios paginado (TanStack Query → `GET /users`)
- Columnas: nombre, email, rol, estado activo
- Click en fila → panel lateral o modal con detalle completo
- Solo accesible para `SUPER_ADMIN` y `ADMIN`

**Hooks a crear:**
- `features/users/hooks/useUsers.ts` → `useQuery` para `GET /users`
- `features/users/hooks/useUser.ts` → `useQuery` para `GET /users/{open_user_id}`
- `features/users/services/usersService.ts` → funciones de API

---

### 4.12 Tarea 1.12 — Frontend: Logout

**Descripción:** Al hacer logout, limpiar el estado local y redirigir al usuario al IdP para invalidar la sesión.

**Flujo:**
1. Usuario clic en "Cerrar Sesión"
2. Llamar `POST /api/v1/auth/logout` → obtener `logout_url`
3. Eliminar `access_token` de localStorage
4. Limpiar estado de `AuthContext` (`user = null`)
5. `window.location.href = logout_url` → Azure AD cierra sesión → redirect a `/login`

---

## 5. Migración de Base de Datos

**Archivo de migración:** `alembic/versions/xxxx_create_users_table.py`

```bash
# Generar
docker compose exec backend alembic revision --autogenerate -m "create_users_table"

# Aplicar
docker compose exec backend alembic upgrade head
```

**Tabla generada:** `users` con todos los campos del modelo `User`.

---

## 6. Actualizaciones a Archivos Existentes

| Archivo | Cambio |
|---------|--------|
| `app/main.py` | Agregar `SessionMiddleware` (requerido por authlib para estado OIDC); registrar routers `auth`, `users`, `settings` |
| `app/api/v1/__init__.py` | Incluir nuevos routers |
| `app/api/deps.py` | Agregar `get_current_user`, `require_roles` re-exportados desde `security.py` |
| `requirements.txt` | Agregar `itsdangerous==2.2.0` (SessionMiddleware) |
| `frontend/src/App.tsx` | Agregar rutas `/login`, `/auth/callback`, `/users`, envolver con `AuthProvider` |

---

## 7. Dependencias Nuevas

### Backend

| Paquete | Versión | Motivo |
|---------|---------|--------|
| `itsdangerous` | `2.2.0` | `SessionMiddleware` de Starlette para estado OIDC |

> `authlib`, `python-jose[cryptography]`, `httpx` ya estaban en `requirements.txt`.

### Frontend

No se agregan dependencias nuevas. Se usarán:
- `jwt-decode` (incluir si no está) para decodificar JWT en el cliente

Verificar si `jwt-decode` está ya en `package.json`. Si no:
```bash
npm install jwt-decode
```

---

## 8. Estructura de Archivos Nuevos

```
backend/app/
├── core/
│   ├── security.py          ← NUEVO: JWT + RBAC
│   └── oidc.py              ← NUEVO: Cliente OIDC authlib
├── models/
│   └── user.py              ← NUEVO: Modelo User SQLAlchemy
├── schemas/
│   └── user.py              ← NUEVO: Pydantic schemas (UserResponse, UserListResponse)
├── services/
│   ├── encryption.py        ← NUEVO: AES-256 encrypt/decrypt
│   └── user_service.py      ← NUEVO: CRUD + verify_and_save
└── api/v1/
    ├── auth.py              ← NUEVO: 7 endpoints de autenticación
    ├── users.py             ← NUEVO: 2 endpoints de usuarios
    └── settings.py          ← NUEVO: sync-azure-ad-users

frontend/src/
├── types/
│   └── auth.ts              ← NUEVO: User, AuthContextType, JWTPayload
├── features/
│   ├── auth/
│   │   ├── context/
│   │   │   └── AuthContext.tsx      ← NUEVO
│   │   ├── hooks/
│   │   │   └── useAuth.ts           ← NUEVO
│   │   ├── pages/
│   │   │   ├── LoginPage.tsx        ← NUEVO
│   │   │   └── CallbackPage.tsx     ← NUEVO
│   │   └── services/
│   │       └── authService.ts       ← NUEVO
│   └── users/
│       ├── hooks/
│       │   ├── useUsers.ts          ← NUEVO
│       │   └── useUser.ts           ← NUEVO
│       ├── pages/
│       │   └── UsersPage.tsx        ← NUEVO
│       └── services/
│           └── usersService.ts      ← NUEVO
└── components/
    └── shared/
        └── ProtectedRoute.tsx       ← NUEVO
```

---

## 9. Casos de Prueba

### 9.1 Pruebas Unitarias (Backend)

| ID | Prueba | Archivo | Criterio de Aceptación |
|----|--------|---------|------------------------|
| T1.1 | Generación de JWT con claims correctos | `tests/test_auth.py` | Token decodificado contiene `sub`, `email`, `user`, `roles`, `exp` |
| T1.2 | JWT expirado retorna 401 | `tests/test_auth.py` | `decode_access_token()` lanza `JWTError`, endpoint retorna `401` |
| T1.3 | `get_current_user` con token válido retorna el usuario | `tests/test_auth.py` | Usuario retornado con email y roles correctos |
| T1.4 | `require_roles("SUPER_ADMIN")` rechaza usuario con rol `REGISTER_USER` | `tests/test_auth.py` | Retorna `403 Forbidden` |
| T1.5 | Cifrado AES-256 de PII: `decrypt(encrypt(x)) == x` | `tests/test_encryption.py` | Round-trip idéntico |

### 9.2 Pruebas de Integración (Backend)

| ID | Prueba | Archivo | Criterio de Aceptación |
|----|--------|---------|------------------------|
| T1.6 | `GET /auth/callback` con `authorization_code` válido genera JWT | `tests/test_auth.py` | Redirect con `?token=...`, JWT decodificable y válido |
| T1.7 | `GET /auth/me` sin token retorna 401 | `tests/test_auth.py` | Response `401 Unauthorized` |
| T1.8 | `GET /auth/me` con token válido retorna perfil del usuario | `tests/test_auth.py` | Response contiene `email`, `name`, `role` |
| T1.9 | `GET /users` con rol Admin retorna lista de usuarios | `tests/test_users.py` | Response `200` con `{ "users": [...], "total": N }` |
| T1.10 | `GET /users` con rol RegisterUser retorna 403 | `tests/test_users.py` | Response `403 Forbidden` |
| T1.11 | Sincronización Azure AD crea/actualiza usuarios | `tests/test_settings.py` | Usuarios creados con roles mapeados correctamente |

### 9.3 Pruebas E2E (Frontend)

| ID | Prueba | Criterio de Aceptación |
|----|--------|------------------------|
| T1.12 | Login redirige al IdP de Azure AD | Click en "Iniciar Sesión" → redirect a `login.microsoftonline.com` |
| T1.13 | Callback OIDC almacena JWT y redirige al dashboard | Token en `localStorage`, usuario en `/` |
| T1.14 | Ruta protegida sin auth redirige a login | Acceso a `/users` sin token → redirect a `/login` |
| T1.15 | Logout limpia token y redirige | Token eliminado de `localStorage`, usuario en `/login` |

### 9.4 Código de Prueba de Referencia

```python
# tests/test_auth.py
import pytest
from httpx import AsyncClient

class TestJWT:
    def test_create_token_has_required_claims(self):
        """T1.1: JWT generado contiene sub, email, roles, exp"""
        from app.core.security import create_access_token
        from jose import jwt as jose_jwt
        from app.core.config import settings

        token = create_access_token({"sub": "test-id", "email": "test@test.com", "roles": ["ADMIN"]})
        payload = jose_jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])

        assert "sub" in payload
        assert "email" in payload
        assert "roles" in payload
        assert "exp" in payload

    def test_expired_token_raises_401(self):
        """T1.2: Token expirado lanza JWTError"""
        from datetime import timedelta
        from app.core.security import create_access_token, decode_access_token
        from jose import JWTError

        token = create_access_token({"sub": "x"}, expires_delta=timedelta(seconds=-1))
        with pytest.raises(JWTError):
            decode_access_token(token)

class TestAuth:
    async def test_me_without_token(self, client: AsyncClient):
        """T1.7: GET /auth/me sin token retorna 401"""
        response = await client.get("/api/v1/auth/me")
        assert response.status_code == 401

    async def test_me_with_valid_token(self, authenticated_client: AsyncClient):
        """T1.8: GET /auth/me con token retorna perfil"""
        response = await authenticated_client.get("/api/v1/auth/me")
        assert response.status_code == 200
        data = response.json()
        assert "email" in data
        assert "role" in data

class TestEncryption:
    def test_aes_encrypt_decrypt_roundtrip(self):
        """T1.5: Cifrado AES-256 round-trip idéntico"""
        from app.services.encryption import encrypt, decrypt

        original = "juan.montiel@bancointernacional.com"
        encrypted = encrypt(original)
        assert encrypted != original
        assert decrypt(encrypted) == original

    def test_different_values_produce_different_ciphertexts(self):
        """T1.5b: Valores distintos → cifrados distintos"""
        from app.services.encryption import encrypt

        assert encrypt("valor_a") != encrypt("valor_b")
```

---

## 10. Criterios de Salida del Sprint 1

El Sprint 1 se considera **completado** cuando se cumplen TODOS los siguientes criterios:

| # | Criterio | Verificación |
|---|----------|-------------|
| 1 | `GET /api/v1/auth/login` redirige a `login.microsoftonline.com` | T1.12 |
| 2 | `GET /api/v1/auth/callback` con código válido retorna JWT | T1.6 |
| 3 | `GET /api/v1/auth/me` con JWT válido retorna perfil | T1.8 |
| 4 | `GET /api/v1/auth/me` sin JWT retorna `401` | T1.7 |
| 5 | `GET /api/v1/users` con rol `REGISTER_USER` retorna `403` | T1.10 |
| 6 | Cifrado AES-256 round-trip correcto en campos PII | T1.5 |
| 7 | Migración Alembic de tabla `users` aplica sin errores | Manual |
| 8 | Frontend muestra página de Login | T1.12 |
| 9 | `ProtectedRoute` bloquea acceso sin token | T1.14 |
| 10 | Logout elimina token y cierra sesión en Azure AD | T1.15 |
| 11 | Todos los tests unitarios e integración pasan (`pytest -v`) | CI |
| 12 | Pipeline CI/CD en verde | GitHub Actions |

---

## 11. Decisiones Arquitectónicas

| # | Decisión | Justificación |
|---|----------|---------------|
| ADR-11 | OIDC Authorization Code + PKCE en lugar de Implicit Flow | PKCE es el estándar actual recomendado por OAuth 2.1; protege contra code interception attacks |
| ADR-12 | JWT interno propio (no usar el `access_token` de Azure AD) | El JWT interno puede contener claims de la app (roles locales) y tiene TTL controlado |
| ADR-13 | Cifrado AES-256 de campos PII (email, name) | Cumple requisito de seguridad bancaria para datos personales en reposo |
| ADR-14 | `open_user_id` como identificador externo de Azure AD | Desacopla el ID interno de la app del Object ID de Azure AD |
| ADR-15 | `SessionMiddleware` para estado OIDC | authlib requiere sesión del lado del servidor para almacenar `state` y `code_verifier` durante el flujo PKCE |
| ADR-16 | JWT almacenado en `localStorage` (no cookie) | Simplicidad; trade-off aceptado dado que el frontend y API comparten el mismo dominio en producción |
