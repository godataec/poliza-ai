# Especificacion Funcional - Autenticacion

## 1. Proposito
Describir, en lenguaje funcional, como un usuario inicia sesion y accede a las rutas del sistema `poliza-ai`.

## 2. Alcance Funcional
Este flujo cubre:
- Acceso inicial al sistema.
- Inicio de sesion con Microsoft (Azure AD).
- Validacion de sesion en rutas protegidas.
- Control de acceso por roles.
- Cierre de sesion.

## 3. Actores
- Usuario final.
- Frontend (portal web).
- Backend (API).
- Proveedor de identidad Microsoft (Azure AD).

## 4. Reglas de Negocio
1. Un usuario no autenticado no puede entrar a rutas protegidas.
2. Las rutas publicas (`/login`, `/auth/callback`, `/unauthorized`) no requieren sesion.
3. La ruta principal (`/`) requiere sesion valida.
4. La ruta de usuarios (`/users`) requiere sesion valida y rol autorizado.
5. Si la sesion expira o es invalida, el sistema regresa al login.

## 5. Flujo Funcional
1. El usuario abre `http://localhost:5173/`.
2. El sistema verifica si existe una sesion activa.
3. Si no existe sesion, se redirige a `login`.
4. El usuario selecciona "Iniciar sesion con Microsoft".
5. El sistema redirige al proveedor de identidad para autenticar.
6. Tras autenticarse, el usuario retorna al sistema con una sesion valida.
7. El sistema habilita el acceso a rutas protegidas segun permisos.

## 6. Entradas y Salidas
### Entradas
- Credenciales corporativas Microsoft del usuario.
- Token de retorno del proveedor de identidad.

### Salidas
- Sesion activa del usuario en la aplicacion.
- Usuario con perfil y rol cargados.
- Redirecciones segun autenticacion/autorizacion.

## 7. Criterios de Aceptacion
1. Si el usuario no tiene sesion, al entrar a `/` es enviado a `/login`.
2. Si autentica correctamente, puede volver a `/` y ver la pantalla principal.
3. Si no tiene rol para `/users`, es enviado a `/unauthorized`.
4. Si una llamada API devuelve `401`, el sistema limpia sesion y redirige a `/login`.

## 8. Casos de Excepcion
- Token ausente en callback: redirigir a `/login`.
- Token expirado o invalido: limpiar sesion y redirigir a `/login`.
- Usuario no encontrado en backend: rechazar acceso.

## 9. Dependencias Externas
- Azure AD para autenticacion OIDC.
- API backend para emitir token interno y validar usuario.

## 10. Fecha
- Generado: 2026-03-14
