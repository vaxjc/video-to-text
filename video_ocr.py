"""
video_ocr.py
Extrae texto visible (overlays, subtítulos) de videos MP4 usando OCR.
Captura frames a intervalos regulares, aplica OCR y deduplica el texto.
"""

import argparse
import os
import sys
import glob
import time

import cv2
import easyocr
from difflib import SequenceMatcher


def similarity(a: str, b: str) -> float:
    """Calcula similitud entre dos strings (0.0 a 1.0)."""
    return SequenceMatcher(None, a, b).ratio()


def extract_text_from_frame(frame, reader, min_confidence: float = 0.4) -> str:
    """Extrae texto de un frame usando EasyOCR con filtro de confianza."""
    results = reader.readtext(frame)
    # Filtrar por confianza y largo mínimo
    lines = []
    for (bbox, text, conf) in results:
        text = text.strip()
        if conf >= min_confidence and len(text) >= 2:
            lines.append(text)
    return " ".join(lines) if lines else ""


def extract_text_from_video(video_path: str, reader, interval_sec: float = 1.0) -> list[dict]:
    """
    Extrae texto de un video capturando frames cada `interval_sec` segundos.
    Retorna lista de dicts con timestamp y texto.
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"No se pudo abrir el video: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps if fps > 0 else 0
    frame_interval = int(fps * interval_sec)

    print(f"  Duración: {duration:.1f}s | FPS: {fps:.0f} | Intervalo: cada {interval_sec}s")

    results = []
    frame_num = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_num % frame_interval == 0:
            timestamp = frame_num / fps
            text = extract_text_from_frame(frame, reader)
            if text and len(text) > 5:
                results.append({"timestamp": timestamp, "text": text})

        frame_num += 1

    cap.release()
    return results


def deduplicate_texts(results: list[dict], threshold: float = 0.6) -> list[dict]:
    """
    Elimina textos duplicados o muy similares.
    Compara contra todos los textos ya aceptados, no solo el anterior.
    """
    if not results:
        return []

    deduped = [results[0]]
    for entry in results[1:]:
        is_duplicate = False
        for existing in deduped:
            if similarity(entry["text"], existing["text"]) >= threshold:
                is_duplicate = True
                break
        if not is_duplicate:
            deduped.append(entry)
    return deduped


def format_timestamp(seconds: float) -> str:
    """Formatea segundos a MM:SS."""
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"


def process_video(video_path: str, reader, output_dir: str, interval: float) -> None:
    """Procesa un video: extrae texto por OCR y guarda como markdown."""
    filename = os.path.splitext(os.path.basename(video_path))[0]
    md_path = os.path.join(output_dir, f"{filename}.md")

    if os.path.exists(md_path):
        print(f"  [Saltado] Ya existe: {md_path}")
        return

    start = time.time()

    # 1. Extraer texto de frames
    raw_results = extract_text_from_video(video_path, reader, interval)
    print(f"  Frames con texto: {len(raw_results)}")

    # 2. Deduplicar
    unique_results = deduplicate_texts(raw_results)
    print(f"  Textos únicos: {len(unique_results)}")

    # 3. Guardar como markdown
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(f"# {filename}\n\n")
        if unique_results:
            for entry in unique_results:
                ts = format_timestamp(entry["timestamp"])
                f.write(f"**[{ts}]**\n\n")
                f.write(f"{entry['text']}\n\n---\n\n")
        else:
            f.write("*No se detectó texto visible en este video.*\n")

    elapsed = time.time() - start
    print(f"  Guardado en: {md_path} ({elapsed:.1f}s)")


def main():
    parser = argparse.ArgumentParser(
        description="Extrae texto visible (overlays/subtítulos) de videos MP4 usando OCR."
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
        "-i", "--interval",
        type=float,
        default=0.5,
        help="Intervalo en segundos entre capturas de frames (default: 0.5).",
    )

    args = parser.parse_args()

    input_path = os.path.abspath(args.input)
    output_dir = os.path.abspath(args.output)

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

    os.makedirs(output_dir, exist_ok=True)

    print(f"\n{'='*60}")
    print(f"  Videos a procesar: {len(videos)}")
    print(f"  Intervalo OCR:     {args.interval}s")
    print(f"  Salida:            {output_dir}")
    print(f"{'='*60}\n")

    # Cargar modelo EasyOCR una sola vez
    print("Cargando modelo EasyOCR...")
    reader = easyocr.Reader(['en'], gpu=False)
    print("Modelo cargado.\n")

    for i, video_path in enumerate(videos, 1):
        print(f"[{i}/{len(videos)}] {os.path.basename(video_path)}")
        try:
            process_video(video_path, reader, output_dir, args.interval)
        except Exception as e:
            print(f"  [Error] {e}")
        print()

    print("¡OCR completado!")
    print(f"Archivos en: {output_dir}")


if __name__ == "__main__":
    main()
