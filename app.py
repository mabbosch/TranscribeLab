import json
import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path
import threading
import subprocess
import time
from motor import transcribir
from PIL import Image

# Configuración visual
ctk.set_appearance_mode("dark")

FONDO = "#0C110B"
PANEL = "#171E15"
BORDE = "#485343"
TURQUESA = "#B4D63D"
TURQUESA_HOVER = "#91B32C"
TEXTO = "#F1F5E9"
SECUNDARIO = "#A5AF9D"
ROJO = "#B83232"
FUENTE = "JetBrains Mono"

app = ctk.CTk()
app.title("TranscribeLab")
app.geometry("900x800")
app.resizable(True, True)
app.configure(fg_color=FONDO)

evento_cancelar = threading.Event()
tiempo_inicio = None
cronometro_activo = False
cronometro_id = None
RUTA_CONFIG = Path.home() / ".config" / "TranscribeLab" / "config.json"

# Funciones

def guardar_preferencias():
    preferencias = {
        "idioma": idioma.get(),
        "modelo": modelo.get(),
        "formato": formato.get(),
        "destino": entrada_destino.get(),
        "marcas_tiempo": bool(marcas_tiempo.get())
    }

    try:
        RUTA_CONFIG.parent.mkdir(parents=True, exist_ok=True)

        RUTA_CONFIG.write_text(
            json.dumps(preferencias, indent=4, ensure_ascii=False),
            encoding="utf-8"
        )

    except OSError as error:
        print(f"Error al guardar preferencias: {error}")


def cargar_preferencias():
    if not RUTA_CONFIG.exists():
        return

    try:
        preferencias = json.loads(
            RUTA_CONFIG.read_text(encoding="utf-8")
        )

        idioma.set(preferencias.get("idioma", "Automático"))
        modelo.set(preferencias.get("modelo", "small"))
        formato.set(preferencias.get("formato", "TXT"))

        entrada_destino.delete(0, "end")
        entrada_destino.insert(
            0,
            preferencias.get(
                "destino",
                str(Path.home() / "Transcripciones")
            )
        )

        if preferencias.get("marcas_tiempo", True):
            marcas_tiempo.select()
        else:
            marcas_tiempo.deselect()

    except (OSError, ValueError, TypeError) as error:
        print(f"Error al cargar preferencias: {error}")

def seleccionar_archivo():
    archivo = filedialog.askopenfilename(
        filetypes=[
            ("Vídeo y audio", "*.mp4 *.mkv *.avi *.mov *.mp3 *.wav *.m4a"),
            ("Todos los archivos", "*.*")
        ]
    )

    if archivo:
        entrada_archivo.delete(0, "end")
        entrada_archivo.insert(0, archivo)


def seleccionar_destino():
    carpeta = filedialog.askdirectory()

    if carpeta:
        entrada_destino.delete(0, "end")
        entrada_destino.insert(0, carpeta)


def actualizar_progreso(valor):
    app.after(0, lambda: progreso.set(valor))
    app.after(
        0,
        lambda: porcentaje.configure(
            text=f"{valor * 100:.0f} %"
        )
    )


def actualizar_estado(mensaje):
    app.after(0, lambda: estado.configure(text=mensaje))


def mostrar_tiempo():
    segundos = int(time.monotonic() - tiempo_inicio)

    horas, resto = divmod(segundos, 3600)
    minutos, segundos = divmod(resto, 60)

    reloj.configure(
        text=f"Tiempo transcurrido: "
             f"{horas:02}:{minutos:02}:{segundos:02}"
    )


def actualizar_cronometro():
    global cronometro_id

    if cronometro_activo:
        mostrar_tiempo()
        cronometro_id = app.after(
            1000, actualizar_cronometro
        )


def finalizar():
    global cronometro_activo, cronometro_id

    cronometro_activo = False

    if cronometro_id is not None:
        app.after_cancel(cronometro_id)
        cronometro_id = None

    mostrar_tiempo()

    boton_iniciar.configure(state="normal")
    boton_cancelar.configure(state="disabled")


def ejecutar_transcripcion(
    archivo, destino, mod, lang, fmt, marcas
):
    try:
        resultado = transcribir(
            archivo,
            destino,
            mod,
            lang,
            fmt,
            actualizar_progreso,
            actualizar_estado,
            evento_cancelar,
            marcas
        )

        if resultado:
            subprocess.Popen([
                "notify-send",
                "-a", "TranscribeLab",
                "TranscribeLab",
                "Transcripción completada correctamente"
            ])
        else:
            actualizar_estado("Transcripción cancelada")

    except Exception as error:
        mensaje = str(error)

        actualizar_estado("Error durante la transcripción")

        app.after(
            0,
            lambda: messagebox.showerror("Error", mensaje)
        )

    finally:
        app.after(0, finalizar)


def iniciar_transcripcion():
    global tiempo_inicio, cronometro_activo

    archivo = entrada_archivo.get().strip()
    destino = entrada_destino.get().strip()

    if not Path(archivo).is_file():
        messagebox.showwarning(
            "Aviso", "Selecciona un archivo válido."
        )
        return

    if not destino:
        messagebox.showwarning(
            "Aviso", "Selecciona una carpeta de destino."
        )
        return

    idiomas = {
        "Automático": None,
        "Español": "es",
        "Catalán": "ca",
        "Inglés": "en"
    }

    evento_cancelar.clear()

    progreso.set(0)
    porcentaje.configure(text="0 %")

    boton_iniciar.configure(state="disabled")
    boton_cancelar.configure(state="normal")

    hilo = threading.Thread(
        target=ejecutar_transcripcion,
        args=(
            archivo,
            destino,
            modelo.get(),
            idiomas[idioma.get()],
            formato.get(),
            bool(marcas_tiempo.get())
        ),
        daemon=True
    )

    tiempo_inicio = time.monotonic()
    cronometro_activo = True

    actualizar_cronometro()
    hilo.start()


def cancelar_transcripcion():
    evento_cancelar.set()
    actualizar_estado("Cancelando...")
    boton_cancelar.configure(state="disabled")


def abrir_carpeta():
    destino = entrada_destino.get().strip()

    if destino and Path(destino).is_dir():
        subprocess.Popen(["xdg-open", destino])

    else:
        messagebox.showinfo(
            "Aviso", "La carpeta todavía no existe."
        )


# Componentes visuales

def crear_panel():
    marco = ctk.CTkFrame(
        app,
        fg_color=PANEL,
        border_width=1,
        border_color=BORDE,
        corner_radius=14
    )

    marco.pack(fill="x", padx=28, pady=4)

    return marco


def etiqueta(padre, texto, tamano=13, color=TEXTO,
             negrita=False):

    return ctk.CTkLabel(
        padre,
        text=texto,
        text_color=color,
        font=(
            FUENTE,
            tamano,
            "bold" if negrita else "normal"
        )
    )


def crear_entrada(padre):
    return ctk.CTkEntry(
        padre,
        height=38,
        fg_color=FONDO,
        border_color=BORDE,
        text_color=TEXTO,
        font=(FUENTE, 13)
    )


def crear_selector(padre, valores):
    return ctk.CTkOptionMenu(
        padre,
        values=valores,
        height=38,
        fg_color=FONDO,
        button_color=BORDE,
        button_hover_color=TURQUESA_HOVER,
        dropdown_fg_color=PANEL,
        dropdown_hover_color=BORDE,
        text_color=TEXTO,
        font=(FUENTE, 13),
        dropdown_font=(FUENTE, 13)
    )


# Cabecera

cabecera = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

cabecera.pack(fill="x", padx=28, pady=(8, 0))

ruta_logo = Path(__file__).resolve().parent / "assets" / "cabecera.png"

imagen_cabecera = Image.open(ruta_logo)

# Recortar el espacio vacío superior e inferior
ancho, alto = imagen_cabecera.size

imagen_cabecera = imagen_cabecera.crop(
    (0, int(alto * 0.25), ancho, int(alto * 0.65))
)

logo = ctk.CTkImage(
    light_image=imagen_cabecera,
    dark_image=imagen_cabecera,
    size=(844, 113)
)

ctk.CTkLabel(
    cabecera,
    image=logo,
    text=""
).pack(fill="x")

etiqueta(
    app,
    "Transcripción local · Privada · Sin conexión",
    13,
    SECUNDARIO
).pack(anchor="w", padx=32, pady=(0, 5))


# Panel de archivo

panel_archivo = crear_panel()

etiqueta(
    panel_archivo,
    "Archivo de origen",
    19,
    TEXTO,
    True
).pack(anchor="w", padx=20, pady=(12, 0))

etiqueta(
    panel_archivo,
    "Selecciona un archivo de vídeo o audio",
    12,
    SECUNDARIO
).pack(anchor="w", padx=20)

fila_archivo = ctk.CTkFrame(
    panel_archivo,
    fg_color="transparent"
)

fila_archivo.pack(fill="x", padx=20, pady=10)

entrada_archivo = crear_entrada(fila_archivo)

entrada_archivo.pack(
    side="left",
    fill="x",
    expand=True,
    padx=(0, 12)
)

ctk.CTkButton(
    fila_archivo,
    text="Examinar archivo",
    height=38,
    width=175,
    fg_color=TURQUESA,
    text_color="#10150A",
    hover_color=TURQUESA_HOVER,
    font=(FUENTE, 13, "bold"),
    command=seleccionar_archivo
).pack(side="right")

etiqueta(
    panel_archivo,
    "Formatos: MP4 · MKV · MOV · AVI · MP3 · WAV · M4A",
    11,
    SECUNDARIO
).pack(anchor="w", padx=20, pady=(0, 10))


# Panel de configuración

panel_config = crear_panel()

etiqueta(
    panel_config,
    "Configuración",
    19,
    TEXTO,
    True
).pack(anchor="w", padx=20, pady=(12, 5))

config = ctk.CTkFrame(
    panel_config,
    fg_color="transparent"
)

config.pack(fill="x", padx=20, pady=5)

config.grid_columnconfigure(0, weight=1)
config.grid_columnconfigure(1, weight=1)

etiqueta(
    config, "Idioma", 13, TEXTO, True
).grid(row=0, column=0, sticky="w")

etiqueta(
    config, "Modelo", 13, TEXTO, True
).grid(row=0, column=1, sticky="w", padx=10)

idioma = crear_selector(
    config,
    ["Automático", "Español", "Catalán", "Inglés"]
)

idioma.grid(
    row=1, column=0, sticky="ew",
    padx=(0, 10), pady=(0, 10)
)

modelo = crear_selector(
    config,
    ["tiny", "base", "small", "medium"]
)

modelo.set("small")

modelo.grid(
    row=1, column=1, sticky="ew",
    padx=(10, 0), pady=(0, 10)
)

etiqueta(
    config, "Formato de salida", 13, TEXTO, True
).grid(row=2, column=0, sticky="w")

etiqueta(
    config, "Carpeta de destino", 13, TEXTO, True
).grid(row=2, column=1, sticky="w", padx=10)

formato = crear_selector(
    config,
    ["TXT", "SRT", "TXT + SRT"]
)

formato.set("TXT")

formato.grid(
    row=3, column=0, sticky="ew",
    padx=(0, 10)
)

fila_destino = ctk.CTkFrame(
    config,
    fg_color="transparent"
)

fila_destino.grid(
    row=3, column=1, sticky="ew",
    padx=(10, 0)
)

entrada_destino = crear_entrada(fila_destino)

entrada_destino.insert(
    0, str(Path.home() / "Transcripciones")
)

entrada_destino.pack(
    side="left", fill="x", expand=True
)

ctk.CTkButton(
    fila_destino,
    text="...",
    width=40,
    height=38,
    fg_color=BORDE,
    hover_color=TURQUESA_HOVER,
    font=(FUENTE, 14),
    command=seleccionar_destino
).pack(side="right", padx=(8, 0))

marcas_tiempo = ctk.CTkCheckBox(
    panel_config,
    text="Incluir marcas de tiempo en TXT",
    font=(FUENTE, 13),
    text_color=TEXTO,
    fg_color=TURQUESA,
    hover_color=TURQUESA_HOVER,
    border_color=SECUNDARIO
)

marcas_tiempo.pack(
    anchor="w", padx=20, pady=(8, 15)
)

marcas_tiempo.select()


# Panel de progreso

panel_progreso = crear_panel()

fila_estado = ctk.CTkFrame(
    panel_progreso,
    fg_color="transparent"
)

fila_estado.pack(
    fill="x", padx=20, pady=(12, 5)
)

estado = etiqueta(
    fila_estado,
    "Preparado para transcribir",
    16,
    TEXTO,
    True
)

estado.pack(side="left")

porcentaje = etiqueta(
    fila_estado,
    "0 %",
    20,
    TURQUESA,
    True
)

porcentaje.pack(side="right")

progreso = ctk.CTkProgressBar(
    panel_progreso,
    height=13,
    corner_radius=8,
    fg_color=BORDE,
    progress_color=TURQUESA
)

progreso.set(0)

progreso.pack(
    fill="x", padx=20, pady=8
)

reloj = etiqueta(
    panel_progreso,
    "Tiempo transcurrido: 00:00:00",
    12,
    SECUNDARIO
)

reloj.pack(
    anchor="w", padx=20, pady=(0, 12)
)


# Botones principales

botones = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

botones.pack(fill="x", padx=28, pady=8)

boton_iniciar = ctk.CTkButton(
    botones,
    text="▶ Iniciar",
    height=45,
    fg_color=TURQUESA,
    text_color="#10150A",    
    hover_color=TURQUESA_HOVER,
    font=(FUENTE, 16, "bold"),
    command=iniciar_transcripcion
)

boton_iniciar.pack(
    side="left", fill="x",
    expand=True, padx=(0, 8)
)

boton_cancelar = ctk.CTkButton(
    botones,
    text="■ Cancelar",
    height=45,
    fg_color=ROJO,
    border_width=1,
    border_color="#E05252",
    text_color="#FFFFFF",
    text_color_disabled="#D19A9A",
    hover_color="#922525",
    font=(FUENTE, 16, "bold"),
    state="disabled",
    command=cancelar_transcripcion
)

boton_cancelar.pack(
    side="left", fill="x",
    expand=True, padx=8
)

ctk.CTkButton(
    botones,
    text="Abrir carpeta",
    height=45,
    fg_color=PANEL,
    border_width=1,
    border_color=BORDE,
    hover_color=BORDE,
    font=(FUENTE, 15, "bold"),
    command=abrir_carpeta
).pack(
    side="left", fill="x",
    expand=True, padx=(8, 0)
)


# Pie de aplicación

ctk.CTkFrame(
    app,
    height=1,
    fg_color=BORDE
).pack(fill="x", padx=30)

etiqueta(
    app,
    "Procesamiento local · Powered by Faster Whisper",
    11,
    SECUNDARIO
).pack(pady=12)


def cerrar_aplicacion():
    if cronometro_activo:
        messagebox.showwarning(
            "Transcripción en curso",
            "Hay una transcripción en curso.\n"
            "Espera a que termine o cancélala antes de cerrar."
        )
        return

    guardar_preferencias()
    app.destroy()

cargar_preferencias()

app.protocol("WM_DELETE_WINDOW", cerrar_aplicacion)

app.mainloop()
