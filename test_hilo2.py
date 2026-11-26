import threading
import time

from hilo2 import renderizar


# Semáforos compartidos
sem_qmd = threading.Semaphore(0)
sem_html = threading.Semaphore(0)

# Estado compartido de errores
error = threading.Event()


# Simulación del Hilo 1
def simular_hilo1():

    print("[HILO 1] Simulando transformación...")

    time.sleep(3)

    print("[HILO 1] QMD listo.")

    sem_qmd.release()


# Simulación del Hilo 3
def simular_hilo3():

    print("[HILO 3] Esperando renderización...")

    sem_html.acquire()

    if error.is_set():

        print("[HILO 3] Error detectado.")
        print("[HILO 3] Publicación cancelada.")

    else:

        print("[HILO 3] HTML recibido correctamente.")
        print("[HILO 3] Listo para publicar.")


# Crear los tres hilos
hilo1 = threading.Thread(
    target=simular_hilo1,
    name="Hilo 1"
)

hilo2 = threading.Thread(
    target=renderizar,
    args=(sem_qmd, sem_html, error),
    name="Hilo 2"
)

hilo3 = threading.Thread(
    target=simular_hilo3,
    name="Hilo 3"
)


# Iniciar los hilos
hilo3.start()
hilo2.start()
hilo1.start()


# Esperar su finalización
hilo1.join()
hilo2.join()
hilo3.join()


print("[MAIN] Prueba finalizada.")
