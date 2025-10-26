import threading
import time
import random
import os
import sys

class bcolors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


# Constantes del problema
NUM_FILOSOFOS = 5
VECES_A_COMER = 6

class Mesa:
    def __init__(self, num_filosofos):
        self.N = num_filosofos
        # 0: PENSANDO, 1: HAMBRIENTO, 2: COMIENDO
        self.estado = [0] * self.N
        # Mutex
        self.mutex = threading.Lock()
        # Semaforos individuales para cada filosofo
        self.semaforo_filosofos = [threading.Semaphore(0) for _ in range(self.N)]

    # Funcion para obtener el indice del tenedor derecho
    def izq(self, i):
        return (i - 1 + self.N) % self.N
    
    # Funcion para obtener el indice del tenedor derecho
    def der(self, i):
        return (i + 1) % self.N
    
    # ===========================================================================
    # Funcion que Dijkstra recomendo para verificar si el filosofo puede comer
    # ===========================================================================
    def test(self, i):
        # Solo se puede comer si esta hambriento
        if self.estado[i] == 1 and self.estado[self.der(i)] != 2 and self.estado[self.izq(i)] != 2:
            self.estado[i] = 2 # Pasa a comer
            # Libera el semaforo del filosofo
            self.semaforo_filosofos[i].release()

    # ===============================
    # Logica de Toma de tenedores
    # ===============================
    def tomar_tenedores(self, i):
        # Adquiere el Mutex para entrar a la region critica
        self.mutex.acquire()

        self.estado[i] = 1 # Pasa a hambriento
        print(f"{bcolors.WARNING}Filosofo {i + 1} esta Hambriento.{bcolors.ENDC}", flush=True)

        # Intenta comer inmediatamente
        self.test(i)

        # Suelta el Mutex
        self.mutex.release()

        # Si el test no lo deja comer, se bloqueara aqui hasta que un vecino lo despierte
        self.semaforo_filosofos[i].acquire()

    # ============================
    # Logica de Dejar Tenedores
    # ============================
    def dejar_tenedores(self, i):
        # Adquiere el Mutex
        self.mutex.acquire()
        self.estado[i] = 0  # Pasa a PENSANDO

        # Despues de dejar los tenedores verifica si los vecinos si pueden comer
        self.test(self.izq(i))
        self.test(self.der(i))

        # Suelta el Mutex
        self.mutex.release()


class Filosofo(threading.Thread):
    def __init__(self, id_filosofo, mesa: Mesa):
        super().__init__()
        self.id = id_filosofo   # De 0 a N-1
        self.nombre = id_filosofo + 1
        self.mesa = mesa
        self.comidas = 0

    # ====================================
    # EL BUCLE PRINCIPAL DEL FILOSOFO
    # ====================================
    def run(self):
        # El objetivo es que coman al menos 6 veces
        while self.comidas < VECES_A_COMER:
            self.pensar()
            self.mesa.tomar_tenedores(self.id)
            self.comer()
            self.mesa.dejar_tenedores(self.id)

        print(f"{bcolors.OKBLUE}*** Filosofo {self.nombre} ha terminado de comer (Total: {self.comidas}) ***{bcolors.ENDC}", flush=True)
    
    def pensar(self):
        print(f"{bcolors.OKBLUE}Filosofo {self.nombre} esta Pensando...{bcolors.ENDC}", flush=True)
        time.sleep(random.uniform(1.0, 4.0)) # Tiempo aleatorio para simular el pensamiento

    def comer(self):
        self.comidas += 1
        print(f"{bcolors.OKGREEN}Filosofo {self.nombre} esta COMIENDO. Lleva: {self.comidas}{bcolors.ENDC}", flush=True)
        time.sleep(random.uniform(1.0, 3.5)) # Tiempo aleatorio para simular comer



if __name__ == "__main__":
    # Para limpiar la terminal antes de la ejecucion del programa
    if sys.platform == "win32": # Windows
        os.system("cls")
    else:
        os.system("clear") # Linux / MCOS

    # Creamos la mesa
    mesa = Mesa(NUM_FILOSOFOS)

    # Creamos a los filosofos
    filosofos = []
    for i in range(NUM_FILOSOFOS):
        f = Filosofo(i, mesa)
        filosofos.append(f)

    print(f"{bcolors.BOLD + bcolors.OKGREEN}Iniciando la ceno con {NUM_FILOSOFOS} filosofos. Objetivo: {VECES_A_COMER} comidas cada uno.{bcolors.ENDC}", flush=True)

    # Iniciamos la ejecucion de todos los filsofos
    for f in filosofos:
        f.start()

    # Esperamos a que todos los filosofos terminen
    for f in filosofos:
        f.join()

    print(f"{bcolors.BOLD + bcolors.OKGREEN}\nLa cena ha terminado!{bcolors.ENDC}", flush=True)