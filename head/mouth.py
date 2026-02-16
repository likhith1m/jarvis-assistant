import asyncio
import os
import threading
import edge_tts
import pygame
import time

# =========================
# CONFIGURATION
# =========================
VOICE = "en-AU-WilliamNeural"   # Change voice if you want
OUTPUT_FILE = "jarvis_voice.mp3"

# Lock to prevent overlapping speech
speech_lock = threading.Lock()


# =========================
# INTERNAL FUNCTIONS
# =========================

async def _generate_tts(text: str):
    """
    Generates TTS audio file asynchronously using edge_tts
    """
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(OUTPUT_FILE)


def _play_audio():
    """
    Plays the generated audio file using pygame
    """
    pygame.mixer.init()
    pygame.mixer.music.load(OUTPUT_FILE)
    pygame.mixer.music.play()

    while pygame.mixer.music.get_busy():
        time.sleep(0.1)

    pygame.mixer.music.stop()
    pygame.mixer.quit()


def _cleanup():
    """
    Safely removes audio file
    """
    try:
        if os.path.exists(OUTPUT_FILE):
            os.remove(OUTPUT_FILE)
    except Exception as e:
        print("Cleanup error:", e)


# =========================
# PUBLIC FUNCTION
# =========================

def speak(text: str):
    """
    Main function to speak text aloud.
    Thread-safe, async-safe, production-ready.
    """
    if not text or not isinstance(text, str):
        return

    def runner():
        with speech_lock:
            try:
                asyncio.run(_generate_tts(text))
                _play_audio()
            except Exception as e:
                print("TTS Error:", e)
            finally:
                _cleanup()

    t = threading.Thread(target=runner, daemon=True)
    t.start()
