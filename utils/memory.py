"""Gestion de la mémoire et de l'historique des conversations"""

import os
import json
from datetime import datetime


class ConversationMemory:
    """Gère les conversations (sauvegarde, chargement, historique)"""

    def __init__(self, conversations_dir="conversations"):
        self.conversations_dir = conversations_dir
        os.makedirs(self.conversations_dir, exist_ok=True)
        
        self.current_id = None
        self.current_messages = []

    # CONVERSATIONS
    def new_conversation(self):
        """Démarre une nouvelle conversation"""
        self.current_id = datetime.now().strftime("conv_%Y%m%d_%H%M%S")
        self.current_messages = []
        return self.current_id

    def add_message(self, role, content):
        """Ajoute un message à la conversation actuelle"""
        if not self.current_id:
            self.new_conversation()
        
        self.current_messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().strftime("%H:%M:%S")
        })
        self.save()

    def save(self):
        """Sauvegarde la conversation actuelle"""
        if not self.current_id:
            return
        
        filepath = os.path.join(self.conversations_dir, f"{self.current_id}.json")
        data = {
            "id": self.current_id,
            "created": self.current_id.replace("conv_", ""),
            "messages": self.current_messages
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, conversation_id):
        """Charge une conversation existante"""
        filepath = os.path.join(self.conversations_dir, f"{conversation_id}.json")
        if not os.path.exists(filepath):
            return False
        
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.current_id = data["id"]
        self.current_messages = data["messages"]
        return True

    # HISTORIQUE
    def list_conversations(self):
        """Retourne la liste des conversations triées par date"""
        conversations = []
        if not os.path.exists(self.conversations_dir):
            return conversations
        
        for filename in os.listdir(self.conversations_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(self.conversations_dir, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    
                    # Extraire un titre
                    titre = "Nouvelle conversation"
                    for msg in data.get("messages", []):
                        if msg["role"] == "user":
                            titre = msg["content"][:50]
                            break
                    
                    conversations.append({
                        "id": data["id"],
                        "titre": titre,
                        "created": data.get("created", ""),
                        "nb_messages": len(data.get("messages", []))
                    })
                except:
                    pass
        
        # Tri par date
        conversations.sort(key=lambda x: x["id"], reverse=True)
        return conversations

    def delete_conversation(self, conversation_id):
        """Supprime une conversation"""
        filepath = os.path.join(self.conversations_dir, f"{conversation_id}.json")
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        return False

    # CONTEXTE IA
    def get_context(self, max_messages=10):
        """
        Retourne les derniers messages pour le contexte IA.
        Utile pour que l'IA se souvienne de la conversation.
        """
        return self.current_messages[-max_messages:]
