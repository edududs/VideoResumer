import os
from pathlib import Path

import tiktoken
import whisper
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from moviepy import AudioFileClip
from pytubefix import YouTube
from pytubefix.cli import on_progress

load_dotenv()


class FileManager:
    def __init__(self, filename: str):
        self.base_dir = Path(__file__).resolve().parent
        self.filename = Path(filename)
        self.name = self.filename.stem

    def save(self, content: str):
        path = self.make_dir()
        file = Path(path, f"{self.name}.md")
        file.write_text(content, encoding="utf-8")

    def make_dir(self) -> str:
        path = self.base_dir / self.name
        path.mkdir(parents=True, exist_ok=True)
        return str(path)


class YTDownloader:
    def __init__(self, video_url: str):
        self.yt = YouTube(video_url, on_progress_callback=on_progress)
        self.path = Path(FileManager(self.yt.title).make_dir())
        self.title = self.yt.title

    def download_audio(self) -> Path:
        # stream = self.yt.streams.filter(only_audio=True).first()
        stream = self.yt.streams.get_audio_only()
        if not stream:
            raise Exception("Audio stream not found.")
        print(self.path)

        audio_filename = Path(self.path, f"{self.path.stem}_audio_temp.mp4")
        stream.download(filename=str(audio_filename))
        return audio_filename

    def download_video(self) -> Path:
        stream = self.yt.streams.get_highest_resolution()
        if not stream:
            raise Exception("Video stream not found.")
        video_filename = Path(self.path, f"{self.title}_video_temp.mp4")
        stream.download(filename=str(video_filename))
        return video_filename


class AudioExtractor:
    def __init__(self, video_path: Path):
        self.video_path = video_path

    def extract(self) -> Path:
        clip = AudioFileClip(self.video_path)
        print(self.video_path)
        audio_filename = self.video_path.with_suffix(".wav")
        clip.write_audiofile(str(audio_filename), codec="pcm_s16le")
        return audio_filename


class AudioTranscriber:
    def __init__(self, audio_path: Path):
        self.audio_path = audio_path
        self.model = whisper.load_model("base")

    def transcribe(self, save=False) -> str | list:
        result = self.model.transcribe(str(self.audio_path))
        if not result:
            raise Exception("No result in transcription.")
        if save:
            self.save(result["text"])
        return result["text"]

    def save(self, transcription):
        audio_path = Path(self.audio_path)
        _dir = audio_path.parent
        filename = audio_path.stem
        if "_audio_temp" in filename:
            filename = filename.replace("_audio_temp", "")
        file = Path(_dir, f"{filename}.txt")
        file.write_text(transcription, encoding="utf-8")
        return str(file)


class TextSummarizer:
    def __init__(self):
        self.chat = ChatGroq(model=os.getenv("MODEL", ""), stop_sequences=["\n\n"])

    def count_tokens(self, text: str, model: str = os.getenv("MODEL", "")) -> int:
        try:
            tokenizer = tiktoken.encoding_for_model(model)
        except KeyError:
            tokenizer = tiktoken.get_encoding("cl100k_base")
        print("Texto do count_tokens:", text)
        print("Quantidade de tokens:", len(tokenizer.encode(text)))
        return len(tokenizer.encode(text))

    def split_text(self, text: str, max_tokens: int = 5900) -> list[str]:
        tokenizer = tiktoken.encoding_for_model(os.getenv("MODEL", ""))
        tokens = tokenizer.encode(text)
        chunks = []

        while tokens:
            chunk = tokens[:max_tokens]
            chunks.append(tokenizer.decode(chunk))
            tokens = tokens[max_tokens:]

        return chunks

    def get_overview(self, text: str) -> str:
        """Cria uma visão geral do conteúdo para orientar o resumo."""
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "Você é um assistente que analisa o conteúdo de vídeos para gerar um resumo estruturado.",
                ),
                (
                    "human",
                    f"Analise o seguinte texto e forneça um resumo geral do objetivo e estrutura do vídeo: {text}",
                ),
            ],
        )
        response = self.chat.invoke(prompt.format_prompt().to_messages()).content
        if isinstance(response, list):
            raise ValueError("Erro ao gerar visão geral, resposta da IA em lista.")
        return response

    def summarize_chunk(self, chunk, overview: str):
        """Resume um chunk com base no contexto geral."""
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    f"Você é um assistente que resume vídeos detalhadamente. Use o contexto geral: {overview}",
                ),
                ("human", f"Resumo do seguinte trecho: {chunk}"),
            ],
        )
        response = self.chat.invoke(prompt.format_prompt().to_messages()).content
        if isinstance(response, list):
            raise ValueError("Erro ao gerar resumo, resposta da IA em lista.")
        return response

    def summarize(self, text: str):
        max_tokens = 5900
        token_count = self.count_tokens(text)

        if token_count > max_tokens:
            print("Gerando visão geral...")
            overview = self.get_overview(text)
            print("Visão geral:", overview)
            print("Dividindo texto...")
            chunks = self.split_text(text, max_tokens)
            summaries = [str(self.summarize_chunk(chunk, overview)) for chunk in chunks]
            return "\n\n".join(summaries)

        return self.summarize_chunk(text, self.get_overview(text))


class VideoSummaryPipeline:
    def __init__(self, video_url: str):
        self.downloader = YTDownloader(video_url)
        self.title = self.downloader.title

    def run(self):
        audio_path = self.downloader.download_audio()
        extractor = AudioExtractor(audio_path)
        wav_path = extractor.extract()
        transcript = AudioTranscriber(wav_path).transcribe(save=True)
        if isinstance(transcript, list):
            raise ValueError("Erro ao transcrever, resposta da IA em lista.")
        return TextSummarizer().summarize(transcript)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python main.py <YouTube Video URL>")
        sys.exit(1)

    url = sys.argv[1]
    try:
        pipeline = VideoSummaryPipeline(url)
        summary = pipeline.run()

        fm = FileManager(pipeline.title)
        fm.save(summary)
        print("Resumo salvo.")
    except ValueError as e:
        print(e)
    # texto = Path("Anatomia 1 - Sistema Esquelético/Anatomia 1 - Sistema Esquelético.txt").read_text(encoding="utf-8")
    # print(TextSummarizer().count_tokens(texto))
