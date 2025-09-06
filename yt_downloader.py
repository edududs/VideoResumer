from pathlib import Path

from pytubefix import YouTube
from pytubefix.cli import on_progress


class YTDownloader:
    def __init__(self, video_url: str):
        self.yt = YouTube(video_url, on_progress_callback=on_progress)

    def config_output_path(self, output_path: Path | None = None) -> Path:
        if not output_path:
            output_path = Path(__file__).parent / "downloads"
            output_path.mkdir(parents=True, exist_ok=True)
        return output_path

    def download_video(self, output_path: Path | None = None) -> str | None:
        output_path = self.config_output_path(output_path)

        stream = self.yt.streams.get_lowest_resolution()
        if not stream:
            raise ValueError("No video stream found")

        return stream.download(output_path=str(output_path))

    def download_audio(self, output_path: Path | None = None) -> str | None:
        output_path = self.config_output_path(output_path)

        stream = self.yt.streams.get_audio_only()
        if not stream:
            raise ValueError("No audio stream found")

        return stream.download(output_path=str(output_path))
