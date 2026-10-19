import re
import os
import subprocess
import asyncio
from pathlib import Path
import speech_recognition as sr
from pydub import AudioSegment
import edge_tts

DEFAULT_VOICE = "en-GB-RyanNeural" # Classic sophisticated JARVIS voice

def clean_text_for_speech(text: str) -> str:
    """Removes markdown syntax, URLs, and code blocks for smooth speech output."""
    # Remove code blocks
    text = re.sub(r'```.*?```', 'code block omitted', text, flags=re.DOTALL)
    # Remove inline code
    text = re.sub(r'`(.*?)`', r'\1', text)
    # Remove markdown links [title](url) -> title
    text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)
    # Remove markdown headers, bold, italics, bullets
    text = re.sub(r'[#*_~•]', '', text)
    # Remove multiple spaces/newlines
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def transcribe_audio_file(input_file: str) -> str:
    """Converts any audio file (e.g. Telegram .oga/.ogg) to wav and transcribes speech to text."""
    input_path = Path(input_file)
    wav_path = input_path.with_suffix('.wav')
    
    try:
        # Convert to wav using ffmpeg
        subprocess.run(
            ['ffmpeg', '-y', '-i', str(input_path), '-ac', '1', '-ar', '16000', str(wav_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True
        )

        recognizer = sr.Recognizer()
        with sr.AudioFile(str(wav_path)) as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)
            return text
    except sr.UnknownValueError:
        return ""
    except Exception as e:
        print(f"[Voice STT Error]: {e}")
        return ""
    finally:
        if wav_path.exists() and wav_path != input_path:
            try:
                wav_path.unlink()
            except Exception:
                pass

async def text_to_speech_async(text: str, output_path: str, voice: str = DEFAULT_VOICE):
    """Synthesizes text into high-fidelity neural audio using Edge-TTS."""
    clean_text = clean_text_for_speech(text)
    if not clean_text:
        clean_text = "Task completed, sir."
    
    # Cap speech length if text is enormous (JARVIS summarizes)
    if len(clean_text) > 800:
        clean_text = clean_text[:800] + "... and more details have been printed in your chat, sir."
        
    communicate = edge_tts.Communicate(clean_text, voice)
    await communicate.save(output_path)
    return output_path

def text_to_speech(text: str, output_path: str, voice: str = DEFAULT_VOICE) -> str:
    """Synchronous wrapper for text_to_speech_async."""
    asyncio.run(text_to_speech_async(text, output_path, voice))
    return output_path

def play_through_pc_speakers(audio_file: str):
    """Plays audio through the Ubuntu PC's physical speakers if ffplay is available."""
    try:
        subprocess.Popen(
            ['ffplay', '-nodisp', '-autoexit', '-loglevel', 'quiet', audio_file],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
    except Exception:
        pass
