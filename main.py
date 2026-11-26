import threading
import logging
import os
import argparse
from pathlib import Path

from hilo1_transform import ejecutar_hilo1
from hilo2 import renderizar
from hilo3 import publicar_presentacion
from hilo4 import desplegar


BASE_DIR = Path(__file__).resolve().parent

logging.basicConfig(
    level=logging.INFO,
    format="[%(name)s] %(levelname)s: %(message)s",
    force=True
)


def main():

    os.chdir(BASE_DIR)

    # Argumentos de ejecución
    parser = argparse.ArgumentParser(
        description="ShellDoc Web"
    )

    parser.add_argument(
        "--publicar",
        action="store_true",
        help="Autorizar publicación en GitHub Pages"
    )

    args = parser.parse_args()

    # Semáforos compartidos
    sem_qmd = threading.Semaphore(0)
    sem_html = threading.Semaphore(0)
    sem_deploy = threading.Semaphore(0)

    # Eventos compartidos
    error = threading.Event()
    detener = threading.Event()
    error_deploy = threading.Event()

    def hilo1():

        print("[HILO 1] Iniciando transformación...")

        try:

            exito = ejecutar_hilo1(
                ruta_txt="session.txt",
                ruta_qmd="presentacion.qmd"
            )

            if not exito:
                error.set()
            else:
                print("[HILO 1] Transformación completada.")

        except Exception as e:

            error.set()
            print(f"[HILO 1] ERROR: {e}")

        finally:

            print("[HILO 1] Liberando semáforo QMD...")
            sem_qmd.release()

    def hilo3():

        exito = publicar_presentacion(
            semaforo_html=sem_html,
            evento_detener=detener,
            evento_error=error,
            host="127.0.0.1",
            puerto=4200,
            no_browser=True
        )

        if not exito:
            error.set()

    def hilo4():

        exito = desplegar(
            sem_deploy=sem_deploy,
            error=error,
            detener=detener,
            autorizado=args.publicar
        )

        if args.publicar and not exito:
            error_deploy.set()

    print("=" * 45)
    print("           SHELLDOC WEB")
    print("       Escuela Politécnica Nacional")
    print("          Sistemas Operativos")
    print("=" * 45)

    if args.publicar:
        print("[MAIN] Publicación automática ACTIVADA.")
    else:
        print("[MAIN] Publicación automática DESACTIVADA.")

    # Crear los cuatro hilos
    t1 = threading.Thread(
        target=hilo1,
        name="Hilo 1"
    )

    t2 = threading.Thread(
        target=renderizar,
        args=(
            sem_qmd,
            sem_html,
            error,
            sem_deploy
        ),
        name="Hilo 2"
    )

    t3 = threading.Thread(
        target=hilo3,
        name="Hilo 3"
    )

    t4 = threading.Thread(
        target=hilo4,
        name="Hilo 4"
    )

    hilos = [t1, t2, t3, t4]

    # Iniciar los hilos dependientes primero
    t4.start()
    t3.start()
    t2.start()
    t1.start()

    print("[MAIN] Presiona Ctrl+C para finalizar.")

    try:

        while any(t.is_alive() for t in hilos):

            detener.wait(0.2)

    except KeyboardInterrupt:

        print("\n[MAIN] Solicitando cierre...")
        detener.set()

    finally:

        detener.set()

        for t in hilos:
            t.join()

    if error.is_set() or error_deploy.is_set():

        print("[MAIN] Finalizado con errores.")
        return 1

    print("[MAIN] Finalizado correctamente.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
