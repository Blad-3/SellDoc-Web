# ShellDoc Web

**Escuela Politécnica Nacional**

**Asignatura:** Sistemas Operativos

**Periodo académico:** 2026-B

## 1. Descripción

ShellDoc Web es una aplicación desarrollada en Python para Linux que transforma sesiones de terminal en presentaciones web interactivas mediante Quarto y Reveal.js.

El sistema implementa programación concurrente mediante cuatro hilos, tres semáforos y eventos compartidos para gestionar la sincronización, los errores y la finalización controlada.

## 2. Objetivos

- Automatizar la documentación de sesiones de terminal Linux.
- Implementar programación concurrente mediante hilos.
- Aplicar mecanismos de sincronización mediante semáforos.
- Generar presentaciones web interactivas.
- Gestionar errores y finalizar procesos de manera controlada.
- Automatizar la publicación de presentaciones en Internet.

## 3. Tecnologías utilizadas

- Linux y Ubuntu Server.
- Python.
- Threading.
- Semáforos y eventos.
- Subprocess.
- Quarto.
- Reveal.js.
- HTML y CSS.
- Servidor HTTP de Python.
- Git y GitHub Pages.

## 4. Arquitectura del sistema

| Hilo | Responsabilidad |
|---|---|
| Hilo 1 | Procesar la sesión Linux y generar el documento QMD. |
| Hilo 2 | Renderizar la presentación mediante Quarto. |
| Hilo 3 | Publicar la presentación en un servidor HTTP local. |
| Hilo 4 | Publicar automáticamente la presentación en GitHub Pages. |

### Flujo de ejecución

```text
              main.py
                 |
            session.txt
                 |
              HILO 1
                 |
         presentacion.qmd
                 |
              sem_qmd
                 |
              HILO 2
                 |
         presentacion.html
                 |
        +--------+---------+
        |                  |
     sem_html          sem_deploy
        |                  |
      HILO 3             HILO 4
        |                  |
   Servidor HTTP      GitHub Pages
```

Los hilos 3 y 4 pueden trabajar concurrentemente después de finalizar correctamente la renderización.

## 5. Sincronización

El sistema utiliza tres semáforos inicializados en cero:

- `sem_qmd`: sincroniza los hilos 1 y 2.
- `sem_html`: sincroniza los hilos 2 y 3.
- `sem_deploy`: sincroniza los hilos 2 y 4.

### Eventos compartidos

- `error`: comunica errores entre las etapas del sistema.
- `detener`: permite solicitar la finalización controlada.
- `error_deploy`: registra errores de publicación remota sin interrumpir innecesariamente el servidor local.

## 6. Requisitos

- Sistema operativo Linux.
- Python 3.9 o superior.
- Quarto instalado.
- Git instalado.
- Navegador web.
- Puerto local 4200 disponible.
- Conexión a Internet para la publicación remota.
- Repositorio de publicación autorizado y GitHub Pages configurado.

Comprobar las instalaciones:

```bash
python3 --version
quarto --version
git --version
```

## 7. Captura de una sesión Linux

Ejecutar:

```bash
script session.txt
```

Realizar los comandos que se desean documentar y finalizar la captura mediante:

```bash
exit
```

El proyecto incluye una sesión de demostración anonimizada con 12 comandos Linux.

## 8. Ejecución local

```bash
python3 main.py
```

Abrir:

http://localhost:4200/

En conexiones SSH se debe reenviar el puerto mediante VS Code u otra herramienta equivalente.

Para finalizar, presionar Ctrl+C.

## 9. Publicación automática

El cuarto hilo implementa la funcionalidad adicional de despliegue mediante GitHub Pages.

Preparar el repositorio de publicación:

```bash
cd ~
git clone https://github.com/FABU1919/shelldoc-web-publicacion.git
```

Este repositorio requiere autorización de escritura para realizar publicaciones. Otros usuarios pueden utilizar un repositorio propio con GitHub Pages habilitado.

Las variables de entorno `SHELLDOC_REPO_PUBLICACION` y `SHELLDOC_URL_PUBLICACION` permiten personalizar el repositorio y la dirección del sitio.

Antes de publicar, verificar que la sesión no contenga información privada ni credenciales y que se cuente con autorización.

Ejecutar desde el directorio del proyecto:

```bash
python3 main.py --publicar
```

El Hilo 4 realiza las siguientes operaciones:

1. Espera el semáforo de despliegue.
2. Comprueba que no existan errores previos.
3. Verifica la autorización de publicación.
4. Valida los archivos generados.
5. Copia el HTML, CSS y recursos de Reveal.js.
6. Prepara los cambios mediante Git.
7. Realiza un commit cuando existen modificaciones.
8. Envía los archivos al repositorio remoto mediante git push.

GitHub Pages realiza posteriormente el despliegue del sitio.

No se almacenan contraseñas ni tokens dentro del código fuente.

## 10. Presentación pública

https://fabu1919.github.io/shelldoc-web-publicacion/

La presentación pública puede consultarse independientemente del servidor HTTP local.

## 11. Estructura del proyecto

```text
ShellDoc-Web/
├── main.py
├── hilo1_transform.py
├── hilo2.py
├── hilo3.py
├── hilo4.py
├── lector_prueba.py
├── test_hilo2.py
├── session.txt
├── plantilla.qmd
├── estilos.css
├── presentacion.qmd
├── README.md
└── .gitignore
```

El HTML y sus recursos asociados se generan automáticamente.

## 12. Pruebas de funcionamiento

| Prueba | Resultado |
|---|---|
| Lectura de 12 comandos | Correcto |
| Reconocimiento de distintos usuarios Linux | Correcto |
| Conservación de caracteres especiales | Correcto |
| Comandos sin salida | Correcto |
| Renderización mediante Quarto | Correcto |
| Servidor HTTP local | Correcto |
| Publicación automática en GitHub Pages | Correcto |
| Visualización pública | Correcto |
| Archivo de sesión inexistente | Error controlado |
| Sesión vacía | Error controlado |
| Archivo CSS inexistente | Error controlado en versión de tres hilos |
| YAML inválido | Error controlado en prueba del Hilo 2 |
| Cancelación del despliegue ante fallo del Hilo 1 | Correcto |
| Cierre mediante Ctrl+C | Correcto |

Prueba independiente del Hilo 2:

```bash
python3 test_hilo2.py
```

## 13. Seguridad y manejo de errores

El servidor HTTP utiliza un directorio temporal exclusivo para los archivos web, evitando publicar el código fuente, la carpeta Git y el archivo de sesión original.

Los semáforos se liberan incluso ante los errores controlados de generación y renderización, permitiendo que los hilos dependientes comprueben el estado del sistema y finalicen.

El programa devuelve:

- Código 0: finalización correcta.
- Código 1: finalización con errores.

## 14. Conclusiones

ShellDoc Web demuestra la aplicación práctica de la concurrencia, los semáforos, los eventos y la gestión de procesos en sistemas operativos.

La integración de cuatro hilos permite automatizar la transformación de sesiones Linux, la renderización de presentaciones y su publicación local y remota.

El despliegue mediante GitHub Pages amplía la funcionalidad del proyecto al permitir consultar las presentaciones desde Internet.