# Especificaciones Funcionales y Técnicas — Frontend
## Plataforma Administrativa PolizasSegurosBI

| Campo | Detalle |
|-------|---------|
| **Proyecto** | `app_administrativo_front` / `PolizasSegurosBI` |
| **Cliente** | Banco Internacional |
| **Versión documento** | 2.0 |
| **Fecha** | 2026-03-23 |
| **Framework** | Angular 20 · TypeScript 5.8 · Bootstrap 5.3 |
| **Autor** | Generado por análisis automatizado del repositorio |

---

## Tabla de Contenidos

1. [Descripción General](#1-descripción-general)
2. [Arquitectura Técnica](#2-arquitectura-técnica)
3. [Stack Tecnológico](#3-stack-tecnológico)
4. [Autenticación y Autorización](#4-autenticación-y-autorización)
5. [Módulos y Enrutamiento](#5-módulos-y-enrutamiento)
6. [Especificaciones Funcionales por Módulo](#6-especificaciones-funcionales-por-módulo)
7. [Modelo de Datos (Interfaces)](#7-modelo-de-datos-interfaces)
8. [Capa de Servicios](#8-capa-de-servicios)
9. [Componentes Compartidos](#9-componentes-compartidos)
10. [Pipes y Helpers](#10-pipes-y-helpers)
11. [Configuración de Entornos](#11-configuración-de-entornos)
12. [Patrones Arquitectónicos](#12-patrones-arquitectónicos)
13. [Consideraciones de Seguridad](#13-consideraciones-de-seguridad)

---

## 1. Descripción General

La **Plataforma Administrativa PolizasSegurosBI** es una aplicación web SPA (Single Page Application) desarrollada en Angular para la gestión integral de pólizas de seguros del Banco Internacional. Permite a los administradores gestionar procesos, pólizas de seguros y cuestionarios; y a los usuarios registrados completar encuestas y cuestionarios asignados.

### Objetivos del Sistema

| Objetivo | Descripción |
|----------|-------------|
| **Gestión de Procesos** | Crear, editar, visualizar y archivar procesos institucionales |
| **Gestión de Pólizas** | Administrar pólizas de seguro asociadas a procesos |
| **Gestión de Cuestionarios** | Crear y vincular cuestionarios a pólizas de seguro |
| **Encuestas de Usuario** | Permitir que usuarios registrados respondan cuestionarios asignados |
| **Control de Acceso** | Garantizar acceso diferenciado por rol mediante Azure AD |

### Despliegue

- **Empaquetado:** Archivo `.war` para servidor JBoss/WildFly
- **Base href:** `/PolizasSegurosBI/`
- **Directorio de salida:** `dist/PolizasSegurosBI/`

---

## 2. Arquitectura Técnica

### 2.1 Estructura de Directorios

```
app_administrativo_front/
└── src/
    ├── main.ts                              # Punto de entrada Angular
    ├── index.html                           # HTML raíz
    ├── styles.scss                          # Estilos globales
    ├── assets/
    │   └── config.json                      # Configuración en tiempo de ejecución
    ├── environments/
    │   ├── environment.ts                   # Desarrollo (localhost:4200)
    │   ├── environment.staging.ts           # Staging (localhost:8080)
    │   ├── environment.prod.ts              # Producción (10.1.2.6:8443)
    │   └── environment.bank.staging.ts      # Staging específico del banco
    └── app/
        ├── app.module.ts                    # Módulo raíz + configuración MSAL
        ├── app-routing.module.ts            # Enrutamiento raíz (lazy load)
        ├── app.component.ts                 # Componente raíz + init Azure AD
        ├── theme.service.ts                 # Tema dinámico (carga colores del API)
        ├── environment/
        │   ├── environment.interface.ts     # Interfaz de configuración
        │   └── environment.token.ts         # InjectionToken para DI
        ├── enums/
        │   └── app-status.enum.ts           # Estados: ACTIVE, REJECTED, RESOLVED, CLOSED
        ├── guards/
        │   └── user-can-match.guard.ts      # Guard CanMatchFn (control por rol)
        ├── helpers/
        │   └── role.helper.ts               # Función auxiliar de validación de roles
        ├── interfaces/                      # 17 interfaces TypeScript de modelos de datos
        ├── pipes/                           # 4 pipes standalone de presentación
        ├── services/                        # 18+ servicios (dominio + Azure AD)
        └── components/
            ├── common/toast/                # Componente Toast reutilizable
            ├── files-manager/               # Gestor de archivos (upload/download)
            ├── home/                        # Dashboard de administración
            ├── layout-page/                 # Layout principal con sidebar
            ├── left-bar/                    # Barra lateral de navegación
            ├── login/                       # Página de autenticación
            ├── role-redirect.component.ts   # Redirección inteligente por rol
            ├── user-surveys/                # Encuestas para usuarios registrados
            ├── processcomponents/           # Módulo lazy — Gestión de Procesos
            ├── processpoliciescomponents/   # Módulo lazy — Gestión de Pólizas
            └── processquestionnairescomponents/  # Módulo lazy — Gestión de Cuestionarios
```

### 2.2 Diagrama de Módulos

```
AppModule
├── ComponentsModule (eager)
│   ├── LayoutPageComponent
│   ├── LoginComponent
│   ├── HomeComponent
│   ├── LeftBarComponent
│   ├── ToastComponent
│   ├── FilesManagerComponent
│   ├── RoleRedirectComponent
│   ├── UserSurveyComponent
│   ├── → ProcesscomponentsModule (lazy)
│   ├── → ProcesspoliciescomponentsModule (lazy)
│   └── → ProcessquestionnairescomponentsModule (lazy)
└── MsalModule (Azure AD autenticación)
```

---

## 3. Stack Tecnológico

### 3.1 Dependencias de Producción

| Librería | Versión | Propósito |
|----------|---------|-----------|
| `@angular/core` | 20.0.5 | Framework principal |
| `@angular/router` | 20.0.5 | Enrutamiento SPA |
| `@angular/forms` | 20.0.5 | Reactive Forms |
| `@azure/msal-angular` | 3.0.23 | Autenticación Azure AD |
| `@azure/msal-browser` | 3.21.0 | Flujo OAuth2 en browser |
| `bootstrap` | 5.3.3 | Framework CSS + componentes UI |
| `bootstrap-icons` | 1.11.3 | Iconografía |
| `@ng-select/ng-select` | 15.1.3 | Componente select avanzado |
| `rxjs` | 7.8.0 | Programación reactiva |
| `typescript` | 5.8.3 | Tipado estático |

### 3.2 Herramientas de Desarrollo

| Herramienta | Versión | Propósito |
|-------------|---------|-----------|
| `@angular/cli` | 20.0.4 | Scaffolding y build |
| `karma` | 6.4.0 | Test runner |
| `jasmine-core` | 5.1.0 | Framework de testing |

### 3.3 Configuración TypeScript Relevante

```json
{
  "target": "ES2022",
  "module": "ES2022",
  "strict": true,
  "noImplicitReturns": true,
  "noImplicitOverride": true,
  "noPropertyAccessFromIndexSignature": true,
  "strictTemplates": true
}
```

### 3.4 Scripts de Build

| Comando | Descripción |
|---------|-------------|
| `npm start` | Servidor de desarrollo (localhost:4200) |
| `npm run start:staging` | Servidor con configuración staging |
| `npm run build` | Build de desarrollo |
| `npm run build:staging` | Build para ambiente staging |
| `npm run build:prod` | Build de producción optimizado |
| `npm test` | Ejecutar suite de pruebas |

---

## 4. Autenticación y Autorización

### 4.1 Autenticación — Azure Active Directory (MSAL)

La aplicación usa **Microsoft Authentication Library (MSAL)** para autenticación delegada a Azure AD / Microsoft Entra ID.

| Parámetro | Valor |
|-----------|-------|
| **Client ID** | `78f50437-3021-4ca2-8430-4ef9f2a66907` |
| **Tenant ID** | `201b2e7a-4bf7-437d-b035-7cbbe231dc50` |
| **Tipo de interacción** | Redirect (redireccionamiento completo de página) |
| **Almacenamiento de caché** | `sessionStorage` (se borra al cerrar el browser) |
| **Scopes OAuth2** | `User.Read`, `AppRoleAssignment.ReadWrite.All` |
| **Authority URL** | `https://login.microsoftonline.com/{tenantId}` |
| **Token para API** | Bearer token almacenado en `localStorage` via `BetterLocal` |

#### Flujo de Autenticación

```
1. Usuario accede a ruta protegida
2. MsalGuard intercepta → redirige a Microsoft Login
3. Microsoft autentica → redirect de vuelta a postLoginUrl
4. MsalService captura tokens del redirect
5. AzureAdService extrae rol del usuario desde ID token claims
6. roleHelper valida si el rol permite acceder a la ruta destino
7. Token de acceso se persiste en sessionStorage para llamadas subsiguientes
```

#### AzureAdService — Funcionalidades

| Función | Descripción |
|---------|-------------|
| `getSilentToken()` | Obtiene token silenciosamente; fallback a popup si falla |
| `getUserRole()` | Extrae rol del usuario desde claims del ID token |
| `getGroupRoleAssignments()` | Consulta MS Graph API para roles de grupos |
| `assignAppRole()` | Asigna roles de aplicación (requiere permiso SuperAdmin) |
| `scheduleLogout()` | Programa logout automático antes de expirar el token |

### 4.2 Autorización — Control de Acceso por Roles (RBAC)

#### Roles del Sistema

| Rol | Acceso | Descripción |
|-----|--------|-------------|
| `SuperAdmin` | Total | Administración completa del sistema |
| `Admin` | Parcial | Gestión de procesos, pólizas y cuestionarios |
| `RegisterUser` | Restringido | Solo completar encuestas/cuestionarios asignados |

#### Implementación de Guards

```typescript
// user-can-match.guard.ts — CanMatchFn
// Valida que el rol del usuario esté en data.allowedRoles de la ruta

// Uso en rutas:
{
  path: 'admin-home',
  canActivate: [MsalGuard],       // Azure AD autenticado
  canMatch: [userCanMatch],        // Rol autorizado
  data: { allowedRoles: ['Admin', 'SuperAdmin'] }
}
```

#### Pipe de Autorización en Templates

```html
<!-- Muestra elemento solo si el usuario tiene el rol -->
<button *ngIf="'Admin' | userAccess">Crear Proceso</button>
```

---

## 5. Módulos y Enrutamiento

### 5.1 Tabla de Rutas

| Ruta | Componente | Autenticado | Roles Permitidos | Descripción |
|------|-----------|-------------|-----------------|-------------|
| `/login` | `LoginComponent` | No | — | Pantalla de acceso Microsoft |
| `/home` | `RoleRedirectComponent` | Sí | Todos | Redirección según rol |
| `/admin-home` | `HomeComponent` | Sí | Admin, SuperAdmin | Dashboard administrativo |
| `/process` | `ProcesscomponentsModule` | Sí | Admin, SuperAdmin | Gestión de procesos |
| `/process-policies` | `ProcesspoliciescomponentsModule` | Sí | Admin, SuperAdmin | Gestión de pólizas |
| `/process-quest` | `ProcessquestionnairescomponentsModule` | Sí | Admin, SuperAdmin, RegisterUser | Gestión de cuestionarios |
| `/user-surveys` | `UserSurveyComponent` | Sí | RegisterUser | Vista de encuestas del usuario |

### 5.2 Sub-rutas — Módulo Procesos (`/process`)

| Ruta | Componente | Descripción |
|------|-----------|-------------|
| `/process` | `ProcessComponent` | Listado paginado de procesos |
| `/process/create-process` | `ProcessCreateComponent` | Formulario de creación |
| `/process/upload-process` | `UploadProcessArchiveComponent` | Carga de archivos al proceso |
| `/process/visualize-process` | `ProcessVisualizeComponent` | Vista detallada del proceso |
| `/process/update-process` | `ProcessUpdateComponent` | Formulario de edición |
| `/process/create-process-policies` | `ProcesspoliciesCreateComponent` | Creación de pólizas desde proceso |

### 5.3 Sub-rutas — Módulo Pólizas (`/process-policies`)

| Ruta | Componente | Descripción |
|------|-----------|-------------|
| `/process-policies` | `ProcessPoliciesComponent` | Listado de pólizas |
| `/process-policies/create` | `ProcesspoliciesCreateComponent` | Crear nueva póliza |
| `/process-policies/update` | `ProcesspoliciesUpdateComponent` | Editar póliza existente |
| `/process-policies/visualize` | `ProcesspoliciesVisualizeComponent` | Ver detalle de póliza |
| `/process-policies/upload` | `ProcesspoliciesUploadComponent` | Cargar archivos a póliza |
| `/process-policies/create-quest` | `ProcesspoliciesCreateQuestComponent` | Crear cuestionario desde póliza |

### 5.4 Sub-rutas — Módulo Cuestionarios (`/process-quest`)

| Ruta | Componente | Descripción |
|------|-----------|-------------|
| `/process-quest` | `ProcessQuestionnairesComponent` | Listado de cuestionarios |
| `/process-quest/manager` | `ProcessquestionnairesManagerComponent` | Gestión de preguntas del cuestionario |
| `/process-quest/update` | `ProcessquestionnairesUpdateComponent` | Actualizar cuestionario |
| `/process-quest/upload` | `ProcessquestionnairesUploadComponent` | Subir archivos al cuestionario |
| `/process-quest/questions-upload` | `QuestionsUploadComponent` | Carga masiva de preguntas |

---

## 6. Especificaciones Funcionales por Módulo

### 6.1 Módulo de Autenticación (Login)

**Descripción:** Pantalla de entrada que inicia el flujo de autenticación delegada a Microsoft.

**Funcionalidades:**
- Botón "Iniciar sesión con Microsoft" que desencadena `loginRedirect()`
- Redirección automática al dashboard apropiado según rol tras autenticación
- Manejo de errores de autenticación (cuenta no encontrada, permisos insuficientes)
- Verificación de si el usuario ya está autenticado (evita doble login)

**Flujo de usuario:**
```
Usuario sin sesión → /login → Clic en botón → Microsoft Login Page
→ Credenciales válidas → Redirect a /home → RoleRedirectComponent
→ Admin/SuperAdmin → /admin-home | RegisterUser → /user-surveys
```

---

### 6.2 Módulo Dashboard Admin (`/admin-home`)

**Descripción:** Pantalla de bienvenida para administradores con acceso a navegación principal.

**Funcionalidades:**
- Mensaje de bienvenida personalizado con nombre del usuario
- Menú de navegación lateral (LeftBarComponent)
- Acceso rápido a los módulos de Procesos, Pólizas y Cuestionarios
- Visualización del rol activo del usuario

**Acceso:** Solo `Admin` y `SuperAdmin`

---

### 6.3 Módulo Gestión de Procesos (`/process`)

**Descripción:** CRUD completo para la gestión de procesos institucionales.

#### 6.3.1 Listado de Procesos

**Funcionalidades:**
- Tabla paginada de procesos con filtros por: texto libre, año
- Visualización de: ID, descripción, fecha inicio, fecha fin, estado
- Badges de estado coloridos según valor (`ACTIVE`, `REJECTED`, `RESOLVED`, `CLOSED`)
- Acciones por fila: Ver detalle, Editar, Archivar/Subir documentos
- Botón para crear nuevo proceso
- Paginación del lado del servidor (parámetros: `page`, `size`, `character`, `year`)

#### 6.3.2 Crear Proceso

**Funcionalidades:**
- Formulario reactivo con campos:
  - Descripción del proceso (texto libre, requerido)
  - Fecha de inicio (date picker, requerido)
  - Fecha de fin (date picker, requerido)
  - Estado inicial: `ACTIVE` por defecto
- Validaciones en tiempo real con mensajes de error
- Redirección al listado tras creación exitosa
- Notificación toast de éxito/error

#### 6.3.3 Editar Proceso

**Funcionalidades:**
- Formulario pre-cargado con datos existentes del proceso
- Mismos campos que creación, todos editables
- Posibilidad de cambiar estado del proceso
- Botón cancelar que descarta cambios
- Notificación toast de resultado

#### 6.3.4 Visualizar Proceso

**Funcionalidades:**
- Vista de solo lectura con todos los campos del proceso
- Listado de pólizas asociadas al proceso
- Navegación a pólizas individuales
- Historial de cambios (si aplica)

#### 6.3.5 Subir Archivos al Proceso

**Funcionalidades:**
- Interface de carga de documentos al proceso
- Soporte para múltiples archivos
- Vista de archivos previamente adjuntos
- Opción de descarga/eliminación de archivos

---

### 6.4 Módulo Gestión de Pólizas (`/process-policies`)

**Descripción:** Gestión de pólizas de seguros vinculadas a procesos e instancias de cuestionarios.

#### 6.4.1 Listado de Pólizas

**Funcionalidades:**
- Tabla con: ID póliza, nombre, proceso asociado, fechas, estado
- Filtros por proceso, estado, año
- Acciones: Ver, Editar, Subir archivos, Crear cuestionario

#### 6.4.2 Crear Póliza

**Campos del formulario:**
| Campo | Tipo | Requerido | Descripción |
|-------|------|-----------|-------------|
| `namePolicy` | texto | Sí | Nombre de la póliza |
| `idInsurance` | selector | Sí | Póliza de seguro base asociada |
| `idProcess` | selector | Sí | Proceso al que pertenece |
| `dateBegin` | fecha | Sí | Fecha de inicio vigencia |
| `dateEnd` | fecha | Sí | Fecha de fin vigencia |
| `status` | enum | Auto | Estado inicial: `ACTIVE` |

#### 6.4.3 Crear Cuestionario desde Póliza

**Funcionalidades:**
- Formulario para crear un `ProcessQuestionnaire` vinculado a la póliza
- Selección del cuestionario base (`Questionnaire`)
- Definición de fechas de vigencia del cuestionario

---

### 6.5 Módulo Gestión de Cuestionarios (`/process-quest`)

**Descripción:** Administración de cuestionarios de proceso (instancias de cuestionarios asignados a pólizas).

#### 6.5.1 Listado de Cuestionarios

**Funcionalidades:**
- Tabla con: nombre, proceso, póliza, fechas, estado, porcentaje de avance
- Indicador visual de porcentaje de completitud (`percentage`)
- Filtros avanzados
- Acciones: Ver preguntas, Editar, Subir archivos, Carga masiva de preguntas

#### 6.5.2 Gestor de Preguntas (`/manager`)

**Funcionalidades:**
- Vista árbol/listado de preguntas del cuestionario
- Soporte para preguntas padre e hijas (`parentId`)
- Tipos de pregunta (texto abierto, opciones, etc.)
- Adjuntar archivos e imágenes a preguntas individuales
- Panel de respuestas asociadas con campo `showAnswer`

#### 6.5.3 Carga Masiva de Preguntas (`/questions-upload`)

**Funcionalidades:**
- Upload de archivo estructurado (Excel/CSV) con preguntas
- Validación previa del formato
- Procesamiento batch de preguntas

---

### 6.6 Módulo Encuestas de Usuario (`/user-surveys`)

**Descripción:** Interface para que usuarios con rol `RegisterUser` respondan cuestionarios asignados.

**Funcionalidades:**
- Listado de cuestionarios asignados al usuario autenticado
- Formulario dinámico de respuesta según tipo de pregunta
- Guardado parcial de respuestas (borrador)
- Envío final con cambio de estado
- Visualización de respuestas propias previas
- Soporte para adjuntar archivos como respuesta

---

### 6.7 Gestor de Archivos (`FilesManagerComponent`)

**Descripción:** Componente reutilizable para carga y descarga de archivos adjuntos.

**Funcionalidades:**
- Upload de archivos via `multipart/form-data`
- Descarga de archivos almacenados
- Listado de archivos adjuntos con metadata (nombre, tipo, tamaño)
- Eliminación de archivos
- Indicador de progreso de carga

---

## 7. Modelo de Datos (Interfaces)

### 7.1 Process — Proceso

```typescript
interface Process {
  idProcess: string;            // UUID del proceso
  processDescription: string;   // Descripción del proceso
  dateBegin: string;            // Fecha inicio (ISO 8601)
  dateEnd: string;              // Fecha fin (ISO 8601)
  status: string;               // AppStatus enum
}
```

### 7.2 InsurancePolicy — Póliza de Seguro

```typescript
interface InsurancePolicy {
  idInsurance: string;          // UUID
  nameInsurance: string;        // Nombre de la póliza
  createdAt: Date;              // Fecha de creación
  updatedAt: Date;              // Fecha de última actualización
  state: string;                // Estado
  description: string;          // Descripción
}
```

### 7.3 ProcessPolicy — Póliza de Proceso

```typescript
interface ProcessPolicy {
  idPolicy: string;             // UUID
  namePolicy: string;           // Nombre de la póliza de proceso
  idInsurance: string;          // FK → InsurancePolicy
  idProcess: string;            // FK → Process
  dateBegin: string;            // Fecha inicio vigencia
  dateEnd: string;              // Fecha fin vigencia
  status: string;               // AppStatus enum
}
```

### 7.4 Questionnaire — Cuestionario Base

```typescript
interface Questionnaire {
  idquestionnaire: string;      // UUID
  namequestionnaire: string;    // Nombre del cuestionario
  description: string;          // Descripción
  createdAt: string;            // Fecha de creación
  status: string;               // Estado
  sourceFile: string;           // Archivo origen del cuestionario
  idInsurance: string;          // FK → InsurancePolicy
}
```

### 7.5 ProcessQuestionnaire — Cuestionario de Proceso

```typescript
interface ProcessQuestionnaire {
  idQuest: string;              // UUID
  nameQuest: string;            // Nombre de la instancia
  dateBeginQuest: string;       // Fecha inicio
  dateEndQuest: string;         // Fecha fin
  status: string;               // AppStatus enum
  idQuestionnaire: string;      // FK → Questionnaire base
  idPolicy: string;             // FK → ProcessPolicy
  idProcess: string;            // FK → Process
  processDescription: string;   // Desnormalizado: descripción proceso
  nameInsurance: string;        // Desnormalizado: nombre póliza
  downloading?: boolean;        // Estado UI: descargando
  percentage?: number;          // % de preguntas respondidas
  policy?: ProcessPolicy | null; // Póliza asociada (eager load opcional)
}
```

### 7.6 Question — Pregunta

```typescript
interface Question {
  idQuestion: string;           // UUID
  idQuestionnaire: string;      // FK → Questionnaire
  typeQuestion: string;         // Tipo: texto, opción múltiple, etc.
  descriptionQuestion: string;  // Descripción de la pregunta
  questionText: string;         // Texto principal de la pregunta
  questionJson: string;         // Configuración adicional en JSON
  parentId: string;             // FK → Question padre (anidación)
  documentId: string;           // Documento de referencia asociado
  attachedFiles?: attachFileInfo[]; // Archivos adjuntos a la pregunta
  images?: questionFiles[];      // Imágenes adjuntas
  showAnswer?: boolean;          // UI: mostrar/ocultar respuesta
}
```

### 7.7 Answer — Respuesta

```typescript
interface Answer {
  idAnswer?: string;            // UUID
  idQuestion?: string;          // FK → Question
  idUser?: string;              // FK → User (interno)
  idQuest?: string;             // FK → ProcessQuestionnaire
  openIdUser?: string;          // ID del usuario Azure AD
  answerText?: string;          // Texto de la respuesta
  createdAt?: string;           // Fecha de creación
  updatedAt?: string;           // Fecha de última actualización
  status?: string;              // AppStatus enum
  documentId?: string;          // Documento adjunto
  answersDescription?: string;  // Descripción adicional
  updatedBy?: string;           // Usuario que modificó
}
```

### 7.8 User — Usuario

```typescript
interface User {
  idUser?: string;              // UUID interno
  openIdUser: string;           // Object ID de Azure AD
  name: string;                 // Nombre
  lastName: string;             // Apellido
  status: boolean;              // Activo/Inactivo
  role: string;                 // Rol en el sistema
  email?: string;               // Email corporativo
  fullName?: string;            // Nombre completo (calculado)
}
```

### 7.9 Estados del Sistema (AppStatus)

```typescript
enum AppStatus {
  ACTIVE = 'ACTIVE',       // Activo — en uso
  REJECTED = 'REJECTED',   // Rechazado — descartado
  RESOLVED = 'RESOLVED',   // Resuelto — completado exitosamente
  CLOSED = 'CLOSED',       // Cerrado — finalizado
}
```

---

## 8. Capa de Servicios

### 8.1 Patrón de Implementación

Todos los servicios de dominio siguen un **patrón Singleton con factory estático** y **no usan** el `HttpClient` de Angular. En su lugar usan una clase `HttpClient` personalizada basada en la Fetch API del browser.

```typescript
// Patrón común de todos los servicios
class ProcessService extends Common {
  private static connection: ProcessService;

  static connect(environment: Environment, router: Router): ProcessService {
    if (!ProcessService.connection) {
      ProcessService.connection = new ProcessService(environment, router);
    }
    return ProcessService.connection;
  }

  async getProcessPagination(filter: {page, size, character, year}) {
    return await this.get(`?page=${filter.page}&size=${filter.size}...`);
  }
}
```

### 8.2 Tabla de Servicios

| Servicio | Endpoint base | Responsabilidad |
|----------|---------------|-----------------|
| `ProcessService` | `/processmanager` | CRUD de Procesos |
| `InsurancePolicyService` | `/insurancePolicy` | CRUD de Pólizas de seguro |
| `ProcessPolicyService` | `/processPolicy` | CRUD de Pólizas de proceso |
| `QuestionnaireService` | `/questionnaires` | CRUD de Cuestionarios base |
| `ProcessQuestionnaireService` | `/processQuestionary` | CRUD de Instancias de cuestionario |
| `QuestionService` | `/questions` | CRUD de Preguntas |
| `AnswerService` | `/answer` | Gestión de respuestas |
| `UserService` | `/users` | Gestión de usuarios |
| `FileManagerService` | `/fileManager` | Upload/download de archivos |
| `AzureAdService` | MS Graph API | Integración Azure AD / roles |
| `LoginService` | Azure MSAL | Autenticación y tokens |
| `ThemeService` | `/theme` o config | Carga de tema dinámico |

### 8.3 Clase Base `Common`

```typescript
abstract class Common {
  protected origin: string;          // URL base de la API
  protected route: string;           // Sub-ruta del recurso
  protected http: HttpClient;        // Wrapper personalizado sobre fetch()
  protected storage: BetterLocal;    // Wrapper sobre localStorage

  // Métodos helper
  protected async get(url: string): Promise<any> { }
  protected async post(body: any, url: string): Promise<any> { }
  protected async put(body: any, url: string): Promise<any> { }
  protected async delete(id: string): Promise<any> { }
}
```

### 8.4 Patrón de Paginación

Todos los listados usan paginación del lado del servidor con el siguiente contrato:

**Request:**
```typescript
{ page: number; size: number; character?: string; year?: number }
```

**Response:**
```typescript
{ total: number; items: T[] }
```

---

## 9. Componentes Compartidos

### 9.1 LayoutPageComponent

**Propósito:** Contenedor principal de layout con sidebar.
**Estructura:** `LeftBarComponent` (sidebar) + `<router-outlet>` (contenido dinámico).

### 9.2 LeftBarComponent

**Propósito:** Navegación lateral persistente.
**Funcionalidades:**
- Links a los módulos principales según rol
- Indicador de sección activa
- Botón de cierre de sesión
- Información del usuario autenticado

### 9.3 ToastComponent

**Propósito:** Notificaciones emergentes de feedback al usuario.
**Tipos de notificación:**
- Éxito (verde) — operación completada
- Error (rojo) — operación fallida
- Advertencia (amarillo) — acción requiere atención
- Info (azul) — información general

### 9.4 FilesManagerComponent

**Propósito:** Componente reutilizable de gestión de archivos.
**Inputs:**
- `entityId: string` — ID de la entidad padre
- `entityType: string` — Tipo de entidad (proceso, póliza, etc.)
- `readonly: boolean` — Modo solo lectura

**Funcionalidades:**
- Upload con `multipart/form-data`
- Listado de archivos adjuntos
- Descarga de archivos individuales
- Eliminación (si `readonly = false`)

### 9.5 RoleRedirectComponent

**Propósito:** Componente de redirección inteligente basado en rol.
**Lógica:**
```
Admin/SuperAdmin → /admin-home
RegisterUser → /user-surveys
Sin rol → /login
```

---

## 10. Pipes y Helpers

### 10.1 Pipes Disponibles

| Pipe | Uso | Descripción |
|------|-----|-------------|
| `StatusPipe` | `{{ status \| statusText }}` | Traduce código de estado a texto legible |
| `StatusBadgePipe` | `{{ status \| statusBadge }}` | Retorna clase CSS Bootstrap para badges |
| `BorderStatusPipe` | `{{ status \| borderStatus }}` | Retorna clase CSS para bordes según estado |
| `UserAccessPipe` | `{{ 'Admin' \| userAccess }}` | `true/false` si el usuario tiene el rol |

### 10.2 roleHelper

```typescript
// Función pura para validación de roles
function roleHelper(
  allowedRoles: string[],
  userRoles: string[]
): boolean {
  return allowedRoles.some(role => userRoles.includes(role));
}
```

### 10.3 BetterLocal (Storage Wrapper)

Abstracción sobre `localStorage`/`sessionStorage` para persistencia de tokens y datos de sesión.

---

## 11. Configuración de Entornos

### 11.1 Variables por Ambiente

| Variable | Desarrollo | Staging | Producción |
|----------|-----------|---------|------------|
| `baseUrl` | `http://localhost:4200/api` | `http://localhost:8080/api` | `https://10.1.2.6:8443/api` |
| `clientId` | `78f50437-...` | `78f50437-...` | `78f50437-...` |
| `tenantId` | `201b2e7a-...` | `201b2e7a-...` | `201b2e7a-...` |
| `production` | `false` | `false` | `true` |

### 11.2 Configuración en Runtime

El archivo `src/assets/config.json` permite sobreescribir configuración en tiempo de ejecución sin necesidad de rebuild, útil para despliegues en contenedores o servidores con variables de entorno inyectadas.

### 11.3 Configuraciones de Build

| Configuración | Ambiente | Optimizaciones |
|---------------|----------|----------------|
| `development` | Local | Sin minificación, source maps habilitados |
| `staging` | QA/Test | Minificación parcial |
| `stagingBank` | QA Banco | Configuración banco específica |
| `production` | Producción | Minificación total, hashed filenames, AOT |

---

## 12. Patrones Arquitectónicos

### 12.1 Servicio Singleton con Factory Estático

En lugar de depender del sistema de Dependency Injection de Angular, los servicios de dominio usan un patrón singleton manual. Esto permite mayor control sobre el ciclo de vida y evita instancias múltiples.

**Pros:** Control explícito del ciclo de vida, compatible con fetch nativo.
**Contras:** No se beneficia de los interceptores de Angular HttpClient.

### 12.2 Tema Dinámico en Bootstrap

El `ThemeService` carga colores desde la API antes de que la aplicación termine de inicializarse (`provideAppInitializer`). Inyecta propiedades CSS personalizadas en el `:root`:

```css
:root {
  --primaryColor: #003087;
  --secondaryColor: #0066CC;
  /* ... */
}
```

Esto permite adaptar la apariencia visual según el cliente sin necesidad de builds separados.

### 12.3 Lazy Loading para Feature Modules

Los tres módulos principales (Procesos, Pólizas, Cuestionarios) se cargan bajo demanda usando `loadChildren`. Esto reduce el bundle inicial y mejora el tiempo de carga en primera visita.

### 12.4 HTTP Client Personalizado

Se implementa una clase `HttpClient` propia que envuelve la Fetch API nativa del browser, junto con `HttpHeaders` y `HttpErrorResponse` personalizados. Permite manejar `FormData` para uploads sin fricción y provee un API consistente con promesas.

### 12.5 Autorización Multi-capa

```
Capa 1: MsalGuard → ¿Usuario autenticado con Azure AD?
Capa 2: userCanMatch → ¿Rol del usuario en allowedRoles de la ruta?
Capa 3: UserAccessPipe → ¿Mostrar/ocultar elemento UI según rol?
Capa 4: API Backend → Validación de permisos en el servidor
```

---

## 13. Consideraciones de Seguridad

| Aspecto | Implementación |
|---------|---------------|
| **Autenticación** | Delegada a Microsoft Azure AD — no se almacenan credenciales localmente |
| **Tokens** | Almacenados en `sessionStorage` (se eliminan al cerrar el browser) |
| **Token API** | Bearer token enviado en header `Authorization` en cada petición |
| **RBAC** | Validado en frontend (UX) y debe validarse también en el backend |
| **CORS** | Headers configurados explícitamente en las peticiones fetch |
| **Rutas protegidas** | Doble guard (MsalGuard + userCanMatch) en todas las rutas sensibles |
| **Datos sensibles** | No se loguean tokens ni credenciales en consola en producción |
| **Scopes mínimos** | Se solicitan únicamente los permisos OAuth2 necesarios (`User.Read`) |

---

## Apéndice A — Flujo Completo de Usuario Admin

```
1. Navegar a la aplicación (/PolizasSegurosBI/)
2. Sistema detecta ausencia de sesión → redirige a /login
3. Usuario hace clic en "Iniciar sesión con Microsoft"
4. Redirect a https://login.microsoftonline.com/...
5. Usuario introduce credenciales corporativas
6. Microsoft valida y genera tokens (ID token + Access token)
7. Redirect de vuelta a la aplicación con tokens en URL hash
8. MSAL captura tokens y los almacena en sessionStorage
9. AzureAdService extrae rol del ID token claims
10. RoleRedirectComponent evalúa rol → Admin → redirige a /admin-home
11. Usuario navega a /process → listado de procesos cargado via API
12. Usuario crea nuevo proceso → POST a /processmanager
13. Toast de confirmación → regreso al listado
```

## Apéndice B — Flujo de Usuario Registrado (Encuestas)

```
1. Login Microsoft (igual que Admin)
2. Rol RegisterUser → redirige a /user-surveys
3. Lista de cuestionarios asignados al usuario
4. Usuario selecciona cuestionario → navega a /process-quest/manager
5. Sistema carga preguntas del cuestionario
6. Usuario responde preguntas (texto libre, opciones, archivos adjuntos)
7. Guardado parcial automático (status: ACTIVE)
8. Envío final → status: RESOLVED
9. Confirmación via Toast
```

---

*Documento generado automáticamente mediante análisis estático del repositorio `app_administrativo_front` — 2026-03-23*
