import os
import sys
import threading
import customtkinter as ctk
from tkinter import messagebox
from PIL import Image
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.groq_client import GroqClient
from utils.audio_recorder import AudioRecorder
from utils.speech_to_text import SpeechToText
from utils.text_to_speech import TextToSpeech
from utils.memory import ConversationMemory

from features import terminal, local_command, screenshot

from config import AUDIO_CONFIG, TTS_CONFIG


USER_NAME = "Sariaka"

ctk.set_appearance_mode("dark")


class AssistantGUI:
    def __init__(self, api_key):
        self.api_key = api_key
        self.tts = TextToSpeech(TTS_CONFIG)
        self.stt = SpeechToText({"model_path": "models/vosk-model-small-fr-0.22"})
        self.llm = GroqClient(api_key)
        self.audio_recorder = AudioRecorder(AUDIO_CONFIG)
        self.is_recording = False

        self.memory = ConversationMemory()
        self.memory.new_conversation()
    
        self.root = ctk.CTk()
        self.root.title("Voxa")
        self.root.geometry("650*800")
        self.root.minsize(550, 620)
        self.root.configure(fg_color="#0C0D26")
        self.root.resizable(True, True)


    
        self.setup_ui()
        self.add_message("Voxa", f"Bonjour ! Je suis votre assistant vocal. Comment puis-je vous aider ?")

    


    def setup_ui(self):
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=1)

        
    
        """EN-TÊTE"""
        header = ctk.CTkFrame(self.root, fg_color="transparent", corner_radius=0)
        header.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        # Titre
        titleframe = ctk.CTkFrame(header, fg_color="transparent", corner_radius=0)
        titleframe.grid(row=0, column=0)

        t_img_tk = ctk.CTkImage(Image.open("assets/audio2.png").convert("RGBA"), size=(28, 28))
        lb_img = ctk.CTkLabel(titleframe, image=t_img_tk, text="", fg_color="#190CF1", width=40, height=40, corner_radius=8)
        lb_img.image = t_img_tk
        lb_img.grid(row=0, column=0)
    
        title = ctk.CTkLabel(titleframe, text=" Voxa", font=("Inter", 25, "bold"), fg_color="transparent", text_color="white")
        title.grid(row=0, column=1)

        # Historique
        self.history_btn = ctk.CTkButton(
            header,
            text="Historique",
            font=("Inter", 14),
            command=self.show_history,
            fg_color="#12143B",
            hover_color="#1c1f5e",
            text_color="white",
            border_width=0,
            corner_radius=0,
            height=34
        )
        self.history_btn.grid(row=0, column=4, padx=1)





        """ZONE DE CONVERSATION"""
        # Zone scrollable (remplace canvas + scrollbar + frame)
        self.scrollable_frame = ctk.CTkScrollableFrame(
            self.root,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color="#190d8b",
            scrollbar_button_hover_color="#7466ec"
        )
        self.scrollable_frame.grid(row=1, column=0, sticky="nsew", padx=16)


    
        """CONTROLES"""
        control_frame = ctk.CTkFrame(self.root, fg_color="transparent", corner_radius=0)
        control_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        control_frame.grid_columnconfigure((0, 1, 2), weight=1)
    
        
        # Bouton Parler
        icon_tk = ctk.CTkImage(Image.open("assets/microphone2.png").convert("RGBA"), size=(25, 25))
        self.record_btn = ctk.CTkButton(
            control_frame,
            image=icon_tk,
            compound="left",
            text="Parler",
            font=("FreeSans", 17),
            command=self.toggle_recording,
            fg_color="#190CF1",
            hover_color="#5243f1",
            text_color="white",
            border_width=0,
            corner_radius=13,
            height=45
        )
        self.record_btn.image = icon_tk
        self.record_btn.grid(row=0, column=1, padx=5)


        # Statut
        status_icon_tk = ctk.CTkImage(Image.open("assets/check.png").convert("RGBA"), size=(20, 20))
        self.status_label = ctk.CTkLabel(control_frame, image=status_icon_tk, compound="left", text="Prêt", font=("FreeSans", 15), fg_color="#0C0D26", text_color="white", anchor="center")
        self.status_label.image = status_icon_tk
        self.status_label.grid(row=0, column=2, padx=5, sticky="e")

    
        """# Zone de saisie
        self.text_entry = tk.Entry(control_frame, font=("FreeSans", 13), bg="#f5f5f5", fg="#333", relief="flat", bd=2)
        self.text_entry.grid(row=0, column=1, padx=10, sticky="ew")
        self.text_entry.bind("<Return>", self.send_text)
    
        # Bouton Envoyer
        self.send_btn = Button(
            control_frame,
            text="Envoyer",
            font=("FreeSans", 12, "bold"),
            command=self.send_text,
            bg="#190CF1",
            fg="white",
            bd=0,
            relief="flat",
            padx=15,
            pady=8
        )
        self.send_btn.grid(row=0, column=2, padx=5)"""
    
        


        """PIED DE PAGE"""
        info = ctk.CTkLabel(self.root, text="Réponses vocalisées • Dites 'au revoir' pour quitter", font=("Inter", 10), fg_color="#0C0D26", text_color="#c3c4db")
        info.grid(row=3, column=0, pady=5)



    def add_message(self, sender, message, save=True):
        robot_icon_tk = ctk.CTkImage(Image.open("assets/agents.png").convert("RGBA"), size=(15, 15))
        user_icon_tk = ctk.CTkImage(Image.open("assets/user.png").convert("RGBA"), size=(15, 15))

        """Ajoute une bulle de message"""
        if sender == USER_NAME:
            bg_color = "#190CF1"
            fg_color = "white"
            side = "right"
            name = "Vous"
            sender_icon = user_icon_tk
        else:
            bg_color = "#16172C"
            fg_color = "white"
            side = "left"
            name = "Voxa"
            sender_icon = robot_icon_tk

        # Conteneur de la bulle
        msg_container = ctk.CTkFrame(self.scrollable_frame, fg_color="#0C0D26", corner_radius=0)
        msg_container.pack(fill="x", padx=7, pady=10)

        # Bulle
        bulle = ctk.CTkFrame(msg_container, fg_color=bg_color, corner_radius=12)
        bulle.pack(side=side, pady=10)


        """sender_frame = tk.Frame(bulle, bg=bg_color)
        sender_frame.pack(fill="x", anchor="w")
        # Nom
        label_nom = tk.Label(
            sender_frame,
            text=f" {name}",
            anchor="s",
            font=("Inter", 12, "bold"),
            bg=bg_color,
            fg=fg_color,
            image=sender_icon,
            compound="left"
        )
        label_nom.image = sender_icon
        label_nom.grid(row=0, column=0, sticky="s", padx=8)"""

        

        # Message
        label_msg = ctk.CTkLabel(
            bulle,
            text=message,
            font=("Inter", 13),
            fg_color="transparent",
            text_color=fg_color,
            wraplength=500,
            justify="left"
        )
        label_msg.pack(anchor="w", padx=12, pady=(5, 2))


        # Heure
        timestamp = datetime.now().strftime("%H:%M")
        label_hr = ctk.CTkLabel(bulle, text=f"{timestamp}", anchor="s", font=("Inter", 10, "bold"), fg_color="transparent", text_color="#9B9B9B", height=0)
        if sender == USER_NAME:
            label_hr.pack(fill="x", padx=12, pady=(0, 10), side="right")
        else:
            label_hr.pack(fill="x", padx=12, pady=(0, 10), side="left")
        
        
        if save:
            if sender == USER_NAME:
                self.memory.add_message("user", message)
            else:
                self.memory.add_message("assistant", message)




    def show_history(self):
        """Affiche la fenêtre d'historique"""
        history_window = ctk.CTkToplevel(self.root)
        history_window.title("Historique des conversations")
        history_window.geometry("500x600")
        history_window.configure(fg_color="#3226a0")
        history_window.after(100, history_window.lift)
        
        # Titre
        ctk.CTkLabel(
            history_window,
            text="📜 Historique",
            font=("Arial", 18, "bold"),
            fg_color="#3226a0",
            text_color="white"
        ).pack(pady=10)
        
        # Bouton nouvelle conversation
        ctk.CTkButton(
            history_window,
            text="+ Nouvelle conversation",
            font=("Arial", 12),
            command=lambda: [self.new_conversation(), history_window.destroy()],
            fg_color="#7466ec",
            hover_color="#8a7ff0",
            text_color="white",
            border_width=0,
            corner_radius=0,
            height=36
        ).pack(pady=10)
        
        # Liste des conversations (scrollable)
        scrollable = ctk.CTkScrollableFrame(history_window, fg_color="#3226a0", corner_radius=0)
        scrollable.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Afficher chaque conversation
        conversations = self.memory.list_conversations()
        
        if not conversations:
            ctk.CTkLabel(scrollable, text="Aucune conversation", font=("Arial", 11), fg_color="#3226a0", text_color="#aaaaaa").pack(pady=20)
            return
        
        for conv in conversations:
            btn = ctk.CTkButton(
                scrollable,
                text=f"{conv['titre']}\n({conv['nb_messages']} messages)",
                font=("Arial", 10),
                command=lambda c=conv["id"]: self.load_conversation(c, history_window),
                fg_color="#7466ec",
                hover_color="#8a7ff0",
                text_color="white",
                border_width=0,
                corner_radius=0,
                anchor="w"
            )
            btn.pack(fill="x", pady=3, padx=5)

    def new_conversation(self):
        """Démarre une nouvelle conversation"""
        self.memory.new_conversation()
        
        # Effacer la zone de conversation
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        self.add_message("Voxa", f"Bonjour ! Comment puis-je vous aider ?", save=False)

    def load_conversation(self, conversation_id, window):
        """Charge une conversation existante"""
        if self.memory.load(conversation_id):
            # Effacer la zone
            for widget in self.scrollable_frame.winfo_children():
                widget.destroy()
            
            # Réafficher les messages
            for msg in self.memory.current_messages:
                sender = USER_NAME if msg["role"] == "user" else "Voxa"
                self.add_message(sender, msg["content"], save=False)
            
            window.destroy()




    def send_text(self, event=None):
        text = self.text_entry.get().strip()
        if not text:
            return
        self.text_entry.delete(0, "end")
        self.add_message(USER_NAME, text)
        self.process_command(text)



    def process_command(self, text):
        # Quitter
        if "au revoir" in text.lower():
            self.add_message("Voxa", f"Au revoir {USER_NAME} !")
            self.tts.speak(f"Au revoir {USER_NAME}")
            self.root.after(1000, self.root.quit)
            return
        
        response = local_command.process_local_command(text)
        if response:
            self.add_message("Voxa", response)
            self.tts.speak(response)
            return

        response = terminal.process_terminal_command(text)
        if response:
            self.add_message("Voxa", response)
            self.tts.speak(response)
            return
        
        response = screenshot.process_screenshot_command(text)
        if response:
            self.add_message("Voxa", response)
            self.tts.speak(response)
            return

        # IA (Groq)
        self.status_label.configure(text="Réflexion...")
        threading.Thread(target=self.query_groq, args=(text,), daemon=True).start()



    """Groq - Thread"""
    def query_groq(self, prompt):
        threading.Thread(target=self._groq_worker, args=(prompt,), daemon=True).start()

    def _groq_worker(self, prompt):
        context = self.memory.get_context(max_messages=6)

        history = ""
        for msg in context:
            role = "Utilisateur" if msg["role"] == "user" else "Assistant"
            history += f"{role}: {msg['content']}\n"

        full_prompt = f"{history}\nUtilisateur: {prompt}\nAssistant:"

        response = self.llm.generate(full_prompt)
        print(f"Réponse brute: {response[:200]}")
        self.root.after(0, lambda: self.display_response(response))

    def display_response(self, response):
        if response and not response.startswith("Erreur"):
            self.add_message("Voxa", response)
            self.tts.speak(response)
        else:
            self.add_message("Voxa", f"Désolé, {response}")
        self.status_label.configure(text="Prêt")



    """ENREGISTREMENT VOCAL"""
    def toggle_recording(self):
        if self.is_recording:
            return
        self.is_recording = True
        self.record_btn.configure(text="Enregistrement...", fg_color="#c1121f")
        self.status_label.configure(text="Parlez...")
        threading.Thread(target=self.record_and_process, daemon=True).start()


    def record_and_process(self):
        audio_file, rate = self.audio_recorder.record_with_silence_detection()
        self.root.after(0, lambda: self.status_label.configure(text="Transcription..."))
        if audio_file:
            text = self.stt.transcribe(audio_file)
            if text:
                self.root.after(0, lambda: self.add_message(USER_NAME, text))
                self.root.after(0, lambda: self.process_command(text))
            else:
                self.root.after(0, lambda: self.add_message("Voxa", "Je n'ai pas compris."))
        else:
            self.root.after(0, lambda: self.add_message("Voxa", "Erreur microphone."))

        self.root.after(0, lambda: self.record_btn.configure(text="Parler", fg_color="#200bda"))
        self.root.after(0, lambda: self.status_label.configure(text="Prêt"))
        self.is_recording = False



    def run(self):
        self.root.mainloop()


    def on_closing(self):
        if messagebox.askokcancel("Quitter", "Voulez-vous vraiment quitter ?"):
            self.audio_recorder.cleanup()
            self.stt.unload_model()
            self.root.quit()
            self.root.destroy()
