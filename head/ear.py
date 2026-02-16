import os
import speech_recognition as sr
from mtranslate import translate
from colorama import Fore, init

from brain import process_command   # 🔥 CONNECT TO BRAIN

init(autoreset=True)


def trans_kannada_to_english(text):
    return translate(text, "en")


def listen_forever():
    r = sr.Recognizer()
    r.dynamic_energy_threshold = True
    r.pause_threshold = 0.8

    with sr.Microphone() as source:
        print(Fore.YELLOW + "🎧 Microphone ready")

        while True:
            print(Fore.LIGHTBLUE_EX + "🎤 Say something...")
            audio = r.listen(source)

            print(Fore.GREEN + "🧠 Recognizing...")
            try:
                text = r.recognize_google(audio, language="en-IN").lower()
                translated = trans_kannada_to_english(text)

                os.system("cls" if os.name == "nt" else "clear")
                print(Fore.BLUE + "Mr Likhith: " + translated)

                # 🔥 SEND TO BRAIN
                process_command(translated)

            except sr.UnknownValueError:
                print(Fore.RED + "❌ Heard sound but couldn't understand")

            except KeyboardInterrupt:
                print(Fore.YELLOW + "\n👋 Stopped")
                break


if __name__ == "__main__":
    listen_forever()
