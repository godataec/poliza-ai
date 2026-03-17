# Especificacion Tecnica - Autenticacion (Detallada)

## 1. Objetivo
Documentar la implementacion tecnica del flujo de autenticacion/autorizacion en `poliza-ai`, desde la carga inicial en `http://localhost:5173/` hasta la validacion de JWT en backend.

## 2. Stack y Componentes
- Frontend: React + React Router + React Query + Axios.
- Backend: FastAPI + Authlib OIDC + JWT + SQLAlchemy.
- IdP: Azure AD (OIDC Authorization Code + PKCE).

## 3. Archivos Tecnicos Clave

### Frontend
- `frontend/src/main.tsx`
- `frontend/src/App.tsx`
- `frontend/src/features/auth/context/AuthContext.tsx`
- `frontend/src/features/auth/hooks/useAuth.ts`
- `frontend/src/components/shared/ProtectedRoute.tsx`
- `frontend/src/features/auth/pages/LoginPage.tsx`
- `frontend/src/features/auth/pages/CallbackPage.tsx`
- `frontend/src/features/auth/services/authService.ts`
- `frontend/src/services/api.ts`
- `frontend/src/types/auth.ts`

### Backend
- `backend/app/main.py`
- `backend/app/api/v1/auth.py`
- `backend/app/core/security.py`
- `backend/app/core/oidc.py`
- `backend/app/core/config.py`
- `backend/tests/test_auth.py`

## 4. Flujo Tecnico Paso a Paso

### 4.1 Bootstrap Frontend
1. `main.tsx` inicializa `QueryClientProvider` y `BrowserRouter`.
2. Se renderiza `App`.
3. `App` envuelve todas las rutas con `AuthProvider`.

### 4.2 Resolucion de Rutas
1. Rutas publicas: `/login`, `/auth/callback`, `/unauthorized`.
2. Rutas protegidas:
   - `/` con `<ProtectedRoute />`.
   - `/users` con `<ProtectedRoute allowedRoles={USERS_ROLES} />`.
3. `ProtectedRoute`:
   - Sin autenticacion -> `Navigate('/login')`.
   - Con rol invalido -> `Navigate('/unauthorized')`.

### 4.3 Estado de Autenticacion en Frontend
1. `AuthProvider` lee `access_token` desde `localStorage`.
2. Decodifica JWT con `jwtDecode`.
3. Si token expirado/invalido:
   - elimina `access_token`.
   - resetea estado.
   - redirige a `/login`.
4. Si token valido:
   - transforma payload a `User`.
   - expone `isAuthenticated` y `logout` por contexto.

### 4.4 Login OIDC
1. `LoginPage` redirige con `window.location.href` a `http://localhost:8000/api/v1/auth/login`.
2. Backend `/auth/login` ejecuta `oauth.azure.authorize_redirect(...)`.
3. Azure AD autentica y retorna a `/api/v1/auth/callback`.

### 4.5 Callback Backend y Emision de JWT Interno
1. `/auth/callback` ejecuta `authorize_access_token`.
2. Fusiona claims (`userinfo` + `id_token_claims`).
3. Verifica/crea usuario via `user_service.verify_and_save`.
4. Construye payload interno (`sub`, `email`, `name`, `user`, `roles`).
5. Genera JWT interno con `create_access_token`.
6. Redirige a frontend: `FRONTEND_URL/auth/callback?token=<jwt>`.

### 4.6 Callback Frontend
1. `CallbackPage` extrae `token` de query string.
2. Guarda `access_token` en `localStorage`.
3. Ejecuta `window.location.replace('/')` para rehidratar contexto.

### 4.7 Llamadas API Autenticadas
1. `api.ts` (Axios interceptor request) agrega `Authorization: Bearer <token>`.
2. Si una respuesta es `401`:
   - elimina token de `localStorage`.
   - redirige a `/login`.

### 4.8 Validacion Backend de JWT
1. `get_current_user` usa `HTTPBearer(auto_error=False)`.
2. Decodifica JWT (`decode_access_token`).
3. Obtiene `sub` y busca usuario activo en DB.
4. En error retorna `401`.
5. `require_roles` aplica autorizacion por rol cuando corresponde.

## 5. Endpoints de Autenticacion
- `GET /api/v1/auth/login`
- `GET /api/v1/auth/callback`
- `GET /api/v1/auth/me`
- `GET /api/v1/auth/validate`
- `POST /api/v1/auth/logout`

## 6. Configuracion Critica
- `API_V1_PREFIX=/api/v1`
- `OIDC_REDIRECT_URI=http://localhost:8000/api/v1/auth/callback`
- `OIDC_POST_LOGOUT_REDIRECT_URI=http://localhost:5173/login`
- `FRONTEND_URL=http://localhost:5173`
- `SessionMiddleware` habilitado antes de CORS en backend.

## 7. Diagrama Secuencial

```mermaid
sequenceDiagram
    autonumber
    participant U as Usuario (Browser)
    participant FE as Frontend (Vite/React :5173)
    participant BE as Backend (FastAPI :8000)
    participant AAD as Azure AD (OIDC)

    U->>FE: GET http://localhost:5173/
    FE->>FE: AuthProvider evalua token local
    alt No token valido
        FE-->>U: Redirect /login
        U->>FE: Click login
        FE->>BE: GET /api/v1/auth/login
        BE->>AAD: OIDC authorize_redirect
        AAD->>BE: GET /api/v1/auth/callback?code=...
        BE->>AAD: authorize_access_token
        BE->>BE: create_access_token
        BE-->>U: Redirect /auth/callback?token=JWT
        U->>FE: GET /auth/callback?token=JWT
        FE->>FE: Guarda token + reload '/'
    else Token valido
        FE->>FE: Permite rutas protegidas
    end

    FE->>BE: API call con Bearer token
    BE->>BE: get_current_user valida JWT + usuario
    BE-->>FE: 200 o 401
```

## 8. Exportar Mermaid a Imagen
1. Guardar diagrama en `flujo-auth.mmd`.
2. Instalar CLI:
   ```bash
   npm install -g @mermaid-js/mermaid-cli
   ```
3. Exportar:
   ```bash
   mmdc -i flujo-auth.mmd -o flujo-auth.png
   mmdc -i flujo-auth.mmd -o flujo-auth.svg
   mmdc -i flujo-auth.mmd -o flujo-auth.pdf
   ```

## 9. Fecha
- Generado: 2026-03-14
