"""
video_to_text.py
Extrae el audio de videos MP4 y lo transcribe a texto usando Whisper (OpenAI).
Los archivos de texto resultantes se guardan en una carpeta de salida.
"""

import argparse
import os
import sys
import glob
import time

from moviepy import VideoFileClip
import whisper


def extract_audio(video_path: str, audio_output_dir: str) -> str:
    """Extrae el audio de un video MP4 y lo guarda como WAV."""
    filename = os.path.splitext(os.path.basename(video_path))[0]
    audio_path = os.path.join(audio_output_dir, f"{filename}.wav")

    print(f"  Extrayendo audio de: {os.path.basename(video_path)}")
    video = VideoFileClip(video_path)
    video.audio.write_audiofile(audio_path, logger=None)
    video.close()

    return audio_path


def transcribe_audio(audio_path: str, model) -> str:
    """Transcribe un archivo de audio a texto usando Whisper."""
    print(f"  Transcribiendo: {os.path.basename(audio_path)}")
    result = model.transcribe(audio_path, fp16=False)
    return result["text"]


def process_video(video_path: str, model, audio_dir: str, output_dir: str) -> None:
    """Procesa un video: extrae audio, transcribe y guarda el texto."""
    filename = os.path.splitext(os.path.basename(video_path))[0]
    md_path = os.path.join(output_dir, f"{filename}.md")

    # Si ya existe la transcripción, saltar
    if os.path.exists(md_path):
        print(f"  [Saltado] Ya existe: {md_path}")
        return

    start = time.time()

    # 1. Extraer audio
    audio_path = extract_audio(video_path, audio_dir)

    # 2. Transcribir
    text = transcribe_audio(audio_path, model)

    # 3. Guardar como markdown
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(f"# {filename}\n\n")
        f.write(text.strip())
        f.write("\n")

    # 4. Limpiar audio temporal
    os.remove(audio_path)

    elapsed = time.time() - start
    print(f"  Guardado en: {md_path} ({elapsed:.1f}s)")


def main():
    parser = argparse.ArgumentParser(
        description="Extrae audio de videos MP4 y lo transcribe a texto con Whisper."
    )
    parser.add_argument(
        "input",
        help="Ruta a un archivo MP4 o a una carpeta con videos MP4.",
    )
    parser.add_argument(
        "-o", "--output",
        default="transcripciones",
        help="Carpeta de salida para los archivos .md (default: transcripciones).",
    )
    parser.add_argument(
        "-m", "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Modelo de Whisper a usar (default: base). Modelos más grandes = más precisos pero más lentos.",
    )
    parser.add_argument(
        "--keep-audio",
        action="store_true",
        help="Conservar los archivos de audio extraídos.",
    )

    args = parser.parse_args()

    # Resolver rutas
    input_path = os.path.abspath(args.input)
    output_dir = os.path.abspath(args.output)
    audio_dir = os.path.join(output_dir, "_audio_temp")

    # Recopilar videos
    if os.path.isfile(input_path):
        if not input_path.lower().endswith(".mp4"):
            print("Error: El archivo debe ser .mp4")
            sys.exit(1)
        videos = [input_path]
    elif os.path.isdir(input_path):
        videos = sorted(glob.glob(os.path.join(input_path, "*.mp4")))
        if not videos:
            print(f"No se encontraron archivos .mp4 en: {input_path}")
            sys.exit(1)
    else:
        print(f"Error: No se encuentra la ruta: {input_path}")
        sys.exit(1)

    # Crear directorios
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(audio_dir, exist_ok=True)

    print(f"\n{'='*60}")
    print(f"  Videos encontrados: {len(videos)}")
    print(f"  Modelo Whisper:     {args.model}")
    print(f"  Salida:             {output_dir}")
    print(f"{'='*60}\n")

    # Cargar modelo Whisper
    print(f"Cargando modelo Whisper '{args.model}'...")
    model = whisper.load_model(args.model)
    print("Modelo cargado.\n")

    # Procesar cada video
    for i, video_path in enumerate(videos, 1):
        print(f"[{i}/{len(videos)}] {os.path.basename(video_path)}")
        try:
            process_video(video_path, model, audio_dir, output_dir)
        except Exception as e:
            print(f"  [Error] {e}")
        print()

    # Limpiar carpeta temporal de audio
    if not args.keep_audio:
        try:
            os.rmdir(audio_dir)
        except OSError:
            pass

    print("¡Transcripción completada!")
    print(f"Archivos de texto en: {output_dir}")


if __name__ == "__main__":
    main()
