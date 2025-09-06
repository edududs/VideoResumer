from pathlib import Path

from transcript import transcribe_audio
from yt_downloader import YTDownloader

if __name__ == "__main__":
    yt = YTDownloader(
        "https://www.youtube.com/watch?v=cw8-KFVXpTE&t=180s&ab_channel=DennisIvy",
    )
    download_path = Path(yt.download_video() or "")
    print(download_path)
    print(transcribe_audio(download_path, output_path=Path("transcript.txt")))
