# Représente une personne inscrite à la bibliothèque
class Adherent:
    def __init__(self, id_adherent, nom, prenom, contact):
        self.id_adherent = id_adherent
        self.nom = nom
        self.prenom = prenom
        self.contact = contact

    # Convertit l'adhérent en dictionnaire pour le sauvegarder
    def en_dict(self):
        return {
            "id_adherent": self.id_adherent,
            "nom": self.nom,
            "prenom": self.prenom,
            "contact": self.contact,
        }

    # Recrée un adhérent à partir d'un dictionnaire lu dans le fichier
    @staticmethod
    def depuis_dict(d):
        return Adherent(d["id_adherent"], d["nom"], d["prenom"], d["contact"])

    def __str__(self):
        return f"{self.id_adherent} | {self.prenom} {self.nom}"