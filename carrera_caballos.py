import random
import threading
import time
import tkinter as tk
from dataclasses import dataclass
from queue import Empty, Queue
from tkinter import ttk


@dataclass
class Caballo:
    nombre: str
    progreso: int = 0


class HiloCaballo(threading.Thread):
    def __init__(self, caballo: Caballo, cola_eventos: Queue, evento_fin: threading.Event):
        super().__init__(daemon=True)
        self.caballo = caballo
        self.cola_eventos = cola_eventos
        self.evento_fin = evento_fin

    def run(self) -> None:
        while not self.evento_fin.is_set() and self.caballo.progreso < 100:
            avance = random.randint(1, 15)
            self.caballo.progreso = min(100, self.caballo.progreso + avance)
            self.cola_eventos.put((self.caballo.nombre, self.caballo.progreso))

            if self.caballo.progreso >= 100:
                self.evento_fin.set()
                self.cola_eventos.put(("GANADOR", self.caballo.nombre))
                break

            time.sleep(random.uniform(0.15, 0.45))


class VentanaCarrera:
    def __init__(self) -> None:
        self.raiz = tk.Tk()
        self.raiz.title("Carrera de Caballos")
        self.raiz.geometry("480x340")
        self.raiz.resizable(False, False)

        self.caballos = [
            Caballo("Relámpago"),
            Caballo("Trueno"),
            Caballo("Centella"),
            Caballo("Pegaso"),
        ]

        self.cola_eventos: Queue = Queue()
        self.evento_fin = threading.Event()
        self.hilos: list[HiloCaballo] = []

        self.barras: dict[str, ttk.Progressbar] = {}
        self.etiquetas_estado: dict[str, tk.Label] = {}

        self._construir_interfaz()
        self._procesar_eventos()

    def _construir_interfaz(self) -> None:
        titulo = tk.Label(
            self.raiz,
            text="Carrera de Caballos (4 hilos)",
            font=("Arial", 14, "bold"),
        )
        titulo.pack(pady=(14, 10))

        contenedor = tk.Frame(self.raiz, padx=16, pady=8)
        contenedor.pack(fill="x")

        for caballo in self.caballos:
            fila = tk.Frame(contenedor)
            fila.pack(fill="x", pady=6)

            tk.Label(fila, text=caballo.nombre, width=12, anchor="w").pack(side="left")

            barra = ttk.Progressbar(fila, orient="horizontal", length=250, mode="determinate", maximum=100)
            barra.pack(side="left", padx=8)
            self.barras[caballo.nombre] = barra

            estado = tk.Label(fila, text="0%", width=6, anchor="e")
            estado.pack(side="left")
            self.etiquetas_estado[caballo.nombre] = estado

        self.etiqueta_ganador = tk.Label(self.raiz, text="Presiona Iniciar para comenzar", font=("Arial", 11))
        self.etiqueta_ganador.pack(pady=(10, 14))

        self.boton_iniciar = tk.Button(self.raiz, text="Iniciar", width=14, command=self.iniciar_carrera)
        self.boton_iniciar.pack()

    def iniciar_carrera(self) -> None:
        if any(hilo.is_alive() for hilo in self.hilos):
            return

        self.evento_fin.clear()
        self.hilos.clear()
        self.etiqueta_ganador.config(text="¡La carrera ha iniciado!")
        self.boton_iniciar.config(state="disabled")

        for caballo in self.caballos:
            caballo.progreso = 0
            self._actualizar_interfaz_caballo(caballo.nombre, 0)

            hilo = HiloCaballo(caballo, self.cola_eventos, self.evento_fin)
            self.hilos.append(hilo)
            hilo.start()

    def _actualizar_interfaz_caballo(self, nombre: str, progreso: int) -> None:
        self.barras[nombre]["value"] = progreso
        self.etiquetas_estado[nombre].config(text=f"{progreso}%")

    def _procesar_eventos(self) -> None:
        try:
            while True:
                evento, valor = self.cola_eventos.get_nowait()

                if evento == "GANADOR":
                    self.etiqueta_ganador.config(text=f"🏆 Ganador: {valor}")
                    self.boton_iniciar.config(state="normal")
                else:
                    self._actualizar_interfaz_caballo(evento, int(valor))

        except Empty:
            pass

        self.raiz.after(60, self._procesar_eventos)

    def ejecutar(self) -> None:
        self.raiz.mainloop()


if __name__ == "__main__":
    VentanaCarrera().ejecutar()
