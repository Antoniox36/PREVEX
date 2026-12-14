from datetime import date, datetime, time, timedelta

from sqlalchemy import select, inspect, text

from app.extensions import db

from app.models import (
    Empresa,
    Area,
    Puesto,
    Empleado,
    Rol,
    Usuario,
    CategoriaRiesgo,
    Riesgo,
    Incidente,
    IncidenteEmpleado,
    Equipo,
    Inspeccion,
    Hallazgo,
    MedidaCorrectiva
)

from app.services.inventario import registrar_entrega


def comprobar_base():

    faltan = (
        set(db.metadata.tables)
        - set(inspect(db.engine).get_table_names())
    )

    if faltan:
        raise RuntimeError(
            "Faltan tablas: " + ", ".join(sorted(faltan))
        )

    if db.session.scalar(text("PRAGMA foreign_keys")) != 1:
        raise RuntimeError(
            "La integridad referencial está desactivada."
        )

    return not any(
        db.session.execute(select(tabla).limit(1)).first()
        is not None
        for tabla in db.metadata.sorted_tables
    )


def cargar(clave_admin, clave_supervisor, hoy=None):

    try:

        if not comprobar_base():
            return False

        if (
            not clave_admin.strip()
            or not clave_supervisor.strip()
            or clave_admin == clave_supervisor
        ):
            raise ValueError(
                "Utiliza dos contraseñas distintas."
            )

        _insertar(
            clave_admin,
            clave_supervisor,
            hoy or date.today()
        )

        db.session.flush()

        if db.session.execute(
            text("PRAGMA foreign_key_check")
        ).first():

            raise RuntimeError(
                "Se encontraron referencias inválidas."
            )

        db.session.commit()

        return True

    except Exception:
        db.session.rollback()
        raise


def _insertar(admin, supervisor, hoy):

    def dia(numero):
        return hoy + timedelta(days=numero)

    def guardar(objeto):
        db.session.add(objeto)
        db.session.flush()
        return objeto

    # ==========================================
    # EMPRESA
    # ==========================================

    empresa = guardar(
        Empresa(
            id=1,
            nombre="Tienda y Lácteos Bethel",
            municipio="San Miguel Centro",
            departamento="San Miguel",
            actividad_economica=(
                "Comercialización de productos de consumo "
                "diario, lácteos y derivados"
            )
        )
    )

    # ==========================================
    # ÁREAS
    # ==========================================

    nombres_areas = [
        "Administración",
        "Caja",
        "Sala de ventas",
        "Bodega",
        "Recepción de mercadería",
        "Limpieza y mantenimiento",
        "Refrigeración y lácteos",
    ]

    areas = [
        guardar(
            Area(
                nombre=nombre,
                empresa=empresa
            )
        )
        for nombre in nombres_areas
    ]

    # ==========================================
    # PUESTOS
    # ==========================================

    nombres_puestos = [
        "Administrador",
        "Supervisor",
        "Cajero",
        "Vendedor",
        "Bodeguero",
        "Auxiliar de recepción",
        "Auxiliar de limpieza",
        "Encargado de lácteos",
    ]

    puestos = [
        guardar(
            Puesto(
                nombre=nombre,
                empresa=empresa
            )
        )
        for nombre in nombres_puestos
    ]

    # ==========================================
    # EMPLEADOS FICTICIOS
    # ==========================================

    personas = [
        ("Elena Reyes", 0, 0),
        ("Marco Luna", 2, 1),
        ("Ana Flores", 1, 2),
        ("Diego Cruz", 1, 2),
        ("Iris Peña", 1, 2),
        ("José Lara", 2, 3),
        ("Rosa Gil", 2, 3),
        ("Hugo León", 2, 3),
        ("Clara Sol", 6, 7),
        ("Luis Paz", 3, 4),
        ("Sara Vega", 3, 4),
        ("Joel Ramos", 3, 4),
        ("Diana Ríos", 4, 5),
        ("Iván Mora", 4, 5),
        ("Julia Soto", 5, 6)
    ]

    # Validar estructura empresarial de demostración
    if len(areas) != 7:
        raise ValueError(
            f"Se esperaban 7 áreas y se encontraron {len(areas)}."
        )

    if len(puestos) != 8:
        raise ValueError(
            f"Se esperaban 8 puestos y se encontraron {len(puestos)}."
        )
        
    empleados = []

    for i, (nombre, area, puesto) in enumerate(
        personas, 1
    ):

        nombres, apellidos = nombre.split()

        empleado = guardar(
            Empleado(
                codigo=f"EMP-{i:03}",
                nombres=nombres,
                apellidos=apellidos,
                area=areas[area],
                puesto=puestos[puesto]
            )
        )

        empleados.append(empleado)

    # ==========================================
    # ROLES Y USUARIOS
    # ==========================================

    cuentas = [
        ("Administrador", "admin", admin),
        ("Supervisor", "supervisor", supervisor)
    ]

    for i, (rol, cuenta, clave) in enumerate(cuentas):

        usuario = Usuario(
            username=cuenta,
            empleado=empleados[i],
            rol=Rol(nombre=rol)
        )

        usuario.establecer_password(clave)

        guardar(usuario)

    # ==========================================
    # CATEGORÍAS DE RIESGO
    # ==========================================

    categorias = [
        guardar(CategoriaRiesgo(nombre=nombre))
        for nombre in [
            "Locativo",
            "Ergonómico",
            "Mecánico",
            "Químico"
        ]
    ]

    # ==========================================
    # RIESGOS LABORALES
    # ==========================================

    casos = [
        (
            3, 0,
            "Cajas en el pasillo",
            4, 4,
            "En seguimiento"
        ),
        (
            1, 1,
            "Postura prolongada en caja",
            3, 3,
            "Abierto"
        ),
        (
            2, 0,
            "Alfombra desplazada",
            2, 2,
            "Controlado"
        ),
        (
            4, 2,
            "Carro de carga con rueda dañada",
            3, 4,
            "En seguimiento"
        ),
        (
            5, 3,
            "Envases sin etiqueta",
            2, 4,
            "Abierto"
        ),
        (
            0, 0,
            "Cables en zona de paso",
            2, 2,
            "Controlado"
        )
    ]

    riesgos = []

    for i, caso in enumerate(casos):

        area, categoria, descripcion, p, s, estado = caso

        riesgo = guardar(
            Riesgo(
                area=areas[area],
                categoria=categorias[categoria],
                descripcion=descripcion,
                probabilidad=p,
                severidad=s,
                estado=estado,
                fecha_identificacion=dia(-65 + i)
            )
        )

        riesgos.append(riesgo)

    # ==========================================
    # ACCIDENTES E INCIDENTES
    # ==========================================

    eventos = [
        (
            2, -36,
            "Incidente",
            "Tropiezo sin lesión en sala de ventas",
            6
        ),
        (
            3, -14,
            "Accidente",
            "Golpe leve durante la recepción de productos",
            12
        ),
        (
            0, -5,
            "Incidente",
            "Caída de una caja sin personas lesionadas",
            9
        )
    ]

    accidente = None

    for i, evento in enumerate(eventos):

        r, dias, tipo, descripcion, persona = evento

        incidente = guardar(
            Incidente(
                area=riesgos[r].area,
                riesgo=riesgos[r],
                tipo=tipo,
                descripcion=descripcion,
                fecha_hora=datetime.combine(
                    dia(dias),
                    time(10 + i, 15)
                )
            )
        )

        participantes = [
            (
                persona,
                "Afectado"
                if tipo == "Accidente"
                else "Informante"
            ),
            (1, "Testigo")
        ]

        for indice, participacion in participantes:

            guardar(
                IncidenteEmpleado(
                    incidente=incidente,
                    empleado=empleados[indice],
                    participacion=participacion
                )
            )

        if tipo == "Accidente":
            accidente = incidente

    # ==========================================
    # EQUIPOS DE PROTECCIÓN
    # ==========================================

    inventario = [
        (
            "Guantes de trabajo (par)",
            12, 3,
            [9, 10, 11, 12, 13]
        ),
        (
            "Chaleco reflectante",
            3, 2,
            [12, 13]
        ),
        (
            "Guantes de limpieza (par)",
            6, 2,
            [14]
        ),
        (
            "Gafas de protección",
            5, 1,
            [14]
        )
    ]

    for i, datos in enumerate(inventario, 1):

        nombre, total, minimo, personas_epp = datos

        equipo = guardar(
            Equipo(
                codigo=f"EPP-{i:02}",
                nombre=nombre,
                unidades_ingresadas=total,
                stock_minimo=minimo
            )
        )

        for indice in personas_epp:

            registrar_entrega(
                equipo.id,
                empleados[indice].id,
                1,
                dia(-30),
                dia(5 + i * 7)
            )

    # ==========================================
    # INSPECCIONES Y HALLAZGOS
    # ==========================================

    visitas = [
        (2, -35),
        (5, -25),
        (0, -4),
        (4, 3),
        (1, 8)
    ]

    hallazgos = {}

    for r, dias in visitas:

        inspeccion = guardar(
            Inspeccion(
                area=riesgos[r].area,
                inspector=empleados[1],
                fecha_programada=dia(dias),
                fecha_realizada=(
                    dia(dias) if dias <= 0 else None
                )
            )
        )

        if dias <= 0:

            hallazgos[r] = guardar(
                Hallazgo(
                    inspeccion=inspeccion,
                    riesgo=riesgos[r],
                    descripcion=riesgos[r].descripcion
                )
            )

    # ==========================================
    # MEDIDAS CORRECTIVAS
    # ==========================================

    acciones = [
        (
            2, -35, -28, 6,
            "Corregir acceso a sala",
            "Alfombra reubicada"
        ),
        (
            5, -25, -18, 0,
            "Ordenar cableado",
            "Canaleta instalada"
        ),
        (
            3, -14, -7, 12,
            "Revisar carro de carga",
            "Rueda sustituida"
        ),
        (
            0, -4, -1, 9,
            "Despejar pasillo de bodega",
            None
        ),
        (
            4, -2, 5, 14,
            "Revisar identificación de envases",
            None
        )
    ]

    for datos in acciones:

        r, dias, limite, responsable, accion, solucion = datos

        if r in hallazgos:
            origen = {"hallazgo": hallazgos[r]}

        elif r == 3:
            origen = {"incidente": accidente}

        else:
            origen = {"riesgo": riesgos[r]}

        medida = MedidaCorrectiva(
            **origen,
            responsable=empleados[responsable],
            descripcion=accion,
            fecha_asignacion=dia(dias),
            fecha_limite=dia(limite),
            solucion=solucion
        )

        if solucion:

            medida.fecha_ejecucion = dia(dias + 1)

            if r != 3:
                medida.verificador = empleados[1]
                medida.fecha_verificacion = dia(dias + 2)

        guardar(medida)