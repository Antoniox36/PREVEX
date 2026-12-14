# Arquitectura técnica de PREVEX

## 1. Arquitectura general

PREVEX utiliza una arquitectura modular inspirada
en MVC, complementada con una capa de servicios.

Se utiliza el patrón Application Factory de Flask.

## 2. Entorno de desarrollo

- Windows 11.
- Visual Studio Code.
- Python 3.12.10.
- Entorno virtual .venv.
- Git y GitHub.
- PowerShell.

Repositorio:

https://github.com/Antoniox36/PREVEX

Rama principal: main.

## 3. Tecnologías del backend

| Tecnología | Función |
|---|---|
| Python | Lógica del sistema |
| Flask | Aplicación web |
| Flask-SQLAlchemy | ORM |
| SQLite | Persistencia |
| Flask-Migrate | Migraciones |
| Flask-Login | Gestión de sesiones |
| Flask-WTF | Formularios y CSRF |
| Werkzeug | Hash de contraseñas |
| python-dotenv | Variables de entorno |
| ReportLab | Generación de PDF |
| OpenPyXL | Exportación Excel |
| Waitress | Servidor de distribución |
| PyInstaller | Empaquetado |

Las versiones instaladas se encuentran registradas
en requirements.txt.

## 4. Tecnologías del frontend

| Recurso | Versión seleccionada |
|---|---|
| Bootstrap | 5.3.3 |
| Lucide Icons | 0.468.0 |
| Chart.js | 4.4.7 |
| Inter Variable | Fontsource 5.1.1 |

Las dependencias visuales se almacenan localmente.

Los estilos propios tendrán prioridad sobre los
estilos predeterminados de Bootstrap.

## 5. Organización del proyecto

### app/models

Modelos relacionales y restricciones de integridad.

### app/controllers

Controladores y rutas Flask.

Se utilizarán Blueprints para separar los módulos.

### app/services

Reglas de negocio, procesamiento y estadísticas.

### app/forms

Formularios y validaciones.

### app/utils

Funciones auxiliares reutilizables.

### app/templates

Plantillas HTML mediante Jinja2.

Subdirectorios previstos:

- layouts
- components
- auth
- dashboard
- empleados
- areas
- riesgos
- incidentes
- equipos
- inspecciones
- medidas
- reportes
- configuracion
- errors

### app/static

Recursos visuales.

- css
- fonts
- img
- js
- vendor

### database

Scripts administrativos de la base de datos.

### migrations

Historial de migraciones de Alembic.

### instance

Base de datos local prevex.db.

### tests

Pruebas automatizadas.

### docs

Documentación interna.

### backups

Copias de seguridad locales.

## 6. Archivos principales

| Archivo | Responsabilidad |
|---|---|
| main.py | Punto de entrada |
| config.py | Configuración |
| app/__init__.py | Inicialización de Flask |
| app/extensions.py | Extensiones |
| app/models/__init__.py | Registro de modelos |
| cargar_demo.py | Carga de datos ficticios |
| resumen_demo.py | Consulta de indicadores |
| .env | Variables privadas |
| .env.example | Referencia de configuración |

## 7. Base de datos

Motor: SQLite.

Archivo: instance/prevex.db.

ORM: SQLAlchemy.

Migraciones: Flask-Migrate y Alembic.

Integridad referencial activada mediante PRAGMA.

Cantidad de tablas de negocio: 15.

La tabla alembic_version corresponde al control
interno de migraciones.

## 8. Modelos implementados

| Tabla | Modelo | Archivo |
|---|---|---|
| empresa | Empresa | empresa.py |
| roles | Rol | rol.py |
| areas | Area | area.py |
| puestos | Puesto | puesto.py |
| empleados | Empleado | empleado.py |
| usuarios | Usuario | usuario.py |
| categorias_riesgo | CategoriaRiesgo | prevencion.py |
| riesgos | Riesgo | prevencion.py |
| incidentes | Incidente | prevencion.py |
| incidente_empleados | IncidenteEmpleado | prevencion.py |
| equipos | Equipo | equipos.py |
| entregas_equipos | EntregaEquipo | equipos.py |
| inspecciones | Inspeccion | seguimiento.py |
| hallazgos | Hallazgo | seguimiento.py |
| medidas_correctivas | MedidaCorrectiva | seguimiento.py |

## 9. Relaciones principales

- Empresa contiene áreas.
- Empresa define puestos.
- Área agrupa empleados.
- Puesto puede asignarse a varios empleados.
- Empleado puede tener una cuenta de usuario.
- Rol puede asignarse a varios usuarios.
- Área puede registrar múltiples riesgos.
- Categoría clasifica riesgos.
- Incidente puede vincularse con un riesgo.
- Incidente puede involucrar varios empleados.
- Empleado puede participar en distintos incidentes.
- Equipo puede tener múltiples entregas.
- Empleado puede recibir distintos equipos.
- Inspección puede generar múltiples hallazgos.
- Hallazgo puede vincularse con un riesgo.
- Medida correctiva tiene un origen principal.
- Empleado puede ser responsable de medidas.
- Empleado puede verificar medidas.

## 10. Reglas de negocio

### Empresa

El sistema administra inicialmente una sola empresa.

El identificador empresarial es 1.

### Empleados

- Código único.
- Formato de demostración EMP-001.
- Área obligatoria.
- Puesto obligatorio.
- Estado activo o inactivo.
- Se prioriza conservar el historial.

### Usuarios

- Nombre de usuario único.
- Contraseña almacenada mediante hash.
- Longitud mínima actual de ocho caracteres.
- Rol obligatorio.
- Asociación opcional con empleado.
- Validación de usuario, empleado y rol activos.

### Riesgos laborales

La matriz académica utiliza valores entre 1 y 5
para probabilidad y severidad.

Fórmula:

Nivel de riesgo = Probabilidad × Severidad.

| Puntaje | Clasificación |
|---|---|
| 1 a 4 | Bajo |
| 5 a 9 | Moderado |
| 10 a 15 | Alto |
| 16 a 25 | Crítico |

Estados:

- Abierto.
- En seguimiento.
- Controlado.

Esta matriz es un criterio de demostración académica
y requiere validación antes de utilizarse en una
evaluación profesional de riesgos.

### Incidentes

Tipos:

- Accidente.
- Incidente.

Participaciones:

- Afectado.
- Testigo.
- Informante.

La tabla intermedia conserva la relación entre
los acontecimientos y sus participantes.

### Inventario

Existencias disponibles:

Unidades ingresadas menos cantidades entregadas.

Las entregas deben registrarse mediante el servicio
de inventario para comprobar las existencias.

- Cantidad positiva.
- Existencias suficientes.
- Fecha de renovación posterior a la entrega.

### Inspecciones

Estados calculados:

- Programada.
- Realizada.

### Medidas correctivas

Una medida debe tener exactamente un origen.

- Riesgo.
- Incidente.
- Hallazgo.

Estados calculados:

- Pendiente.
- Por verificar.
- Cerrada.

Una medida requiere solución y fecha de ejecución
antes de registrar su verificación.

La fecha límite no puede ser anterior a la asignación.

Una medida se considera vencida cuando supera su
fecha límite sin estar verificada.

## 11. Servicios existentes

### app/services/inventario.py

Función principal:

registrar_entrega()

Responsabilidades:

- Validar cantidad.
- Consultar disponibilidad.
- Registrar entregas.
- Evitar entregas superiores a las existencias.

La confirmación o reversión de la transacción
corresponde al código que invoca el servicio.

### app/services/demostracion.py

Funciones:

- comprobar_base()
- cargar()
- _insertar()

Responsabilidades:

- Verificar tablas.
- Verificar integridad referencial.
- Crear información ficticia.
- Evitar sobrescribir registros existentes.
- Revertir la operación ante errores.

### app/services/resumen.py

Función:

resumen()

Indicadores disponibles:

- empleados_activos
- riesgos_registrados
- eventos_registrados
- equipos_bajo_minimo
- inspecciones_programadas
- medidas_pendientes
- por_verificar
- cerradas
- vencidas_sin_cerrar

## 12. Recursos gráficos existentes

- app/static/img/logo_prevex.png
- app/static/img/login_photo.jpg

El logotipo corresponde al escudo anaranjado.

La fotografía corresponde al recurso proporcionado
por la clienta.

## 13. Recursos frontend existentes

- app/static/css/fonts.css
- app/static/fonts/inter/Inter-Variable.woff2
- app/static/vendor/bootstrap/css/bootstrap.min.css
- app/static/vendor/bootstrap/js/bootstrap.bundle.min.js
- app/static/vendor/lucide/lucide.min.js
- app/static/vendor/chartjs/chart.umd.js

## 14. Rutas implementadas

| Ruta | Método | Función |
|---|---|---|
| / | GET | Redirección inicial |
| /login | GET, POST | Autenticación |
| /logout | POST | Cierre de sesión |
| /dashboard | GET | Panel protegido |

Las rutas temporales de diagnóstico y prueba visual
fueron retiradas del acceso público.

### Controladores

- auth_controller.py
- dashboard_controller.py

### Servicios de autenticación

- auth_service.py

### Formularios

- auth_form.py

### Decoradores de autorización

- roles_requeridos()
- administrador_requerido()

### Configuración de seguridad

- Sesiones con duración de dos horas.
- Protección CSRF activa.
- Validez de token CSRF de 7200 segundos.
- Contraseñas almacenadas mediante hash.
- Cookies HTTPOnly.
- Validación de cuentas y roles activos.

## 15. Pruebas automatizadas

Las pruebas utilizan bases temporales en memoria.

| Archivo | Pruebas |
|---|---:|
| test_fase33.py | 4 |
| test_fase34.py | 6 |
| test_fase4.py | 3 |
| test_auth.py | 9 |
| test_auth_integracion.py | 9 |

Total de pruebas: 31.

Última ejecución: 31 aprobadas.

Comando de ejecución:

    python -m unittest discover -s tests -v

## 16. Comandos de desarrollo

Activar entorno:

    .\\.venv\\Scripts\\Activate.ps1

Ejecutar aplicación:

    python main.py

Consultar indicadores:

    python resumen_demo.py

Generar migración:

    python -m flask --app main:app db migrate -m "Descripcion"

Aplicar migraciones:

    python -m flask --app main:app db upgrade

Consultar migración actual:

    python -m flask --app main:app db current

## 17. Consideraciones de desarrollo

- Mantener la separación de responsabilidades.
- Reutilizar los servicios existentes.
- No almacenar contraseñas en texto plano.
- Verificar permisos desde el servidor.
- Mantener protección CSRF.
- Validar datos desde el backend.
- Conservar el historial empresarial.
- Evitar eliminar la base de datos para actualizarla.
- Mantener las migraciones bajo control de versiones.
- Excluir credenciales y datos locales del repositorio.
- Evitar dependencias externas durante la ejecución.
- Comprobar las pruebas antes de cada entrega.
- Mantener la identidad visual aprobada.