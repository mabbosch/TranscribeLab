from faster_whisper import WhisperModel
from pathlib import Path
import subprocess
import numpy as np


def tiempo_srt(segundos):
    ms = round(segundos * 1000)
    horas, ms = divmod(ms, 3600000)
    minutos, ms = divmod(ms, 60000)
    segundos, ms = divmod(ms, 1000)

    return f"{horas:02}:{minutos:02}:{segundos:02},{ms:03}"


def transcribir(archivo, destino, modelo, idioma, formato,
                actualizar_progreso, actualizar_estado, cancelar, marcas_tiempo=True):

    archivo = Path(archivo)
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    nombre = archivo.stem
    contador = 1

    while (
        (destino / f"{nombre}.txt").exists()
        or (destino / f"{nombre}.srt").exists()
    ):
        nombre = f"{archivo.stem}_{contador}"
        contador += 1

    actualizar_estado("Cargando modelo...")
    actualizar_estado("Cargando modelo...")

    whisper = WhisperModel(
        modelo,
        device="cpu",
        compute_type="int8",
        cpu_threads=4
    )

    if cancelar.is_set():
        return False

    actualizar_estado("Extrayendo audio...")

    audio = subprocess.check_output([
        "ffmpeg",
        "-v", "error",
        "-i", str(archivo),
        "-vn",
        "-ac", "1",
        "-ar", "16000",
        "-f", "f32le",
        "pipe:1"
    ])

    audio = np.frombuffer(audio, dtype=np.float32)
    duracion = len(audio) / 16000

    if cancelar.is_set():
        return False

    actualizar_estado("Transcribiendo...")

    segmentos, info = whisper.transcribe(
        audio,
        language=idioma,
        beam_size=5,
        vad_filter=True
    )

    texto = []
    subtitulos = []

    for numero, segmento in enumerate(segmentos, 1):

        if cancelar.is_set():
            return False

        if marcas_tiempo:
            inicio = tiempo_srt(segmento.start).split(",")[0]
            fin = tiempo_srt(segmento.end).split(",")[0]

            texto.append(
                f"[{inicio} - {fin}] {segmento.text.strip()}"
            )
        else:
            texto.append(segmento.text.strip())

        subtitulos.append(
            f"{numero}\n"
            f"{tiempo_srt(segmento.start)} --> "
            f"{tiempo_srt(segmento.end)}\n"
            f"{segmento.text.strip()}\n"
        )

        avance = min(segmento.end / duracion, 0.99)
        actualizar_progreso(avance)

    actualizar_estado("Guardando archivos...")

    if formato in ("TXT", "TXT + SRT"):
        (destino / f"{nombre}.txt").write_text(
            "\n".join(texto),
            encoding="utf-8"
        )

    if formato in ("SRT", "TXT + SRT"):
        (destino / f"{nombre}.srt").write_text(
            "\n".join(subtitulos),
            encoding="utf-8"
        )

    actualizar_progreso(1)
    actualizar_estado("Transcripción completada")

    return True
