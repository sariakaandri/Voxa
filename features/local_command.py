import os
import platform
from datetime import datetime

def get_time():
    return f"Il est {datetime.now().strftime('%H:%M')}"


def get_date():
    return f"Nous sommes le {datetime.now().strftime('%d/%m/%Y')}"


def process_local_command(text):
    if "quelle heure" in text.lower():
        return get_time()
    if "quelle date" in text.lower():
        return get_date()

    return None