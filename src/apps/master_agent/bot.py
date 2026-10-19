import sys
import os
import tempfile
from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

import logging
import asyncio
from datetime import datetime
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application, CommandHandler, MessageHandler, filters, ContextTypes
)
from config import TELEGRAM_BOT_TOKEN
from ai_engine import process_agent_turn
from tools import get_system_health, list_running_services, remember, recall, run_job_hunt
from voice_engine import transcribe_audio_file, text_to_speech_async, play_through_pc_speakers

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger("JARVIS-Agent")

# In-memory session history: chat_id -> list of message dicts
user_sessions = {}
# Voice mode preferences: chat_id -> bool (default True: reply with voice when voice is sent)
voice_always_on = {}

def get_history(chat_id: int):
    if chat_id not in user_sessions:
        user_sessions[chat_id] = []
    return user_sessions[chat_id]

async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = (
        "🎙️ *Good day, Pradeep. JARVIS Personal AI is online.*\n\n"
        "I am your voice-enabled autonomous agent running directly on your Ubuntu machine.\n\n"
        "🗣️ *Iron Man Voice Controls:*\n"
        "• **Hold the Mic & Speak**: Send a voice note anytime. I will transcribe your voice, execute the required tasks, and reply back speaking with neural voice.\n"
        "• `/voice on` / `/voice off` - Toggle voice replies for typed text messages.\n\n"
        "⚡ *Autonomous Capabilities:*\n"
        "• *Terminal & Code*: Run terminal commands, test repositories, fix scripts.\n"
        "• *System Telemetry*: Real-time CPU, RAM, disk capacity, and load stats.\n"
        "• *Email Dispatch*: Send emails directly to your Outlook inbox.\n"
        "• *Job Automation*: Launch QlikHunter or LinkedIn scrapers.\n"
        "• *Persistent Memory*: Save notes, tasks, and preferences.\n\n"
        "💡 *Quick Commands:*\n"
        "• `/status` - Live hardware & active service metrics\n"
        "• `/brief` - Generate executive briefing report\n"
        "• `/jobs` - Run or inspect job scrapers\n"
        "• `/remember <key> <val>` - Store a note\n"
        "• `/recall [query]` - Retrieve stored notes\n"
        "• `/clear` - Reset context window\n\n"
        "Go ahead—tap the microphone and tell me what you need done, sir."
    )
    await update.message.reply_text(msg, parse_mode="Markdown")

async def status_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    health = get_system_health()
    services = list_running_services()
    await update.message.reply_text(f"{health}\n\n{services}")

async def brief_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Compiling your executive briefing report, sir...")
    health = get_system_health()
    memories = recall()
    prompt = (
        f"Generate a crisp, professional daily executive briefing for Pradeep using this data:\n"
        f"Data:\n{health}\n\nMemories/Tasks:\n{memories}\n"
        f"Format with sections: 1. System Health, 2. Active Priorities, 3. Recommended Actions."
    )
    history = [{"role": "user", "content": prompt}]
    reply, engine = process_agent_turn(history)
    try:
        await update.message.reply_text(f"{reply}\n\n_(Generated via {engine})_", parse_mode="Markdown")
    except Exception:
        await update.message.reply_text(f"{reply}\n\n(Generated via {engine})")

async def voice_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    arg = context.args[0].lower() if context.args else ""
    if arg == "on":
        voice_always_on[chat_id] = True
        await update.message.reply_text("🎙️ Voice reply mode is now **ON** for all messages.")
    elif arg == "off":
        voice_always_on[chat_id] = False
        await update.message.reply_text("🔇 Voice reply mode is now **OFF** for text messages (still responds with voice when you send voice notes).")
    else:
        current = "ON" if voice_always_on.get(chat_id, False) else "OFF"
        await update.message.reply_text(f"Voice reply for text messages is currently **{current}**.\nUse `/voice on` or `/voice off` to change.")

async def jobs_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    res = run_job_hunt("qlik")
    await update.message.reply_text(f"🎯 {res}")

async def remember_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    if len(args) < 2:
        await update.message.reply_text("Usage: `/remember <key> <value>`", parse_mode="Markdown")
        return
    key = args[0]
    val = " ".join(args[1:])
    res = remember(key, val)
    await update.message.reply_text(res)

async def recall_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = " ".join(context.args) if context.args else ""
    res = recall(query)
    await update.message.reply_text(res)

async def clear_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_sessions[chat_id] = []
    await update.message.reply_text("🧹 Conversation context cleared.")

async def handle_voice_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    voice = update.message.voice
    if not voice:
        return

    await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.RECORD_VOICE)

    # 1. Download voice note
    with tempfile.NamedTemporaryFile(suffix=".oga", delete=False) as temp_in:
        oga_path = temp_in.name

    try:
        tg_file = await context.bot.get_file(voice.file_id)
        await tg_file.download_to_drive(custom_path=oga_path)

        # 2. Transcribe voice note
        transcribed_text = transcribe_audio_file(oga_path)
        if not transcribed_text:
            await update.message.reply_text("⚠️ Could not clearly hear the audio, sir. Could you please repeat?")
            return

        logger.info(f"[Voice Received from {chat_id}]: {transcribed_text}")
        await update.message.reply_text(f"🎧 *Heard:* \"_{transcribed_text}_\"", parse_mode="Markdown")

        # 3. Process task via Agent Brain
        history = get_history(chat_id)
        history.append({"role": "user", "content": transcribed_text})
        if len(history) > 16:
            history = history[-16:]
            user_sessions[chat_id] = history

        await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.RECORD_VOICE)
        reply_text, engine_used = process_agent_turn(history)
        history.append({"role": "assistant", "content": reply_text})

        # 4. Generate JARVIS neural speech audio
        with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_out:
            mp3_path = temp_out.name

        await text_to_speech_async(reply_text, mp3_path)
        
        # Play on PC desk speakers if near
        play_through_pc_speakers(mp3_path)

        # Send Voice reply back to Telegram
        with open(mp3_path, "rb") as voice_file:
            await update.message.reply_voice(
                voice=voice_file,
                caption=f"⚙️ _[Engine: {engine_used}]_",
                parse_mode="Markdown"
            )

        # Send Text version for reading
        try:
            await update.message.reply_text(reply_text, parse_mode="Markdown")
        except Exception:
            await update.message.reply_text(reply_text)

    except Exception as e:
        logger.error(f"Error handling voice message: {e}")
        await update.message.reply_text(f"⚠️ Voice processing error: {e}")
    finally:
        # Cleanup temp audio files
        for p in [oga_path, mp3_path if 'mp3_path' in locals() else None]:
            if p and os.path.exists(p):
                try:
                    os.unlink(p)
                except Exception:
                    pass

async def handle_text_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    chat_id = update.effective_chat.id
    user_text = update.message.text

    history = get_history(chat_id)
    history.append({"role": "user", "content": user_text})
    if len(history) > 16:
        history = history[-16:]
        user_sessions[chat_id] = history

    await context.bot.send_chat_action(chat_id=chat_id, action=ChatAction.TYPING)

    try:
        reply_text, engine_used = process_agent_turn(history)
        history.append({"role": "assistant", "content": reply_text})
        
        footer = f"\n\n⚙️ _[Brain: {engine_used}]_"
        try:
            await update.message.reply_text(reply_text + footer, parse_mode="Markdown")
        except Exception:
            await update.message.reply_text(reply_text + f"\n\n⚙️ [Brain: {engine_used}]")

        # If user turned on /voice on, synthesize and send voice note too
        if voice_always_on.get(chat_id, False):
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as temp_out:
                mp3_path = temp_out.name
            await text_to_speech_async(reply_text, mp3_path)
            with open(mp3_path, "rb") as voice_file:
                await update.message.reply_voice(voice=voice_file)
            play_through_pc_speakers(mp3_path)
            try:
                os.unlink(mp3_path)
            except Exception:
                pass

    except Exception as e:
        logger.error(f"Error handling message: {e}")
        await update.message.reply_text(f"⚠️ Error: {str(e)}")

def main():
    print("=" * 60)
    print("Starting JARVIS Voice Agent (@PradeepLocalBot)...")
    print("Speech Recognition + JARVIS Neural Voice + Autonomous Tools")
    print("=" * 60)

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_cmd))
    app.add_handler(CommandHandler("help", start_cmd))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CommandHandler("brief", brief_cmd))
    app.add_handler(CommandHandler("voice", voice_cmd))
    app.add_handler(CommandHandler("jobs", jobs_cmd))
    app.add_handler(CommandHandler("remember", remember_cmd))
    app.add_handler(CommandHandler("recall", recall_cmd))
    app.add_handler(CommandHandler("clear", clear_cmd))
    app.add_handler(MessageHandler(filters.VOICE, handle_voice_message))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_message))

    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
