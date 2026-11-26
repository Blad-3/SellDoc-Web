import subprocess
import shutil
import time
from pathlib import Path


# Directorio del proyecto
BASE_DIR = Path(__file__).resolve().parent


def renderizar(sem_qmd, sem_html, error, sem_deploy=None):

    print("[HILO 2] Esperando al Hilo 1...")

    sem_qmd.acquire()

    print("[HILO 2] Semáforo QMD adquirido.")

    try:

        # Comprobar errores de la etapa anterior
        if error.is_set():
            print("[HILO 2] Renderización cancelada.")
            return

        inicio = time.monotonic()

        # Archivos del proyecto
        archivo_qmd = BASE_DIR / "presentacion.qmd"
        archivo_html = BASE_DIR / "presentacion.html"
        archivo_css = BASE_DIR / "estilos.css"

        # Comprobar instalación de Quarto
        if shutil.which("quarto") is None:
            raise FileNotFoundError(
                "Quarto no está instalado o no está en el PATH"
            )

        # Validar documento QMD
        if not archivo_qmd.is_file():
            raise FileNotFoundError(
                "No existe presentacion.qmd"
            )

        if archivo_qmd.stat().st_size == 0:
            raise ValueError(
                "El documento QMD está vacío"
            )

        # Validar estilos personalizados
        if not archivo_css.is_file():
            raise FileNotFoundError(
                "No existe estilos.css"
            )

        # Eliminar resultado anterior
        archivo_html.unlink(missing_ok=True)

        print("[HILO 2] Iniciando renderización...")

        # Ejecutar Quarto
        subprocess.run(
            [
                "quarto",
                "render",
                archivo_qmd.name
            ],
            cwd=BASE_DIR,
            check=True,
            timeout=300
        )

        # Validar HTML generado
        if not archivo_html.is_file():
            raise FileNotFoundError(
                "No se generó presentacion.html"
            )

        if archivo_html.stat().st_size == 0:
            raise ValueError(
                "El archivo HTML está vacío"
            )

        duracion = time.monotonic() - inicio

        print("[HILO 2] Renderización completada.")
        print("[HILO 2] presentacion.html generado.")
        print(f"[HILO 2] Tiempo: {duracion:.2f} segundos.")

    except subprocess.TimeoutExpired:

        error.set()
        print("[HILO 2] ERROR: Quarto excedió el tiempo límite.")

    except subprocess.CalledProcessError as e:

        error.set()
        print(f"[HILO 2] ERROR de Quarto: código {e.returncode}")

    except Exception as e:

        error.set()
        print(f"[HILO 2] ERROR: {e}")

    finally:

        print("[HILO 2] Liberando semáforo HTML...")
        sem_html.release()

        if sem_deploy is not None:

            print("[HILO 2] Liberando semáforo DEPLOY...")
            sem_deploy.release()

        print("[HILO 2] Hilo finalizado.")