import pyautogui
import webbrowser
import time

# safety
pyautogui.FAILSAFE = True


def open_youtube():
    webbrowser.open("https://www.youtube.com")
    time.sleep(5)


def scroll_down():
    pyautogui.scroll(-600)


def scroll_up():
    pyautogui.scroll(500)


def click():
    pyautogui.click()


def type_text(text):
    pyautogui.write(text, interval=0.05)
