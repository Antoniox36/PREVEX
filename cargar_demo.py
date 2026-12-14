from getpass import getpass

from app import create_app

from app.services.demostracion import (
    cargar,
    comprobar_base
)


def pedir(cuenta):

    while True:

        clave = getpass(
            f"Contraseña para {cuenta} "
            "(mínimo 8 caracteres): "
        )

        confirmar = getpass(
            "Confirma la contraseña: "
        )

        if len(clave.strip()) >= 8 and clave == confirmar:
            return clave

        print(
            "Contraseña corta o confirmación diferente."
        )


if __name__ == "__main__":

    app = create_app()

    with app.app_context():

        print("=" * 55)
        print("          PREVEX - DATOS DE DEMOSTRACIÓN")
        print("=" * 55)

        if not comprobar_base():

            print(
                "Ya existen registros. "
                "No se realizó ningún cambio."
            )

        else:

            clave_admin = pedir("admin")
            clave_supervisor = pedir("supervisor")

            while clave_admin == clave_supervisor:

                print(
                    "Utiliza una contraseña diferente "
                    "para el supervisor."
                )

                clave_supervisor = pedir("supervisor")

            resultado = cargar(
                clave_admin,
                clave_supervisor
            )

            if resultado:

                print("=" * 55)
                print("Datos ficticios cargados correctamente.")
                print("Empresa: Tienda y Lácteos Bethel")
                print("Empleados: 15")
                print("Usuarios: 2")
                print("=" * 55)

            else:

                print(
                    "La base de datos ya contiene información."
                )