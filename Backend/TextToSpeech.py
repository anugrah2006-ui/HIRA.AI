import os
import random
import asyncio
import edge_tts
import pygame
from dotenv import dotenv_values

# ===================== ENV =====================

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(SCRIPT_DIR, "..", ".env")
ENV = dotenv_values(ENV_PATH)

ASSISTANT_VOICE = ENV.get("ASSISTANT_VOICE", "en-GB-SoniaNeural")
DATA_DIR = os.path.join(SCRIPT_DIR, "Data")
SPEECH_FILE = os.path.join(DATA_DIR, "speech.mp3")

os.makedirs(DATA_DIR, exist_ok=True)

# ===================== ASYNC EDGE TTS =====================

async def _generate_speech(text: str):
    communicate = edge_tts.Communicate(text, ASSISTANT_VOICE)
    await communicate.save(SPEECH_FILE)


def generate_speech(text: str):
    # 🔑 Release Windows file lock BEFORE regenerating
    try:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
    except Exception:
        pass

    try:
        asyncio.run(_generate_speech(text))
    except RuntimeError:
        loop = asyncio.get_event_loop()
        loop.run_until_complete(_generate_speech(text))

# ===================== PLAY AUDIO =====================

def TTS(text: str, stop_callback=lambda *_: False):
    try:
        generate_speech(text)

        if not pygame.mixer.get_init():
            pygame.mixer.init()

        pygame.mixer.music.load(SPEECH_FILE)
        pygame.mixer.music.play()

        clock = pygame.time.Clock()
        while pygame.mixer.music.get_busy():
            if stop_callback():
                pygame.mixer.music.stop()
                break
            clock.tick(15)

    except Exception as e:
        print(f"[TTS ERROR] {e}")

    finally:
        try:
            stop_callback(False)
        except Exception:
            pass

# ===================== SMART SPEAK =====================

def speak_text(text: str, stop_callback=lambda *_: False):
    text = str(text).strip()
    sentences = text.split(".")

    overflow_responses = [
        "The rest of the result has been printed to the chat screen, kindly check it out sir.",
        "The rest of the text is now on the chat screen, sir, please check it.",
        "You can see the rest of the text on the chat screen, sir.",
        "The remaining part of the text is now on the chat screen, sir.",
        "Sir, you'll find more text on the chat screen for you to see."
    ]

    if len(sentences) > 4 and len(text) > 100:
        short_text = (
            ".".join(sentences[:2]).strip()
            + ". "
            + random.choice(overflow_responses)
        )
        TTS(short_text, stop_callback)
    else:
        TTS(text, stop_callback)

# ===================== TEST =====================

if __name__ == "__main__":
    while True:
        try:
            user_input = input("Enter the Text: ").strip()
            if user_input.lower() in ("exit", "quit"):
                break
            speak_text(user_input)
        except KeyboardInterrupt:
            break
