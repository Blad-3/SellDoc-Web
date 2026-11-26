import logging
import re
from pathlib import Path
from threading import Semaphore
from typing import Optional


logger = logging.getLogger(__name__)


# Secuencias de control de la terminal
ANSI_ESCAPE = re.compile(
    r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)"
    r"|\x1b\[[0-?]*[ -/]*[@-~]"
    r"|\x1b[@-Z\\-_]"
)


# Reconocer prompts de diferentes usuarios
PROMPT_RE = re.compile(
    r"^[\w.-]+@[\w.-]+:.*?[$#]\s+(.*)$"
)


def limpiar_linea(texto: str) -> str:

    texto = ANSI_ESCAPE.sub("", texto)
    texto = texto.replace("\r", "")

    limpia = []

    for ch in texto:

        if ch == "\x08":
            if limpia:
                limpia.pop()

        elif ch.isprintable() or ch == "\t":
            limpia.append(ch)

    return "".join(limpia)


def parsear_sesion(ruta_txt: Path) -> list[dict]:

    bloques = []
    actual = None

    contenido = ruta_txt.read_text(
        encoding="utf-8",
        errors="replace"
    )

    for raw_line in contenido.splitlines():

        linea = limpiar_linea(raw_line)

        # Ignorar encabezados de script
        if linea.startswith("Script started on "):
            continue

        if linea.startswith("Script done on "):
            break

        match = PROMPT_RE.match(linea)

        if match:

            if actual is not None:
                bloques.append(actual)

            comando = match.group(1).strip()

            # Finalización de la sesión
            if comando == "exit":
                actual = None
                break

            if comando:
                actual = {
                    "comando": comando,
                    "salida": []
                }
            else:
                actual = None

        elif actual is not None:

            # Conservar líneas y espacios de salida
            actual["salida"].append(linea)

    if actual is not None:
        bloques.append(actual)

    return bloques


def bloque_codigo(texto, clases):

    # Evitar que los caracteres especiales
    # rompan los bloques de Markdown
    longitud = max(
        (len(m.group()) for m in re.finditer(r"`+", texto)),
        default=0
    )

    cerca = "`" * max(3, longitud + 1)

    return [
        cerca + clases,
        texto,
        cerca,
        ""
    ]


def generar_qmd(bloques: list[dict], ruta_qmd: Path) -> None:

    partes = [
        "---",
        'title: "ShellDoc Web"',
        'subtitle: "Linux · Python · Quarto"',
        'author: "Escuela Politécnica Nacional"',
        "lang: es",
        "format:",
        "  revealjs:",
        "    theme: dark",
        "    css: estilos.css",
        "    slide-number: true",
        "    transition: slide",
        "    background-transition: fade",
        "    progress: true",
        "    center: false",
        "    width: 1280",
        "    height: 720",
        "    code-line-numbers: false",
        '    footer: "EPN | Sistemas Operativos | 2026-B"',
        "---",
        "",
    ]

    for idx, bloque in enumerate(bloques, start=1):

        comando = bloque["comando"]
        resultado = "\n".join(bloque["salida"])

        if not resultado.strip():
            resultado = "(Sin salida)"

        partes.extend([
            f"## Comando {idx}",
            "",
            "::: {.columns}",
            "",
            '::: {.column width="35%"}',
            "",
            "### Comando",
            "",
        ])

        partes.extend(
            bloque_codigo(
                "$ " + comando,
                "{.bash .terminal-comando}"
            )
        )

        partes.extend([
            "Comando registrado en Linux.",
            "",
            ":::",
            "",
            '::: {.column width="65%"}',
            "",
            "### Resultado",
            "",
        ])

        partes.extend(
            bloque_codigo(
                resultado,
                "{.text .terminal-resultado}"
            )
        )

        partes.extend([
            "Salida registrada en la sesión.",
            "",
            ":::",
            "",
            ":::",
            "",
        ])

    ruta_qmd.write_text(
        "\n".join(partes),
        encoding="utf-8"
    )


def _procesar(ruta_txt: Path, ruta_qmd: Path) -> bool:

    try:

        if not ruta_txt.is_file():
            raise FileNotFoundError(
                f"No existe {ruta_txt}"
            )

        bloques = parsear_sesion(ruta_txt)

        if not bloques:
            raise ValueError(
                "No se encontraron comandos válidos"
            )

        generar_qmd(bloques, ruta_qmd)

        logger.info(
            "QMD generado correctamente: %s (%d comandos)",
            ruta_qmd,
            len(bloques)
        )

        return True

    except Exception as e:

        logger.error("Error en Hilo 1: %s", e)

        return False


def ejecutar_hilo1(
    ruta_txt: str = "session.txt",
    ruta_qmd: str = "presentacion.qmd",
    semaforo: Optional[Semaphore] = None
) -> bool:

    entrada = Path(ruta_txt)
    salida = Path(ruta_qmd)

    if semaforo is not None:
        with semaforo:
            return _procesar(entrada, salida)

    return _procesar(entrada, salida)


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="[HILO 1] %(levelname)s: %(message)s"
    )

    exito = ejecutar_hilo1()

    raise SystemExit(0 if exito else 1)
