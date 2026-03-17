from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

import imageio_ffmpeg
import whisper
import yt_dlp
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, HttpUrl


app = FastAPI(title="TikTok Speech Extractor", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TranscribeRequest(BaseModel):
    url: HttpUrl
    model_size: str = "base"


class Segment(BaseModel):
    start: float
    end: float
    text: str


class TranscribeResponse(BaseModel):
    text: str
    language: str | None
    model_size: str
    segments: list[Segment]


ALLOWED_MODELS = {"tiny", "base", "small", "medium", "large"}


@app.get("/")
async def serve_index() -> FileResponse:
    return FileResponse("index.html")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


def _download_audio(video_url: str, target_dir: Path) -> Path:
    output_template = str(target_dir / "audio.%(ext)s")
    ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()
    ydl_opts: dict[str, Any] = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "quiet": True,
        "noprogress": True,
        "ffmpeg_location": ffmpeg_path,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([video_url])

    downloaded = sorted(target_dir.glob("audio.*"))
    if not downloaded:
        raise RuntimeError("音频下载失败，请确认链接可访问。")

    return downloaded[0]


@app.post("/api/transcribe", response_model=TranscribeResponse)
async def transcribe(req: TranscribeRequest) -> TranscribeResponse:
    model_size = req.model_size.lower().strip()
    if model_size not in ALLOWED_MODELS:
        raise HTTPException(status_code=400, detail=f"不支持的模型：{model_size}")

    try:
        with tempfile.TemporaryDirectory() as tmp_dir:
            audio_path = _download_audio(str(req.url), Path(tmp_dir))

            model = whisper.load_model(model_size)
            result = model.transcribe(str(audio_path), fp16=False)

            segments = [
                Segment(start=item["start"], end=item["end"], text=item["text"].strip())
                for item in result.get("segments", [])
            ]

            return TranscribeResponse(
                text=(result.get("text") or "").strip(),
                language=result.get("language"),
                model_size=model_size,
                segments=segments,
            )
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"处理失败：{exc}") from exc
