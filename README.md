<div align="center">

<img src="app/static/img/logo_prevex.png" alt="PREVEX" width="150">

# PREVEX

### Sistema de Gestión de Seguridad y Prevención de Riesgos Laborales

![Python](https://img.shields.io/badge/Python-3.12.10-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1.3-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-Compatible-0078D4)
![Version](https://img.shields.io/badge/Version-1.0.0-orange)

**Prevención, organización y seguimiento de la seguridad laboral.**

[Descargar para Windows](https://github.com/Antoniox36/PREVEX/releases/download/V.1.0.0/PREVEX.exe)
·
[Ver versiones](https://github.com/Antoniox36/PREVEX/releases)
·
[Progreso del proyecto](docs/PROGRESO.md)

</div>

---

## Descripción

PREVEX es un sistema de gestión de seguridad y prevención
de riesgos laborales desarrollado para facilitar la
identificación, evaluación, registro y seguimiento de las
condiciones de seguridad dentro de una organización.

El sistema centraliza la información del personal, las
áreas de trabajo, los riesgos identificados, los accidentes
e incidentes, los equipos de protección personal y las
medidas correctivas.

Su arquitectura permite utilizarlo localmente mediante
un navegador web, manteniendo la información almacenada
en una base de datos SQLite y permitiendo trabajar sin
conexión a internet.

El proyecto fue desarrollado con fines académicos,
utilizando una organización ficticia y datos de demostración.

---

## Características principales

- Autenticación y control de acceso mediante roles.
- Panel de indicadores y estadísticas.
- Gráficas interactivas.
- Gestión de empleados y expedientes laborales.
- Administración de áreas y puestos de trabajo.
- Evaluación de riesgos mediante una matriz de 5 × 5.
- Registro de accidentes e incidentes.
- Control de inventario de equipos de protección personal.
- Programación de inspecciones.
- Registro de hallazgos.
- Asignación y seguimiento de medidas correctivas.
- Notificaciones de actividades pendientes.
- Exportación de reportes PDF y Excel.
- Administración de cuentas de usuario.
- Configuración de información empresarial.
- Generación de respaldos SQLite.
- Funcionamiento sin conexión a internet.
- Distribución mediante un ejecutable para Windows.

---

## Módulos del sistema

| Módulo | Descripción |
|---|---|
| Resumen | Indicadores, gráficas y actividades pendientes. |
| Personal | Administración de empleados y expedientes laborales. |
| Áreas | Organización de las áreas de trabajo. |
| Puestos | Administración de los puestos laborales. |
| Riesgos | Identificación, evaluación y clasificación de riesgos. |
| Incidentes | Registro de accidentes, incidentes y participantes. |
| Equipos de protección | Inventario, disponibilidad y entregas de equipos. |
| Inspecciones | Programación, realización y registro de hallazgos. |
| Medidas correctivas | Asignación, ejecución, verificación y cierre. |
| Reportes | Generación de documentos PDF y Excel. |
| Configuración | Información empresarial, usuarios y respaldos. |

---

## Roles de usuario

### Administrador

Responsable de la administración general del sistema.

- Gestión de los módulos operativos.
- Administración de cuentas de usuario.
- Configuración de información empresarial.
- Gestión de accesos.
- Restablecimiento de contraseñas.
- Generación de respaldos de la base de datos.

### Supervisor

Responsable del seguimiento de las actividades
operativas de seguridad laboral.

- Consulta de indicadores.
- Gestión de riesgos laborales.
- Registro de accidentes e incidentes.
- Gestión de equipos de protección.
- Realización de inspecciones.
- Seguimiento de medidas correctivas.
- Consulta y generación de reportes.

El módulo de configuración se encuentra restringido
al rol de administrador.

---

## Flujo de trabajo

PREVEX permite mantener la trazabilidad de las actividades
de prevención y seguimiento de riesgos laborales.

```mermaid
flowchart TD
    A[Identificación del riesgo] --> B[Evaluación del riesgo]
    B --> C[Registro de incidente]
    C --> D[Programación de inspección]
    D --> E[Realización de inspección]
    E --> F[Registro de hallazgo]
    F --> G[Asignación de medida correctiva]
    B --> G
    C --> G
    G --> H[Registro de solución]
    H --> I[Verificación]
    I --> J[Cierre de la medida]
    J --> K[Seguimiento y reportes]
```

Las medidas correctivas pueden originarse directamente
desde un riesgo, un incidente o un hallazgo.

---

## Tecnologías utilizadas

### Backend

| Tecnología | Función |
|---|---|
| Python | Lenguaje principal de programación. |
| Flask | Framework de desarrollo web. |
| SQLAlchemy | Mapeo objeto-relacional y consultas. |
| Flask-SQLAlchemy | Integración de SQLAlchemy con Flask. |
| Flask-Migrate | Administración de migraciones. |
| Alembic | Versionado de la estructura de la base de datos. |
| Flask-Login | Administración de sesiones. |
| Flask-WTF | Formularios y protección CSRF. |
| WTForms | Validación de formularios. |
| Werkzeug | Utilidades y gestión de contraseñas mediante hash. |
| Jinja2 | Renderizado de plantillas HTML. |
| SQLite | Almacenamiento persistente de información. |

### Frontend

- HTML5.
- CSS3.
- JavaScript.
- Recursos gráficos locales.
- Gráficas estadísticas interactivas.
- Diseño adaptable.

### Generación de reportes

| Tecnología | Función |
|---|---|
| ReportLab | Generación de documentos PDF. |
| OpenPyXL | Generación de archivos Excel. |
| Pillow | Procesamiento de imágenes e iconos. |

### Distribución

| Tecnología | Función |
|---|---|
| Waitress | Servidor WSGI local. |
| PyInstaller | Generación del ejecutable para Windows. |
| Tkinter | Ventana de control de la aplicación. |

---

## Arquitectura del sistema

```mermaid
flowchart TD
    A[Usuario] --> B[Navegador web]
    B --> C[Servidor local Waitress]
    C --> D[Aplicación Flask]
    D --> E[Controladores y servicios]
    E --> F[Modelos SQLAlchemy]
    F --> G[(SQLite)]
    D --> H[Plantillas Jinja2]
    H --> B
    E --> I[Reportes PDF y Excel]
```

La aplicación utiliza una arquitectura modular que
separa la presentación, la lógica de negocio y el
acceso a los datos.

---

## Base de datos

El modelo relacional cuenta con 15 tablas funcionales
y 23 relaciones mediante claves foráneas.

| Tabla | Propósito |
|---|---|
| empresa | Información empresarial. |
| roles | Roles de acceso. |
| usuarios | Cuentas del sistema. |
| areas | Áreas de trabajo. |
| puestos | Puestos laborales. |
| empleados | Información del personal. |
| categorias_riesgo | Clasificación de riesgos. |
| riesgos | Evaluaciones de riesgos laborales. |
| incidentes | Accidentes e incidentes. |
| incidente_empleados | Participantes de los eventos. |
| equipos | Inventario de protección personal. |
| entregas_equipos | Historial de entregas. |
| inspecciones | Inspecciones laborales. |
| hallazgos | Resultados de inspecciones. |
| medidas_correctivas | Seguimiento de acciones correctivas. |

---

## Descargar y ejecutar en Windows

La versión ejecutable permite utilizar PREVEX sin
instalar Python ni herramientas de desarrollo.

### Descarga

[Descargar PREVEX v1.0.0 para Windows](https://github.com/Antoniox36/PREVEX/releases/download/V.1.0.0/PREVEX.exe)

### Instrucciones

1. Descargar el archivo `PREVEX.exe`.
2. Ejecutarlo mediante doble clic.
3. Esperar la apertura automática del navegador.
4. Iniciar sesión con las credenciales correspondientes.
5. Mantener abierta o minimizada la ventana de control.
6. Utilizar la opción Cerrar PREVEX al finalizar.

### Almacenamiento de información

Durante la primera ejecución se prepara una base
de datos independiente en el siguiente directorio:

```text
%LOCALAPPDATA%\PREVEX\prevex.db
```

Los registros se conservan entre ejecuciones.

Cada perfil de Windows utiliza su propia base de datos.

Se recomienda realizar respaldos periódicos desde
el módulo de configuración.

---

## Instalación para desarrollo

### Requisitos

- Python 3.12.10.
- Git.
- Administrador de paquetes pip.
- Navegador web actualizado.

Los siguientes comandos están preparados para
Windows PowerShell.

### 1. Clonar el repositorio

```powershell
git clone https://github.com/Antoniox36/PREVEX.git

cd PREVEX
```

### 2. Crear el entorno virtual

```powershell
python -m venv .venv
```

### 3. Activar el entorno virtual

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Instalar las dependencias

```powershell
python -m pip install -r requirements.txt
```

### 5. Configurar las variables de entorno

```powershell
Copy-Item .env.example .env
```

Generar una clave secreta mediante el siguiente comando.

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Colocar el resultado en la variable `SECRET_KEY`
del archivo `.env`.

```env
SECRET_KEY=REEMPLAZAR_CON_CLAVE_SEGURA
DATABASE_URL=sqlite:///prevex.db
APP_HOST=127.0.0.1
APP_PORT=5000
APP_DEBUG=False
```

No publicar el archivo `.env` ni compartir la clave
secreta generada.

### 6. Aplicar las migraciones

```powershell
python -m flask --app main db upgrade
```

### 7. Cargar los datos de demostración

```powershell
python cargar_demo.py
```

El asistente solicitará la creación de contraseñas
para las cuentas de demostración de administrador
y supervisor.

Este procedimiento está destinado a una base de
datos inicial sin registros.

### 8. Ejecutar la aplicación

```powershell
python main.py
```

Abrir la siguiente dirección en el navegador.

```text
http://127.0.0.1:5000
```

---

## Pruebas automatizadas

El proyecto incorpora pruebas automatizadas para
comprobar el funcionamiento de sus componentes.

Para ejecutarlas:

```powershell
python -m unittest discover -s tests -v
```

Para verificar la compatibilidad de las dependencias:

```powershell
python -m pip check
```

### Resultados obtenidos durante el desarrollo

- 88 pruebas automatizadas superadas.
- Funcionamiento sin conexión a internet.
- Persistencia de registros comprobada.
- Exportación de reportes PDF y Excel.
- Verificación de permisos de usuario.
- Generación de respaldos SQLite.
- Ejecución independiente del entorno de desarrollo.

---

## Generación del ejecutable

Para generar una distribución de Windows, preparar
previamente una base de datos con información
exclusivamente demostrativa.

Ejecutar el siguiente comando desde el entorno virtual.

```powershell
python compilar.py
```

El ejecutable resultante se encontrará en:

```text
dist/PREVEX.exe
```

El proceso incluye una copia de la base de datos
presente en `instance/prevex.db`.

Evitar la distribución de ejecutables que contengan
información personal real o credenciales reutilizadas.

---

## Estructura del proyecto

```text
PREVEX/
├── app/
│   ├── models/
│   ├── services/
│   ├── static/
│   ├── templates/
│   ├── __init__.py
│   └── extensions.py
├── database/
├── docs/
│   └── PROGRESO.md
├── instance/
├── migrations/
├── tests/
├── .env.example
├── .gitignore
├── cargar_demo.py
├── compilar.py
├── config.py
├── escritorio.py
├── main.py
├── README.md
├── requirements.txt
└── resumen_demo.py
```

---

## Seguridad

El sistema incorpora mecanismos de protección
orientados al funcionamiento local.

- Almacenamiento de contraseñas mediante hash.
- Protección CSRF.
- Validación de formularios.
- Control de acceso según roles.
- Administración de sesiones.
- Confirmación de contraseña para operaciones sensibles.
- Respaldo de la información.
- Servidor limitado a la interfaz local.

La versión distribuida está destinada a demostraciones
académicas. Su utilización en entornos empresariales
reales requiere una evaluación adicional de seguridad,
privacidad y requisitos operativos.

---

## Estado del proyecto

| Componente | Estado |
|---|---|
| Backend | Completado |
| Interfaz gráfica | Completada |
| Base de datos | Completada |
| Módulos funcionales | Completados |
| Reportes | Completados |
| Pruebas automatizadas | Completadas |
| Funcionamiento offline | Comprobado |
| Ejecutable Windows | Generado |
| Distribución GitHub | Publicada |
| Modelo relacional | Elaborado |
| Manual de usuario | Elaborado |
| Entrega académica del software | Realizada |
| Verificación en equipo externo | Pendiente |

---

## Autor

**Antonio Ramos**

Desarrollador del proyecto PREVEX.

[GitHub — Antoniox36](https://github.com/Antoniox36)

---

<div align="center">

**PREVEX · Versión 1.0.0**

Sistema de Gestión de Seguridad y Prevención de Riesgos Laborales

El Salvador · 2026

</div>