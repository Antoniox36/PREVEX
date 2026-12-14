from app import create_app


app = create_app()


if __name__ == "__main__":

    host = app.config["APP_HOST"]
    port = app.config["APP_PORT"]
    debug = app.config["DEBUG"]

    print("=" * 60)
    print("                       PREVEX")
    print("      Sistema de Seguridad y Prevención Laboral")
    print("=" * 60)

    print(f"Versión: {app.config['APP_VERSION']}")
    print(f"Servidor: http://{host}:{port}")
    print("Base de datos: SQLite")
    print("Presione CTRL + C para detener el servidor.")

    print("=" * 60)

    app.run(
        host=host,
        port=port,
        debug=debug,
        use_reloader=False
    )