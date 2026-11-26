import os
import subprocess
import shutil
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent


# Configuración del repositorio de publicación
REPO_PUBLICACION = Path(
    os.environ.get(
        "SHELLDOC_REPO_PUBLICACION",
        str(Path.home() / "shelldoc-web-publicacion")
    )
).expanduser().resolve()


# Dirección de la presentación pública
URL_PUBLICACION = os.environ.get(
    "SHELLDOC_URL_PUBLICACION",
    "https://fabu1919.github.io/shelldoc-web-publicacion/"
)


def ejecutar_git(*args):

    return subprocess.run(
        ["git", *args],
        cwd=REPO_PUBLICACION,
        check=True,
        timeout=120
    )


def desplegar(
    sem_deploy,
    error,
    detener,
    autorizado=False
):

    print("[HILO 4] Esperando al Hilo 2...")

    sem_deploy.acquire()

    print("[HILO 4] Semáforo DEPLOY adquirido.")

    try:

        if error.is_set():

            print(
                "[HILO 4] Despliegue cancelado por error previo."
            )

            return False

        if detener.is_set():

            print("[HILO 4] Despliegue detenido.")

            return False

        if not autorizado:

            print("[HILO 4] Publicación no autorizada.")

            return False

        html = BASE_DIR / "presentacion.html"
        css = BASE_DIR / "estilos.css"
        recursos = BASE_DIR / "presentacion_files"

        # Validar archivos generados
        if not html.is_file():
            raise FileNotFoundError("No existe el HTML")

        if html.stat().st_size == 0:
            raise ValueError("El HTML está vacío")

        if not css.is_file():
            raise FileNotFoundError("No existe el CSS")

        if not recursos.is_dir():
            raise FileNotFoundError(
                "No existen los recursos de Reveal.js"
            )

        if not (REPO_PUBLICACION / ".git").is_dir():
            raise FileNotFoundError(
                "No existe el repositorio de publicación"
            )

        # Evitar utilizar el repositorio del código fuente
        if REPO_PUBLICACION == BASE_DIR:
            raise RuntimeError(
                "El repositorio de publicación debe ser independiente"
            )

        # Verificar la rama de publicación
        rama = subprocess.check_output(
            ["git", "branch", "--show-current"],
            cwd=REPO_PUBLICACION,
            text=True,
            timeout=30
        ).strip()

        if rama != "main":
            raise RuntimeError(
                "El repositorio de publicación debe estar en main"
            )

        # Verificar que el repositorio esté limpio
        estado = subprocess.check_output(
            ["git", "status", "--porcelain"],
            cwd=REPO_PUBLICACION,
            text=True,
            timeout=30
        )

        if estado.strip():
            raise RuntimeError(
                "El repositorio de publicación tiene cambios pendientes"
            )

        print("[HILO 4] Actualizando repositorio...")

        ejecutar_git(
            "pull",
            "--ff-only",
            "origin",
            "main"
        )

        print("[HILO 4] Preparando archivos web...")

        # Copiar presentación como página principal
        shutil.copy2(
            html,
            REPO_PUBLICACION / "index.html"
        )

        # Copiar estilos personalizados
        shutil.copy2(
            css,
            REPO_PUBLICACION / "estilos.css"
        )

        # Copiar recursos de Reveal.js
        shutil.copytree(
            recursos,
            REPO_PUBLICACION / "presentacion_files",
            dirs_exist_ok=True
        )

        # Evitar procesamiento mediante Jekyll
        (REPO_PUBLICACION / ".nojekyll").touch()

        print("[HILO 4] Preparando cambios en Git...")

        ejecutar_git(
            "add",
            "index.html",
            "estilos.css",
            "presentacion_files",
            ".nojekyll"
        )

        # Comprobar si existen cambios
        resultado = subprocess.run(
            ["git", "diff", "--cached", "--quiet"],
            cwd=REPO_PUBLICACION,
            timeout=30
        )

        if resultado.returncode == 1:

            ejecutar_git(
                "commit",
                "-m",
                "Publicacion automatica de ShellDoc Web"
            )

        elif resultado.returncode == 0:

            print("[HILO 4] No existen cambios nuevos.")

        else:

            raise RuntimeError(
                "No se pudo comprobar los cambios"
            )

        # Comprobar el estado antes de publicar
        if error.is_set() or detener.is_set():

            print("[HILO 4] Despliegue cancelado antes del push.")

            return False

        print("[HILO 4] Publicando en GitHub...")

        ejecutar_git(
            "push",
            "origin",
            "main"
        )

        print("[HILO 4] Archivos publicados correctamente.")

        print(f"[HILO 4] URL: {URL_PUBLICACION}")

        print("[HILO 4] Despliegue enviado a GitHub Pages.")

        return True

    except Exception as e:

        print(f"[HILO 4] ERROR: {e}")

        return False

    finally:

        print("[HILO 4] Hilo finalizado.")
