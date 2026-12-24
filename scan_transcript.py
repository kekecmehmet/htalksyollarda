"""Fetch Turkish captions only. Leave classification and scan-state to the reviewer."""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.request import urlopen

from requests import Session
from youtube_transcript_api import YouTubeTranscriptApi


class CaptionSession(Session):
    def request(self, *args, **kwargs):
        kwargs.setdefault("timeout", 15)
        return super().request(*args, **kwargs)


def api_rows(video):
    with CaptionSession() as session:
        data = YouTubeTranscriptApi(http_client=session).fetch(video, languages=["tr"])
    return [(s.start, s.text) for s in data]


def subtitle_rows(video):
    with tempfile.TemporaryDirectory() as directory:
        subprocess.run([
            sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-playlist",
            "--no-cache-dir", "--skip-download", "--write-subs", "--write-auto-subs",
            "--sub-langs", "tr", "--sub-format", "json3", "--socket-timeout", "15",
            "--retries", "1", "--quiet", "-o", "captions.%(ext)s",
            "https://www.youtube.com/watch?v=" + video,
        ], cwd=directory, timeout=90, check=True, capture_output=True)
        data = json.loads(Path(directory, "captions.tr.json3").read_text())
    return [(e["tStartMs"] / 1000, "".join(s.get("utf8", "") for s in e["segs"]))
            for e in data["events"] if e.get("segs")]


def duration(video):
    with urlopen("https://www.youtube.com/watch?v=" + video, timeout=15) as response:
        page = response.read().decode()
    player, _ = json.JSONDecoder().raw_decode(page.split("var ytInitialPlayerResponse = ", 1)[1])
    details = player["videoDetails"]
    if details["videoId"] != video or details.get("isLive"):
        raise ValueError("Yayın henüz tamamlanmadı veya kimlik uyuşmuyor")
    return int(details["lengthSeconds"])


def timestamp(seconds):
    minutes, sec = divmod(int(seconds), 60)
    return f"{minutes // 60}:{minutes % 60:02}:{sec:02}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("video")
    parser.add_argument("--duration", type=int, help="Doğrulanmış kayıt süresi (saniye)")
    parser.add_argument("--fallback-first", action="store_true")
    args = parser.parse_args()
    if not re.fullmatch(r"[\w-]{11}", args.video, re.ASCII):
        parser.error("Geçersiz video kimliği")
    length = args.duration
    if length is None:
        try:
            length = duration(args.video)
        except Exception as exc:
            print("Süre doğrulanamadı:", type(exc).__name__, file=sys.stderr)
    sources = [api_rows, subtitle_rows]
    if args.fallback_first:
        sources.reverse()
    for fetch in sources:
        try:
            rows = [(t, " ".join(line.split())) for t, line in fetch(args.video) if line.strip()]
            times = [t for t, _ in rows]
            if len(times) < 2 or times != sorted(times):
                raise ValueError("Boş veya sırasız metin")
            gap = max(b - a for a, b in zip(times, times[1:]))
            print(fetch.__name__, len(rows), timestamp(times[0]), timestamp(times[-1]),
                  "süre:", length, "en uzun aralık:", round(gap, 1), file=sys.stderr)
            if times[0] > 60 or gap > 60 or (length is not None and abs(length - times[-1]) > 60):
                print("Eksik olabilecek metin, inceleme bekliyor.", file=sys.stderr)
                continue
            with tempfile.NamedTemporaryFile(mode="w", prefix="htalks-" + args.video + "-",
                                             suffix=".txt", encoding="utf-8", delete=False) as out:
                for t, line in rows:
                    print(timestamp(t), line, file=out)
            print(out.name)
            return 0 if length else 2
        except Exception as exc:
            print(fetch.__name__, type(exc).__name__, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
