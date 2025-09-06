from pathlib import Path

import whisper


def transcribe_audio(
    file_path: Path,
    output_path: Path | None = None,
) -> tuple[str, Path]:
    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    if not output_path:
        output_path = Path(__file__).parent / "downloads" / f"{file_path.stem}.txt"

    model = whisper.load_model("base")
    result = model.transcribe(str(file_path))

    if output_path:
        output_path.write_text(str(result["text"]), encoding="utf-8")

    return str(result["text"]), output_path


if __name__ == "__main__":
    downloads_dir = Path("downloads")
    print(transcribe_audio(downloads_dir))
