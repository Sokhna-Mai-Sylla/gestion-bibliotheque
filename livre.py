# Représente un livre du catalogue, avec ses exemplaires
class Livre:
    def __init__(self, isbn, titre, auteur, editeur, annee, categorie, quantite):
        self.isbn = isbn
        self.titre = titre
        self.auteur = auteur
        self.editeur = editeur
        self.annee = annee
        self.categorie = categorie
        self.quantite = quantite
        # Au départ, tous les exemplaires sont disponibles
        self.disponibles = quantite

    # Retourne True s'il reste au moins un exemplaire à emprunter
    def est_disponible(self):
        return self.disponibles > 0

    # Convertit le livre en dictionnaire pour le sauvegarder
    def en_dict(self):
        return {
            "isbn": self.isbn,
            "titre": self.titre,
            "auteur": self.auteur,
            "editeur": self.editeur,
            "annee": self.annee,
            "categorie": self.categorie,
            "quantite": self.quantite,
            "disponibles": self.disponibles,
        }

    # Recrée un livre à partir d'un dictionnaire lu dans le fichier
    @staticmethod
    def depuis_dict(d):
        livre = Livre(d["isbn"], d["titre"], d["auteur"], d["editeur"],
                      d["annee"], d["categorie"], d["quantite"])
        livre.disponibles = d["disponibles"]
        return livre

    def __str__(self):
        return f"{self.isbn} | {self.titre} - {self.auteur}"