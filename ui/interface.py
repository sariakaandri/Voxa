import os
import sys
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox, Frame, Label, Button, Entry, Canvas
from PIL import Image, ImageTk, ImageOps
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
    
        self.root = tk.Tk()
        self.root.title("Voxa")
        self.root.geometry("500x600")
        self.root.configure(bg="#0C0D26")
        self.root.resizable(True, True)
    
        self.setup_ui()
        self.add_message("Voxa", f"Bonjour ! Je suis votre assistant vocal. Comment puis-je vous aider ?")



    #resize canvas
    def resize_scrollable_frame(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)



    def setup_ui(self):
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=1)
    
        """EN-TÊTE"""
        header = tk.Frame(self.root, bg="#0C0D26")
        header.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        header.grid_columnconfigure(1, weight=1)

        # Titre
        titleframe = tk.Frame(header, bg="#0C0D26")
        titleframe.grid(row=0, column=0)

        titleimage= Image.open("assets/audio2.png").resize((28, 28)).convert("RGBA")
        t_img_tk= ImageTk.PhotoImage(titleimage)
        lb_img= tk.Label(titleframe, image=t_img_tk, bg="#190CF1", width=40, height=40)
        lb_img.image= t_img_tk
        lb_img.grid(row=0, column=0)
    
        title = tk.Label(titleframe, text=" Voxa", font=("Inter", 20, "bold"), bg="#0C0D26", fg="white")
        title.grid(row=0, column=1)

        # Historique
        self.history_btn = tk.Button(
            header,
            text="Historique",
            font=("Inter", 11),
            command=self.show_history,
            bg="#12143B",
            fg="white",
            bd=0,
            relief="flat",
            highlightthickness=0,
            padx=10,
            pady=5
        )
        self.history_btn.grid(row=0, column=4, padx=5)
    




        """ZONE DE CONVERSATION"""
        # conteneur
        self.conversation_frame = tk.Frame(self.root, bg="#0C0D26")
        self.conversation_frame.grid(row=1, column=0, sticky="nsew")
        self.conversation_frame.grid_rowconfigure(0, weight=1)
        self.conversation_frame.grid_columnconfigure(0, weight=1)

        # conteneur du frame scrollable
        self.canvas = tk.Canvas(self.conversation_frame, bg="#0C0D26", highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", self.resize_scrollable_frame)

        # scrollbar
        scrollbar = tk.Scrollbar(self.conversation_frame, orient="vertical", command=self.canvas.yview, bg="#3226a0", activebackground="#7466ec")
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.canvas.configure(yscrollcommand=scrollbar.set)

        # frame scrollable
        self.scrollable_frame = tk.Frame(self.canvas, bg="#0C0D26", padx=10, pady=10)
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")


    
        """CONTROLES"""
        control_frame = tk.Frame(self.root, bg="#0C0D26")
        control_frame.grid(row=2, column=0, padx=20, pady=10, sticky="ew")
        control_frame.grid_columnconfigure((0, 1, 2), weight=1)
    
        
        # Bouton Parler
        speak_icon= Image.open("assets/microphone2.png").resize((25, 25)).convert("RGBA")
        icon_tk= ImageTk.PhotoImage(speak_icon)
        self.record_btn = tk.Button(
            control_frame,
            image=icon_tk,
            compound="left",
            text="Parler",
            font=("FreeSans", 15),
            command=self.toggle_recording,
            bg="#190CF1",
            fg="white",
            bd=0,
            relief="flat",
            highlightthickness=0,
            pady=10,
            activebackground="#5243f1",
            activeforeground="#ffffff"
        )
        self.record_btn.image= icon_tk
        self.record_btn.grid(row=0, column=1, padx=5)


        # Statut
        status_icon= Image.open("assets/check.png").resize((20, 20)).convert("RGBA")
        status_icon_tk= ImageTk.PhotoImage(status_icon)
        self.status_label = tk.Label(control_frame, image=status_icon_tk, compound="left", text="Prêt", font=("FreeSans", 11), bg="#0C0D26", fg="white", anchor="center")
        self.status_label.image= status_icon_tk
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
        info = tk.Label(self.root, text="Réponses vocalisées • Dites 'au revoir' pour quitter", font=("FreeSans", 8), bg="#0C0D26", fg="#a7aafd")
        info.grid(row=3, column=0, pady=5)



    def add_message(self, sender, message, save=True):
        robot_icon= Image.open("assets/agents.png").resize((15, 15)).convert("RGBA")
        robot_icon_tk= ImageTk.PhotoImage(robot_icon)
        user_icon= Image.open("assets/user.png").resize((15, 15)).convert("RGBA")
        user_icon_tk= ImageTk.PhotoImage(user_icon)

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
        msg_container= tk.Frame(self.scrollable_frame, bg="#0C0D26", padx=7, pady=10)
        msg_container.pack(fill="x")

        # Bulle
        bulle = tk.Frame(msg_container, bg=bg_color, bd=0, relief="flat", pady=5, padx=0)
        bulle.pack(side=side)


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
        label_msg = Label(
            bulle,
            text=message,
            font=("FreeSans", 11),
            bg=bg_color,
            fg=fg_color,
            wraplength=300,
            justify="left"
        )
        label_msg.pack(anchor="w", padx=8, pady=(5, 2))


        # Heure
        timestamp = datetime.now().strftime("%H:%M")
        label_hr = tk.Label(bulle, text=f"{timestamp}", anchor="s", font=("Inter", 8, "bold"), bg=bg_color, fg="#9B9B9B")
        if sender == USER_NAME:
            label_hr.pack(fill="x", padx=8, side="right")
        else:
            label_hr.pack(fill="x", padx=8, side="left")
        
        
        if save:
            if sender == USER_NAME:
                self.memory.add_message("user", message)
            else:
                self.memory.add_message("assistant", message)




    def show_history(self):
        """Affiche la fenêtre d'historique"""
        history_window = tk.Toplevel(self.root)
        history_window.title("Historique des conversations")
        history_window.geometry("500x600")
        history_window.configure(bg="#0C0D26")
        
        # Titre
        tk.Label(
            history_window,
            text="Historique",
            font=("Arial", 18, "bold"),
            bg="#0C0D26",
            fg="white"
        ).pack(pady=10)
        
        # Bouton nouvelle conversation
        tk.Button(
            history_window,
            text="+ Nouvelle conversation",
            font=("Arial", 12),
            command=lambda: [self.new_conversation(), history_window.destroy()],
            bg="#190CF1",
            fg="white",
            bd=0,
            padx=15,
            pady=8
        ).pack(pady=10)
        
        # Liste des conversations (scrollable)
        frame = tk.Frame(history_window, bg="#0C0D26")
        frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        canvas = tk.Canvas(frame, bg="#0C0D26", highlightthickness=0)
        scrollbar = tk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable = tk.Frame(canvas, bg="#0C0D26")
        
        scrollable.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # conversations
        conversations = self.memory.list_conversations()
        
        if not conversations:
            tk.Label(scrollable, text="Aucune conversation", font=("Arial", 11), bg="#0C0D26", fg="#aaaaaa").pack(pady=20)
            return
        
        for conv in conversations:
            btn = tk.Button(
                scrollable,
                text=f"{conv['titre']}\n({conv['nb_messages']} message(s))",
                font=("Arial", 10),
                command=lambda c=conv["id"]: self.load_conversation(c, history_window),
                bg="#13143B",
                fg="white",
                bd=0,
                relief="flat",
                highlightthickness=0,
                padx=10,
                pady=8,
                anchor="w",
                justify="left"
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
        self.record_btn.config(text="Enregistrement...", bg="#c1121f")
        self.status_label.config(text="Parlez...")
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

        self.root.after(0, lambda: self.record_btn.config(text="Parler", bg="#200bda"))
        self.root.after(0, lambda: self.status_label.config(text="Prêt"))
        self.is_recording = False



    def run(self):
        self.root.mainloop()


    def on_closing(self):
        if messagebox.askokcancel("Quitter", "Voulez-vous vraiment quitter ?"):
            self.audio_recorder.cleanup()
            self.stt.unload_model()
            self.root.quit()
            self.root.destroy()