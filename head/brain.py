import datetime
import re
import os
import webbrowser
import json
from collections import deque

from mouth import speak
import actions


# =====================================================
# MEMORY SYSTEM
# =====================================================

class ConversationMemory:
    def __init__(self, max_turns=20):
        self.short_term = deque(maxlen=max_turns)
        self.long_term = {}

    def add_turn(self, text, intent, emotion):
        self.short_term.append({
            "text": text,
            "intent": intent,
            "emotion": emotion,
            "time": datetime.datetime.now()
        })

    def remember_fact(self, key, value):
        self.long_term[key] = value


# =====================================================
# EMOTION ANALYSIS
# =====================================================

class EmotionAnalyzer:
    def analyze(self, text):
        if any(w in text for w in ["angry", "frustrated", "not working"]):
            return "frustrated"
        return "neutral"


# =====================================================
# INTENT CLASSIFIER
# =====================================================

class IntentClassifier:
    def classify(self, text):
        if "time" in text:
            return "time"

        if any(w in text for w in ["when is", "what is", "do i have"]):
            return "recall_memory"

        if "youtube" in text:
            return "open_youtube"

        if "chrome" in text:
            return "open_chrome"

        if "whatsapp" in text:
            return "open_whatsapp"

        if "scroll down" in text:
            return "scroll_down"

        if "scroll up" in text:
            return "scroll_up"

        if "click" in text:
            return "click"

        if any(w in text for w in ["exit", "quit", "bye"]):
            return "exit"

        return "unknown"


# =====================================================
# CORE JARVIS BRAIN
# =====================================================

class JarvisBrain:
    def __init__(self):
        self.memory = ConversationMemory()
        self.emotion = EmotionAnalyzer()
        self.intent_classifier = IntentClassifier()

        self.wake_word = "jarvis"
        self.awake = False

        self.memory_file = "memory.json"
        self.load_memory()

    # ---------------- MEMORY FILE ----------------

    def load_memory(self):
        try:
            with open(self.memory_file, "r") as f:
                data = json.load(f)
                self.user_name = data.get("user_name", "Mr Likhith")
                self.memory.long_term = data.get("facts", {})
        except:
            self.user_name = "Mr Likhith"
            self.memory.long_term = {}

    def save_memory(self):
        with open(self.memory_file, "w") as f:
            json.dump({
                "user_name": self.user_name,
                "facts": self.memory.long_term
            }, f, indent=4)

    # ---------------- NATURAL MEMORY ----------------

    def detect_natural_memory(self, text):
        patterns = [
            r"my (.+) is (.+)",
            r"i have (.+)",
            r"i like (.+)",
            r"my (.+) tomorrow",
            r"my (.+) next week"
        ]

        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                key = match.group(1)
                value = match.group(0)
                self.memory.remember_fact(key, value)
                self.save_memory()
                speak("Okay, I will remember that.")
                return True

        return False

    # ---------------- MAIN PROCESS ----------------

    def process(self, text: str):
        if not text:
            return

        text = text.lower().strip()

        # 💤 asleep → only wake command
        if not self.awake:
            if self.wake_word in text or "wake up" in text:
                self.awake = True
                speak(f"I'm awake, {self.user_name}.")
            return

        # 🛑 sleep command
        if any(w in text for w in ["sleep", "go to sleep", "stop listening"]):
            self.awake = False
            speak("Going to sleep.")
            return

        command = text.replace(self.wake_word, "").strip()

        emotion = self.emotion.analyze(command)
        intent = self.intent_classifier.classify(command)

        self.memory.add_turn(command, intent, emotion)

        # 🧠 natural memory detection
        if self.detect_natural_memory(command):
            return

        handler = getattr(self, f"handle_{intent}", self.handle_unknown)
        handler(command)

    # ---------------- HANDLERS ----------------

    def handle_time(self, cmd):
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The time is {now}")

    def handle_open_chrome(self, cmd):
        speak("Opening Chrome")
        os.system("start chrome")

    def handle_open_youtube(self, cmd):
        speak("Opening YouTube")
        actions.open_youtube()

    def handle_open_whatsapp(self, cmd):
        speak("Opening WhatsApp")
        webbrowser.open("https://web.whatsapp.com")

    def handle_scroll_down(self, cmd):
        speak("Scrolling down")
        actions.scroll_down()

    def handle_scroll_up(self, cmd):
        speak("Scrolling up")
        actions.scroll_up()

    def handle_click(self, cmd):
        speak("Clicking")
        actions.click()

    def handle_recall_memory(self, cmd):
        if not self.memory.long_term:
            speak("I don't remember anything yet.")
            return

        for key, value in self.memory.long_term.items():
            if key in cmd:
                speak(f"You told me that {value}.")
                return

        speak("I remember something, but not about that.")

    def handle_exit(self, cmd):
        speak(f"Goodbye {self.user_name}. Shutting down safely.")
        self.save_memory()
        os._exit(0)

    def handle_unknown(self, cmd):
        speak(f"Yes {self.user_name}, I am listening.")


# =====================================================
# GLOBAL INSTANCE FOR ear.py
# =====================================================

brain = JarvisBrain()

def process_command(text: str):
    brain.process(text)
