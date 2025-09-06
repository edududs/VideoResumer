## VideoResumer

A small toolkit to download YouTube videos, extract audio, transcribe with Whisper, and optionally summarize the transcript using a Groq LLM via LangChain.

### Features

- Download video or audio from YouTube using `pytubefix`
- Extract audio track with `moviepy`
- Transcribe audio using `openai-whisper`
- Split/count tokens with `tiktoken`
- Summarize text with `langchain-groq` (requires GROQ API key)

### Requirements

- Python 3.13+
- FFmpeg installed and available in PATH (required by moviepy/whisper)
  - macOS: `brew install ffmpeg`
  - Linux (Debian/Ubuntu): `sudo apt update && sudo apt install -y ffmpeg`

### Setup

You can use either uv (recommended) or pip.

Using uv:

```bash
uv sync
```

Using pip:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

### Environment Variables

Copy `.env.example` to `.env` and fill in the values.

- `GROQ_API_KEY`: Your Groq API key (required for summarization)
- `MODEL`: Groq model name (e.g. `llama-3.1-70b-versatile`)

### Usage

Run simple download + transcription flow (writes transcript to `downloads/<video>.txt`):

```bash
python main.py
```

The URL used in `main.py` can be edited in the file.

Run end-to-end pipeline with optional summarization (CLI arg is the YouTube URL):

```bash
python v1.py "https://www.youtube.com/watch?v=YOUR_VIDEO_ID"
```

This will:

- Download the audio to a folder named after the video title
- Extract `.wav`, transcribe with Whisper, and save the transcript
- Summarize the transcript (if `GROQ_API_KEY` and `MODEL` are configured) and save a `.md` summary in the same folder

### Notes

- Large models and videos can take time and memory. Start with smaller models like `base` for Whisper.
- If tokenization fails for a specific model, the code falls back to a default encoding.

### License

MIT
