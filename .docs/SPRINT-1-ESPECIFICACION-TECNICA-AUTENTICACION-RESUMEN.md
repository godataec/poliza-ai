# Especificacion Tecnica - Flujo de Autenticacion (Frontend + Backend)

## 1. Objetivo
Documentar el flujo tecnico de autenticacion de `poliza-ai` desde que el usuario abre `http://localhost:5173/`, incluyendo:
- Rutas publicas y protegidas.
- Rol de `AuthProvider` y `useAuth()`.
- Endpoints de autenticacion en backend.
- Flujo OIDC con Azure AD.
- Manejo de token JWT y autorizacion por roles.
- Diagrama secuencial y como exportarlo a imagen.

## 2. Alcance
Este documento cubre:
- Frontend React/Vite (`frontend/src`).
- Backend FastAPI (`backend/app`).
- Integracion OIDC (Azure AD) y JWT interno.

No cubre:
- Provisionamiento de Azure.
- Hardening de seguridad productivo (rotacion de secretos, revocacion centralizada, etc.).

## 3. Componentes y Archivos Clave

### 3.1 Frontend (autenticacion y ruteo)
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

### 3.2 Backend (autenticacion y seguridad)
- `backend/app/main.py`
- `backend/app/api/v1/auth.py`
- `backend/app/core/security.py`
- `backend/app/core/oidc.py`
- `backend/app/core/config.py`
- `backend/tests/test_auth.py`

## 4. Conceptos Aclarados

### 4.1 "Envuelve todo con AuthProvider"
Significa que los componentes hijos de `AuthProvider` comparten el mismo contexto de autenticacion (`AuthContext`), incluyendo `user`, `token`, `isAuthenticated` y `logout`.

Referencia principal:
- `frontend/src/App.tsx` (el arbol de rutas esta dentro de `<AuthProvider>...</AuthProvider>`).

### 4.2 Que es `useAuth()`
`useAuth()` es un custom hook que encapsula `useContext(AuthContext)` para acceder al estado/acciones de autenticacion de forma sencilla desde cualquier componente hijo del provider.

Referencia principal:
- `frontend/src/features/auth/hooks/useAuth.ts`

### 4.3 Por que hay Public Routes y Protected Routes
- Public routes: accesibles sin token (ej. `/login`, `/auth/callback`, `/unauthorized`).
- Protected routes: requieren usuario autenticado (ej. `/`, `/users`).
- Algunas rutas protegidas ademas validan roles (`allowedRoles`).

Referencia principal:
- `frontend/src/App.tsx`
- `frontend/src/components/shared/ProtectedRoute.tsx`

## 5. Flujo Tecnico End-to-End

### 5.1 Inicio en Frontend
1. Usuario abre `http://localhost:5173/`.
2. `main.tsx` monta `BrowserRouter` y renderiza `<App />`.
3. `App.tsx` envuelve rutas con `AuthProvider`.
4. `AuthProvider` intenta leer `access_token` desde `localStorage` y decodificar JWT.

### 5.2 Evaluacion de Acceso
1. Ruta `/` esta dentro de `<ProtectedRoute />`.
2. Si no hay sesion valida, `ProtectedRoute` redirige a `/login`.
3. Si hay sesion valida, permite renderizar `HomePage`.

### 5.3 Login OIDC (Frontend -> Backend -> Azure AD)
1. En `/login`, el boton envia al usuario a:
   - `http://localhost:8000/api/v1/auth/login`
2. Backend inicia OIDC con `authorize_redirect` hacia Azure AD.
3. Azure AD autentica al usuario y retorna a:
   - `GET /api/v1/auth/callback?code=...`
4. Backend intercambia `code` por tokens, extrae claims y genera JWT interno.
5. Backend redirige al frontend a:
   - `http://localhost:5173/auth/callback?token=<JWT>`

### 5.4 Callback y persistencia de sesion
1. `CallbackPage` obtiene `token` del query string.
2. Guarda `access_token` en `localStorage`.
3. Ejecuta `window.location.replace('/')` para recargar app con sesion activa.

### 5.5 Llamadas API autenticadas
1. `frontend/src/services/api.ts` agrega header `Authorization: Bearer <token>` en cada request.
2. Si backend responde `401`, frontend limpia token y redirige a `/login`.

### 5.6 Validacion backend del token
1. `get_current_user` obtiene Bearer token (`HTTPBearer`).
2. Decodifica/verifica JWT (`decode_access_token`).
3. Busca usuario en DB por `sub`.
4. Si falla, responde `401`; si ok, retorna usuario autenticado.

## 6. Rutas Relevantes

### 6.1 Frontend
- `GET /` -> protegida (requiere autenticacion).
- `GET /login` -> publica.
- `GET /auth/callback` -> publica (retorno con token).
- `GET /users` -> protegida + validacion de roles.
- `GET /unauthorized` -> publica.

### 6.2 Backend
- `GET /api/v1/auth/login` -> inicia OIDC.
- `GET /api/v1/auth/callback` -> procesa callback OIDC y redirige con JWT.
- `GET /api/v1/auth/me` -> devuelve perfil autenticado.
- `GET /api/v1/auth/validate` -> valida token.
- `POST /api/v1/auth/logout` -> devuelve URL de logout Azure AD.

## 7. Dependencias Tecnicas Importantes
- `SessionMiddleware` en backend es obligatorio para el callback OIDC con authlib.
- `API_V1_PREFIX` configurado como `/api/v1`.
- `OIDC_REDIRECT_URI` default: `http://localhost:8000/api/v1/auth/callback`.
- `FRONTEND_URL` default: `http://localhost:5173`.

## 8. Diagrama Secuencial (Mermaid)

```mermaid
sequenceDiagram
    autonumber
    participant U as Usuario (Browser)
    participant FE as Frontend (Vite/React :5173)
    participant BE as Backend (FastAPI :8000)
    participant AAD as Azure AD (OIDC)

    U->>FE: GET http://localhost:5173/
    FE->>FE: main.tsx monta BrowserRouter + App
    FE->>FE: AuthProvider lee access_token (localStorage)

    alt No token o token invalido/expirado
        FE->>FE: ProtectedRoute detecta no autenticado
        FE-->>U: Redirect /login

        U->>FE: Clic "Iniciar Sesion con Microsoft"
        FE->>BE: GET /api/v1/auth/login
        BE->>AAD: authorize_redirect (OIDC + PKCE)
        AAD-->>U: Pantalla de login Microsoft
        U->>AAD: Credenciales/consentimiento
        AAD->>BE: GET /api/v1/auth/callback?code=...
        BE->>AAD: authorize_access_token (intercambia code por tokens)
        AAD-->>BE: id_token/userinfo
        BE->>BE: create_access_token (JWT interno)
        BE-->>U: Redirect http://localhost:5173/auth/callback?token=JWT
        U->>FE: GET /auth/callback?token=JWT
        FE->>FE: Guarda token en localStorage
        FE-->>U: window.location.replace("/")
    else Token valido
        FE->>FE: AuthProvider decodifica JWT y setea user
    end

    U->>FE: GET /
    FE->>FE: ProtectedRoute permite acceso
    FE-->>U: Render HomePage

    Note over FE,BE: En llamadas API posteriores
    FE->>BE: Authorization: Bearer <JWT>
    BE->>BE: get_current_user valida JWT + usuario DB
    alt JWT invalido o expirado
        BE-->>FE: 401
        FE->>FE: limpia access_token y redirige /login
    else JWT valido
        BE-->>FE: 200 + datos
    end
```

## 9. Como Convertir el Diagrama a Imagen

### 9.1 Mermaid CLI
1. Guardar el bloque Mermaid en `flujo-auth.mmd`.
2. Instalar CLI (una sola vez):
   ```bash
   npm install -g @mermaid-js/mermaid-cli
   ```
3. Exportar:
   ```bash
   mmdc -i flujo-auth.mmd -o flujo-auth.png
   mmdc -i flujo-auth.mmd -o flujo-auth.svg
   mmdc -i flujo-auth.mmd -o flujo-auth.pdf
   ```

### 9.2 Mermaid Live Editor
- Abrir `https://mermaid.live`.
- Pegar diagrama.
- Exportar a PNG/SVG/PDF.

## 10. Notas Operativas
- En el frontend, el login redirige al backend en `http://localhost:8000` para preservar flujo OIDC/PKCE y sesion del lado server.
- El token JWT interno se almacena en `localStorage` bajo `access_token`.
- La autorizacion por roles en frontend es una capa de UX; la validacion fuerte debe mantenerse en backend (`require_roles`) para endpoints sensibles.

## 11. Fecha de Documento
- Generado: 2026-03-14
