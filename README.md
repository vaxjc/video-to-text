# Video to Text

Extract content from MP4 videos and convert it to text — ready to analyze with any AI.

This project includes **two scripts** that cover both types of video content:

| Script | What it does | Best for |
|---|---|---|
| `video_to_text.py` | Transcribes **spoken audio** to text | Videos with narration, interviews, podcasts |
| `video_ocr.py` | Extracts **on-screen text** via OCR | Videos with text overlays, captions, titles |

Both output `.md` (Markdown) files — one per video — ready to feed into ChatGPT, Claude, or any other AI for analysis.

## Prerequisites

- **Python 3.9+**
- **ffmpeg** (required by Whisper and MoviePy):

```bash
# macOS
brew install ffmpeg

# Ubuntu / Debian
sudo apt install ffmpeg

# Windows (with Chocolatey)
choco install ffmpeg
```

## Installation

```bash
git clone https://github.com/YOUR_USERNAME/video-to-text.git
cd video-to-text

# Create virtual environment
python3 -m venv venv
source venv/bin/activate   # Linux/macOS
# venv\Scripts\activate    # Windows

# Install dependencies
pip install -r requirements.txt
```

> The first run will download the Whisper and/or EasyOCR models automatically (~250 MB–1.5 GB depending on model size).

## Usage

### 1. Audio transcription (`video_to_text.py`)

Extracts audio from videos and transcribes speech to text using [OpenAI Whisper](https://github.com/openai/whisper). Runs 100% locally — no API key needed.

```bash
# Single video
python video_to_text.py video.mp4

# All MP4s in a folder
python video_to_text.py ./my_videos/

# Use a more accurate model and custom output folder
python video_to_text.py ./my_videos/ -m small -o ./output
```

**Options:**

| Flag | Description | Default |
|---|---|---|
| `-o`, `--output` | Output folder for `.md` files | `transcripciones` |
| `-m`, `--model` | Whisper model: `tiny`, `base`, `small`, `medium`, `large` | `base` |
| `--keep-audio` | Keep extracted `.wav` files | `false` |

**Whisper models:**

| Model | Size | Speed | Accuracy |
|---|---|---|---|
| `tiny` | 39 MB | Very fast | Low |
| `base` | 74 MB | Fast | Acceptable |
| `small` | 244 MB | Moderate | Good |
| `medium` | 769 MB | Slow | Very good |
| `large` | 1.5 GB | Very slow | Excellent |

> For Spanish or multilingual content, `small` or `medium` give the best balance of speed and accuracy.

### 2. On-screen text extraction (`video_ocr.py`)

Captures frames at regular intervals and reads visible text (overlays, titles, captions) using [EasyOCR](https://github.com/JaidedAI/EasyOCR). Automatically deduplicates repeated text across frames.

```bash
# Single video
python video_ocr.py video.mp4

# All MP4s in a folder
python video_ocr.py ./my_videos/

# Custom interval (capture a frame every 2 seconds)
python video_ocr.py ./my_videos/ -i 2 -o ./output
```

**Options:**

| Flag | Description | Default |
|---|---|---|
| `-o`, `--output` | Output folder for `.md` files | `transcripciones` |
| `-i`, `--interval` | Seconds between frame captures | `0.5` |

> Lower intervals capture more text but take longer. For most videos, `1.0` is a good balance.

## Output format

Each video produces a `.md` file in the output folder:

**Audio transcription** (`video_to_text.py`):
```markdown
# My Video Title

Full transcription of the spoken content goes here...
```

**OCR extraction** (`video_ocr.py`):
```markdown
# My Video Title

**[00:04]**

ALWAYS TIRED DISCONNECTED

---

**[00:14]**

mom BURNOUT

---
```

## Project structure

```
video-to-text/
├── video_to_text.py     # Audio transcription (Whisper)
├── video_ocr.py         # On-screen text extraction (EasyOCR)
├── requirements.txt     # Python dependencies
├── .gitignore
├── LICENSE
└── README.md
```

## Tips

- **Which script should I use?** If the video has someone talking, use `video_to_text.py`. If it has text on screen (like social media ads, presentations, or subtitles burned into the video), use `video_ocr.py`. Use both if the video has both.
- **Batch processing:** Both scripts accept a folder path and will process all `.mp4` files inside it.
- **Skip existing:** If a `.md` file already exists for a video, it will be skipped. Delete the file to re-process.
- **GPU acceleration:** EasyOCR and Whisper both support CUDA GPUs automatically if available. This significantly speeds up processing.

## License

[MIT](LICENSE)
