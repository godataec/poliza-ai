# Autenticación — Flujo OIDC y JWT

## 1. Flujo completo de autenticación

El sistema usa **OIDC Authorization Code + PKCE** con Azure AD como proveedor de identidad. El backend genera un JWT interno (HS256) que el frontend usa para todas las peticiones protegidas.

```
┌──────────────┐        ┌─────────────────┐        ┌───────────────┐
│   Navegador  │        │  Backend FastAPI │        │   Azure AD    │
│ :5173/login  │        │  :8000          │        │ Microsoft     │
└──────┬───────┘        └────────┬────────┘        └───────┬───────┘
       │                         │                         │
       │  1. Click "Iniciar      │                         │
       │     Sesión Microsoft"   │                         │
       │  GET :8000/auth/login   │                         │
       │────────────────────────►│                         │
       │                         │  2. Genera code_        │
       │                         │     verifier (PKCE)     │
       │                         │     Guarda en sesión    │
       │                         │                         │
       │  3. 302 → Azure AD      │                         │
       │◄────────────────────────│                         │
       │                         │                         │
       │  4. Usuario escribe      │                         │
       │     usuario/contraseña  │                         │
       │─────────────────────────┼────────────────────────►│
       │                         │                         │
       │  5. Azure AD redirige   │                         │
       │     con ?code=ABC123    │                         │
       │◄────────────────────────┼─────────────────────────│
       │                         │                         │
       │  6. GET :8000/auth/     │                         │
       │     callback?code=...   │                         │
       │────────────────────────►│                         │
       │                         │  7. Intercambia code    │
       │                         │     por token de Azure  │
       │                         │─────────────────────────►
       │                         │  8. Devuelve datos      │
       │                         │     del usuario         │
       │                         │◄────────────────────────│
       │                         │                         │
       │                         │  9. Crea/actualiza      │
       │                         │     usuario en BD       │
       │                         │  10. Genera JWT interno │
       │                         │                         │
       │  11. 307 → :5173/auth/  │                         │
       │      callback?token=JWT │                         │
       │◄────────────────────────│                         │
       │                         │                         │
       │  12. CallbackPage guarda│                         │
       │      JWT en localStorage│                         │
       │  13. Redirige a /       │                         │
       │  14. HomePage visible   │                         │
```

---

## 2. Roles y URL del Callback

### URL de Callback (OIDC_REDIRECT_URI)

Es la URL registrada en Azure AD a la que Microsoft redirige después del login. **Debe coincidir exactamente** con lo configurado en el portal de Azure.

```
http://localhost:8000/api/v1/auth/callback   ← desarrollo local
https://tudominio.com/api/v1/auth/callback   ← producción
```

Si hay una diferencia de un solo carácter entre el `.env` y Azure AD, el callback falla con error de redirect_uri.

---

## 3. JWT — JSON Web Token

### Estructura

Un JWT tiene 3 partes separadas por puntos, cada una en Base64URL:

```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9          ← Header
.eyJzdWIiOiJ1dWlkLXVzdWFyaW8iLCJlbWFpbCI6Imou ← Payload
bW9udGllbEBnb2RhdGEuY29tLmVjIiwibmFtZSI6Ikp1
YW4gQ2FybG9zIiwidXNlciI6Im9pZC1henVyZSIsInJv
bGVzIjpbIlZJRVdfVVNFUiJdLCJleHAiOjE3MDAwMDB9
.SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c ← Firma HMAC-SHA256
```

### Payload decodificado

```json
{
  "sub":   "uuid-del-usuario-en-base-de-datos",
  "email": "juan.montiel@godata.com.ec",
  "name":  "Juan Carlos",
  "user":  "oid-de-azure-ad",
  "roles": ["VIEW_USER"],
  "exp":   1700000000
}
```

| Campo   | Descripción |
|---------|-------------|
| `sub`   | ID del usuario en la BD local (UUID) |
| `email` | Correo del usuario (de Azure AD) |
| `name`  | Nombre (de Azure AD) |
| `user`  | Object ID de Azure AD (identificador único en Microsoft) |
| `roles` | Rol asignado en la BD local |
| `exp`   | Unix timestamp de expiración (24h desde el login) |

### Cómo se usa en cada petición

```
Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.eyJ...
```

El backend verifica la firma con `JWT_SECRET` y extrae el usuario **sin consultar la base de datos** en cada request.

---

## 4. Sesiones y JWT

| Concepto | Comportamiento |
|----------|---------------|
| **1 JWT por login** | Cada vez que el usuario inicia sesión se genera un nuevo JWT |
| **Persistencia** | El JWT vive en `localStorage` del navegador |
| **Duración** | 24 horas (`JWT_EXPIRATION_HOURS` en `.env`) |
| **Logout** | Elimina el JWT de `localStorage`; el token deja de usarse |
| **Cierre de navegador** | El JWT persiste en `localStorage` hasta que expire |

---

## 5. Usuarios nuevos

El sistema registra usuarios automáticamente al primer login. No requiere configuración manual:

```
Usuario nuevo hace login con Microsoft
        ↓
Backend recibe sus datos de Azure AD
        ↓
verify_and_save() en user_service.py
  ├── Si NO existe en BD  →  INSERT con rol VIEW_USER
  └── Si YA existe        →  UPDATE nombre/email si cambiaron
        ↓
Se genera JWT y el usuario entra a la aplicación
```

El único paso manual es **cambiar el rol** si necesita más permisos (por defecto: `VIEW_USER`).

---

## 6. Cambio de Rol y JWT

El JWT almacena el rol en el momento del login. Si un administrador cambia el rol del usuario en la BD, el JWT activo **no se actualiza automáticamente**.

### Opciones para sincronizar el rol

| Opción | Cómo funciona | Complejidad |
|--------|---------------|-------------|
| **Logout/Login manual** | El usuario cierra sesión y vuelve a entrar | Baja |
| **Refresh en `/auth/me`** | Al cargar la app, el frontend pide un nuevo JWT con el rol actual de la BD | Media |
| **Access + Refresh token** | Token corto (15min) + refresh token largo (7 días) | Alta |

Para un sistema interno, la opción de **Logout/Login manual** o **Refresh en `/auth/me`** es suficiente.

---

## 7. Variables de entorno relacionadas

| Variable | Descripción | Ejemplo |
|----------|-------------|---------|
| `JWT_SECRET` | Clave secreta para firmar todos los tokens. **Si cambia, invalida todos los JWT activos.** | cadena aleatoria larga |
| `JWT_ALGORITHM` | Algoritmo de firma | `HS256` |
| `JWT_EXPIRATION_HOURS` | Duración del token en horas | `24` |
| `OIDC_CLIENT_ID` | Application ID registrado en Azure AD | UUID |
| `OIDC_CLIENT_SECRET` | Secreto del cliente en Azure AD | cadena |
| `OIDC_REDIRECT_URI` | URL de callback — debe coincidir con Azure AD | `http://localhost:8000/api/v1/auth/callback` |
| `SESSION_SECRET_KEY` | Clave para la sesión de PKCE (itsdangerous) | cadena aleatoria larga |
| `FRONTEND_URL` | URL del frontend para el redirect post-callback | `http://localhost:5173` |

> **Nota:** El `.env` nunca necesita cambios para agregar usuarios. Solo cambia cuando se modifica infraestructura (nuevo dominio, nueva clave, etc.).
