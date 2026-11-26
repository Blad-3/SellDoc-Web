import shutil
import logging
import subprocess
import os
import signal
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event, Semaphore
from typing import Optional


BASE_DIR = Path(__file__).resolve().parent

logger = logging.getLogger("HILO 3")


def cerrar_servidor(proceso):

    try:
        os.killpg(proceso.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass

    try:
        proceso.wait(timeout=5)

    except subprocess.TimeoutExpired:

        logger.warning("Forzando cierre del servidor HTTP...")

        try:
            os.killpg(proceso.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass

        proceso.wait()


def publicar_presentacion(
    ruta_qmd: str = "presentacion.qmd",
    ruta_html: str = "presentacion.html",
    semaforo_html: Optional[Semaphore] = None,
    evento_detener: Optional[Event] = None,
    evento_error: Optional[Event] = None,
    host: str = "127.0.0.1",
    puerto: int = 4200,
    no_browser: bool = True,
) -> bool:

    qmd_path = BASE_DIR / ruta_qmd
    html_path = BASE_DIR / ruta_html

    proceso = None
    carpeta_temporal = None

    if evento_detener is None:
        evento_detener = Event()

    if evento_error is None:
        evento_error = Event()

    try:

        # Esperar al Hilo 2
        if semaforo_html is not None:

            logger.info("Esperando al Hilo 2...")

            semaforo_html.acquire()

            logger.info("Semáforo HTML adquirido.")

        # Comprobar errores anteriores
        if evento_error.is_set():

            logger.warning(
                "Publicación cancelada por error previo."
            )

            return False

        if evento_detener.is_set():
            return True

        # Validar los archivos
        if not qmd_path.is_file():
            raise FileNotFoundError("No existe el QMD")

        if not html_path.is_file():
            raise FileNotFoundError("No existe el HTML")

        if html_path.stat().st_size == 0:
            raise ValueError("El HTML está vacío")

        css = BASE_DIR / "estilos.css"
        recursos = BASE_DIR / "presentacion_files"

        if not css.is_file():
            raise FileNotFoundError("No existe el CSS")

        if not recursos.is_dir():
            raise FileNotFoundError(
                "No existen los recursos de Reveal.js"
            )

        # Crear directorio exclusivo del sitio web
        logger.info("Preparando archivos del sitio web...")

        carpeta_temporal = TemporaryDirectory(
            prefix="shelldoc_web_"
        )

        sitio_web = Path(carpeta_temporal.name)

        # Copiar el HTML como página principal
        shutil.copy2(
            html_path,
            sitio_web / "index.html"
        )

        # Copiar estilos
        shutil.copy2(
            css,
            sitio_web / "estilos.css"
        )

        # Copiar recursos de Reveal.js
        shutil.copytree(
            recursos,
            sitio_web / "presentacion_files"
        )

        logger.info("Archivos web preparados.")

        # Configurar servidor HTTP
        comando = [
            sys.executable,
            "-m",
            "http.server",
            str(puerto),
            "--bind",
            host,
            "--directory",
            str(sitio_web)
        ]

        logger.info(
            "Iniciando servidor en http://%s:%s/",
            host,
            puerto
        )

        # Iniciar servidor
        proceso = subprocess.Popen(
            comando,
            cwd=sitio_web,
            start_new_session=True
        )

        # Mantener el servidor activo
        while not evento_detener.wait(0.5):

            if evento_error.is_set():
                return False

            codigo = proceso.poll()

            if codigo is not None:

                raise RuntimeError(
                    f"El servidor finalizó con código {codigo}"
                )

        logger.info("Solicitud de cierre recibida.")

        return True

    except KeyboardInterrupt:

        evento_detener.set()

        return True

    except Exception as e:

        evento_error.set()

        logger.error("Error de publicación: %s", e)

        return False

    finally:

        # Cerrar el servidor
        if proceso is not None:

            logger.info("Cerrando servidor HTTP...")

            cerrar_servidor(proceso)

        # Eliminar archivos temporales del servidor
        if carpeta_temporal is not None:

            carpeta_temporal.cleanup()

            logger.info("Archivos temporales eliminados.")

        logger.info("Hilo 3 finalizado.")


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="[%(name)s] %(message)s"
    )

    exito = publicar_presentacion()

    raise SystemExit(0 if exito else 1)
