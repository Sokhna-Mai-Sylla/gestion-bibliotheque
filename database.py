import json
import os


# Gère la sauvegarde et le chargement des données dans un fichier JSON
class Database:
    def __init__(self, fichier=None):
        # Par défaut, le fichier donnees.json est placé à côté du code
        if fichier is None:
            dossier = os.path.dirname(os.path.abspath(__file__))
            fichier = os.path.join(dossier, "donnees.json")
        self.fichier = fichier

    # Lit le fichier et retourne les données (livres, adhérents, emprunts)
    def lire(self):
        vide = {"livres": [], "adherents": [], "emprunts": []}
        # Premier lancement : le fichier n'existe pas encore
        if not os.path.exists(self.fichier):
            return vide
        try:
            with open(self.fichier, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            # Fichier illisible ou abîmé : on repart avec des données vides
            return vide

    # Écrit toutes les données dans le fichier JSON
    def ecrire(self, data):
        with open(self.fichier, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)