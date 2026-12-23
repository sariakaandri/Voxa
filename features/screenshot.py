import os
import subprocess
import platform
from datetime import datetime

SYSTEM = platform.system()
CAPTURES_DIR = "screenshots"


def take_screenshot():
    os.makedirs(CAPTURES_DIR, exist_ok=True)
    filename = f"{CAPTURES_DIR}/screen_voxa_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"

    try:
        if SYSTEM == "Linux":
            result = subprocess.run(["scrot", filename], capture_output=True, text=True)
            if result.returncode != 0:
                subprocess.run(["screencapture", filename], check=True)

            return filename
        
    except Exception as e:
        return f"Erreur : {str(e)}"


def process_screenshot_command(text):
    if "capture" in text.lower() or "screenshot" in text.lower():
        result = take_screenshot()
        if result.startswith("Erreur"):
            return result
        return f"Capture d'écran enregistrée"

    return None