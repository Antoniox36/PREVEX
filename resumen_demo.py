from app import create_app
from app.services.resumen import resumen


if __name__ == "__main__":

    app = create_app()

    with app.app_context():

        print("=" * 55)
        print("           PREVEX - RESUMEN GENERAL")
        print("=" * 55)

        indicadores = resumen()

        for clave, valor in indicadores.items():

            nombre = clave.replace(
                "_", " "
            ).capitalize()

            print(f"{nombre}: {valor}")

        print("=" * 55)