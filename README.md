<p align="center">
  <img src="assets/icono.png" width="120" alt="TranscribeLab">
</p>

# TranscribeLab

**Transcripción local de audio y vídeo mediante inteligencia artificial.**

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Platform](https://img.shields.io/badge/Platform-Ubuntu-orange)
![Version](https://img.shields.io/badge/Version-1.0-green)
![Privacy](https://img.shields.io/badge/Privacy-Local-brightgreen)

## Sobre el proyecto

TranscribeLab es una aplicación de escritorio diseñada para convertir archivos de audio y vídeo en texto mediante modelos de inteligencia artificial, utilizando los recursos del propio equipo.

El proyecto ofrece una alternativa a los servicios de transcripción en la nube, priorizando la privacidad, la autonomía y la facilidad de uso, sin depender de suscripciones ni servicios externos de procesamiento.

Su interfaz gráfica permite realizar transcripciones sin necesidad de conocimientos técnicos ni de utilizar la línea de comandos.

## Casos de uso

- **Educación:** transcripción de clases, conferencias y seminarios.
- **Entornos empresariales:** documentación de reuniones, entrevistas y sesiones de formación.
- **Creación de contenido:** transcripción de podcasts, vídeos y generación de subtítulos.
- **Investigación:** conversión de entrevistas y grabaciones en documentos de texto.
- **Productividad personal:** transcripción de notas de voz y grabaciones.
- **Confidencialidad:** procesamiento local de archivos que contienen información privada.

## Características principales

- Transcripción de archivos de audio y vídeo.
- Procesamiento local mediante CPU, sin necesidad de GPU dedicada.
- Detección automática del idioma.
- Selección manual de español, catalán e inglés.
- Selección de modelos tiny, base, small y medium.
- Exportación en formato TXT y SRT.
- Marcas de tiempo opcionales en archivos TXT.
- Barra de progreso y cronómetro.
- Cancelación de transcripciones.
- Protección contra sobrescritura de archivos.
- Protección contra el cierre accidental.
- Guardado automático de preferencias.
- Notificaciones de escritorio.
- Integración con el menú de aplicaciones de Ubuntu.

## Interfaz

### Pantalla principal

![Interfaz principal](screenshots/01-interfaz.png)

### Transcripción en curso

![Transcripción en curso](screenshots/02-transcripcion.png)

### Transcripción completada

![Transcripción completada](screenshots/03-completada.png)

## Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python | Lenguaje de programación |
| Faster Whisper | Motor de reconocimiento de voz |
| CTranslate2 | Inferencia optimizada de modelos |
| CustomTkinter | Interfaz gráfica |
| FFmpeg | Extracción y conversión de audio |
| NumPy | Procesamiento de datos de audio |
| Pillow | Gestión de recursos gráficos |
| JSON | Almacenamiento de preferencias |
| Bash | Automatización de la instalación |
| Git | Control de versiones |

## Arquitectura

La aplicación separa la interfaz gráfica del motor de transcripción, facilitando el mantenimiento y la incorporación de nuevas funcionalidades.

```text
Archivo de audio o vídeo
          │
          ▼
        FFmpeg
 Extracción y conversión
    Audio mono 16 kHz
          │
          ▼
        NumPy
 Procesamiento del audio
          │
          ▼
    Faster Whisper
  Motor de transcripción
          │
          ▼
   Generación de texto
          │
     ┌────┴────┐
     ▼         ▼
    TXT       SRT
```

La transcripción se ejecuta en un hilo independiente para mantener la interfaz gráfica operativa durante el procesamiento.

El motor utiliza cuantización INT8 y cuatro hilos de CPU para optimizar el consumo de recursos.

## Estructura del proyecto

```text
TranscribeLab/
├── app.py
├── motor.py
├── assets/
│   ├── cabecera.png
│   └── icono.png
├── screenshots/
├── requirements.txt
├── install.sh
├── README.md
└── .gitignore
```

| Archivo | Descripción |
|---|---|
| app.py | Interfaz gráfica y gestión de la aplicación |
| motor.py | Procesamiento de audio y transcripción |
| assets/ | Recursos gráficos |
| screenshots/ | Capturas de funcionamiento |
| requirements.txt | Dependencias de Python |
| install.sh | Instalador automatizado |
| .gitignore | Exclusión de archivos locales y temporales |

## Requisitos

- Ubuntu 24.04 LTS como entorno de referencia.
- Python 3.12.
- Procesador compatible con las dependencias del motor.
- FFmpeg.
- Espacio disponible para almacenar los modelos.
- Conexión a Internet durante la instalación y la descarga inicial de los modelos.

Se recomiendan 8 GB de RAM o más, dependiendo del modelo seleccionado y de la duración del archivo.

## Instalación

Desde la carpeta del repositorio:

```bash
chmod +x install.sh
./install.sh
```

El instalador se encarga de:

1. Instalar las dependencias del sistema.
2. Crear un entorno virtual de Python.
3. Instalar las dependencias de la aplicación.
4. Crear un lanzador en el menú de aplicaciones de Ubuntu.

Una vez completada la instalación, buscar TranscribeLab en el menú de aplicaciones.

También es posible ejecutar la aplicación desde la terminal:

```bash
.venv/bin/python app.py
```

## Funcionamiento

1. Seleccionar un archivo de audio o vídeo.
2. Elegir el idioma o utilizar la detección automática.
3. Seleccionar el modelo de transcripción.
4. Elegir el formato de salida.
5. Indicar la carpeta de destino.
6. Activar o desactivar las marcas de tiempo.
7. Iniciar la transcripción.

Al finalizar, la aplicación genera los archivos correspondientes y muestra una notificación de escritorio.

## Modelos disponibles

| Modelo | Velocidad relativa | Precisión esperada | Consumo de recursos |
|---|---|---|---|
| tiny | Muy alta | Baja | Muy bajo |
| base | Alta | Moderada | Bajo |
| small | Intermedia | Buena | Moderado |
| medium | Menor | Mayor | Alto |

El modelo small está seleccionado por defecto como equilibrio entre precisión, velocidad y consumo de recursos.

Los resultados pueden variar según el idioma, la calidad del audio, el ruido ambiental y las características del equipo.

## Formatos compatibles

**Entrada**

- MP4
- MKV
- AVI
- MOV
- MP3
- WAV
- M4A

**Salida**

- TXT: documento de texto con marcas de tiempo opcionales.
- SRT: archivo de subtítulos compatible con reproductores multimedia y editores de vídeo.

## Rendimiento

Las pruebas se han realizado en un equipo portátil con procesamiento mediante CPU y 16 GB de RAM.

| Parámetro | Resultado observado |
|---|---|
| Procesadores lógicos | 8 |
| Hilos de procesamiento configurados | 4 |
| Cuantización | INT8 |
| Memoria residente de la aplicación | Aproximadamente 1,4 GiB |
| Memoria utilizada por la aplicación | 9,1 % |
| GPU dedicada | No requerida |

![Monitorización de recursos](screenshots/04-rendimiento.png)

Durante la ejecución se observó el aprovechamiento de los cuatro hilos de procesamiento configurados, manteniendo un consumo moderado de memoria RAM.

Los valores corresponden a una captura puntual durante una transcripción y no representan un benchmark completo.

### Validación con archivos de larga duración

Se ha completado satisfactoriamente la transcripción de una grabación
de vídeo de una clase, validando el funcionamiento de la aplicación
en un escenario de uso real.

## Privacidad y seguridad

TranscribeLab ha sido diseñado siguiendo un enfoque de procesamiento local.

- Las grabaciones no se envían a servicios externos de transcripción.
- Los archivos generados se almacenan en el equipo del usuario.
- No se requiere una cuenta de usuario para transcribir.
- No se necesitan claves de API de servicios de transcripción.
- Las preferencias se almacenan localmente.
- Se evita la sobrescritura accidental de transcripciones anteriores.

La instalación y la primera descarga de cada modelo requieren conexión a Internet. Una vez disponibles los modelos y las dependencias, la transcripción puede realizarse sin conexión.

## Licencia

TranscribeLab es un proyecto de código abierto distribuido bajo
la licencia MIT. Consulta el archivo [LICENSE](LICENSE) para más información.
