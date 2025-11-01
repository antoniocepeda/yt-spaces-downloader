# yt-spaces-downloader

CLI helper for pulling recorded X/Twitter Spaces audio using [`yt-dlp`](https://github.com/yt-dlp/yt-dlp).

## Prerequisites

- Python 3.9+
- `ffmpeg` available on your PATH (required by yt-dlp for audio muxing)

## Setup

```bash
cd ~/Desktop/yt-spaces-downloader
python3.12 -m venv .venv   # install via Homebrew: brew install python@3.12
source .venv/bin/activate  # macOS/Linux
pip install --upgrade pip
pip install -r requirements.txt
```

## Usage

Download a public recorded Space:

```bash
python main.py "https://x.com/i/spaces/1OyKAWgagpqJb"
```

Options:

- `-o/--output`: custom output template (defaults to `%(title)s.%(ext)s`)
- `-f/--format`: pass a custom yt-dlp format string (`bestaudio/best` by default)
- `--cookies`: supply a path to `cookies.txt` if the Space needs authentication
- `--dry-run`: fetch metadata without downloading (passes `--simulate`)

Example saving to a specific folder:

```bash
python main.py "https://x.com/i/spaces/1OyKAWgagpqJb" \
  --output "~/Downloads/spaces/%(upload_date)s - %(title)s.%(ext)s"
```

## Transcribing Locally with WhisperX

WhisperX combines Whisper transcription with speaker diarization.

1. (Optional) Create a free Hugging Face account and generate a read token. Request access to `pyannote/speaker-diarization-3.1` if prompted.
2. Activate the virtualenv: `source .venv/bin/activate`
3. Install PyTorch (CPU build on macOS unless you have CUDA) and WhisperX:
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
   pip install whisperx
   ```
4. Export your Hugging Face token for diarization:
   ```bash
   export HF_TOKEN=hf_your_token_here
   ```
5. Run the transcription with speaker labels:
   ```bash
   whisperx "Your Space.m4a" --diarize --hf_token "$HF_TOKEN" --model large-v2 --language en
   ```

- Output files (`.txt`, `.vtt`, `.srt`, `.json`) are written beside the audio with speaker tags.
- On machines with NVIDIA GPUs (e.g., RTX 3070) install PyTorch with CUDA support before `pip install whisperx`:
  ```bash
  pip install torch --index-url https://download.pytorch.org/whl/cu121
  pip install whisperx
  ```
- Rebuild the virtualenv when moving this project to another OS (virtualenvs are not portable across macOS/Windows).

## Notes

- Outputs are controlled entirely by yt-dlp templates; see `yt-dlp --help` for more.
- Recorded Spaces occasionally require sign-in; export cookies from a browser and point `--cookies` to the file.
- Combine this script with CRON or other automation if you want scheduled downloads.
