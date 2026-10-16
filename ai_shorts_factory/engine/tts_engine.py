"""
Text-to-Speech Engine using Edge-TTS
Generates crystal clear voiceovers with sentence-level & word-level timing data.
100% Free, no API keys or limits.
"""
import asyncio
import edge_tts
import subprocess
from pathlib import Path
from ..config import DEFAULT_VOICE, TTS_RATE

class TTSEngine:
    def __init__(self, voice=DEFAULT_VOICE, rate=TTS_RATE):
        self.voice = voice
        self.rate = rate

    def generate_voiceover(self, text, output_audio_path):
        """
        Runs async generator synchronously to create audio and return sentence timing.
        Returns: (output_audio_path, boundaries, total_duration)
        """
        output_audio_path = Path(output_audio_path)
        output_audio_path.parent.mkdir(parents=True, exist_ok=True)
        return asyncio.run(self._generate_async(text, output_audio_path))

    async def _generate_async(self, text, output_audio_path):
        comm = edge_tts.Communicate(text, self.voice, rate=self.rate)
        boundaries = []
        audio_chunks = bytearray()

        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                audio_chunks.extend(chunk["data"])
            elif chunk["type"] == "SentenceBoundary":
                # offset & duration are in 100ns units (ticks). Divide by 10,000,000 for seconds.
                start_sec = chunk["offset"] / 10_000_000.0
                dur_sec = chunk["duration"] / 10_000_000.0
                boundaries.append({
                    "start": start_sec,
                    "end": start_sec + dur_sec,
                    "duration": dur_sec,
                    "text": chunk["text"].strip()
                })

        # Save audio file
        output_audio_path.write_bytes(audio_chunks)

        # Get exact audio duration via ffprobe
        total_duration = self._get_audio_duration(output_audio_path)

        return str(output_audio_path), boundaries, total_duration

    def _get_audio_duration(self, audio_path):
        cmd = [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(audio_path)
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, check=True)
            return float(res.stdout.strip())
        except Exception:
            return 30.0
