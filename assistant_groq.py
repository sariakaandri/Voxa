#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
from ui.interface import AssistantGUI

#  CONFIGURATION 
USER_NAME = "Sariaka"





#  MAIN 
def main():
    print("=" * 50)
    print("** Voxa - Assistant Vocal **")
    print("=" * 50)
    api_key = input("Clé API Groq: ").strip()
    if not api_key:
        print("Obtenez une clé sur https://console.groq.com/keys")
        sys.exit(1)
    app = AssistantGUI(api_key)
    app.run()

if __name__ == "__main__":
    main()