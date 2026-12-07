from datetime import date, timedelta


# Représente un emprunt : il associe un livre et un adhérent
class Emprunt:
    # Durée normale d'un emprunt, en jours
    DUREE = 14
    # Pénalité en FCFA pour chaque jour de retard
    PENALITE_PAR_JOUR = 100

    def __init__(self, livre, adherent, date_emprunt=None, date_retour_prevue=None, date_retour=None):
        # Association : un emprunt contient un objet Livre et un objet Adherent
        self.livre = livre
        self.adherent = adherent
        # Sans date donnée, on prend la date du jour
        self.date_emprunt = date_emprunt or date.today()
        self.date_retour_prevue = date_retour_prevue or self.date_emprunt + timedelta(days=Emprunt.DUREE)
        self.date_retour = date_retour

    # Retourne True si le livre a déjà été rendu
    def est_rendu(self):
        return self.date_retour is not None

    # Enregistre le retour du livre à la date du jour
    def enregistrer_retour(self):
        self.date_retour = date.today()

    # Calcule le nombre de jours de retard (0 s'il n'y en a pas)
    def jours_retard(self):
        fin = self.date_retour or date.today()
        return max(0, (fin - self.date_retour_prevue).days)

    # Retourne True si l'emprunt a du retard
    def est_en_retard(self):
        return self.jours_retard() > 0

    # Calcule la pénalité : jours de retard multipliés par 100 FCFA
    def penalite(self):
        return self.jours_retard() * Emprunt.PENALITE_PAR_JOUR

    # Convertit l'emprunt en dictionnaire (dates en texte) pour le sauvegarder
    def en_dict(self):
        retour = self.date_retour.isoformat() if self.date_retour else None
        return {
            "isbn": self.livre.isbn,
            "id_adherent": self.adherent.id_adherent,
            "date_emprunt": self.date_emprunt.isoformat(),
            "date_retour_prevue": self.date_retour_prevue.isoformat(),
            "date_retour": retour,
        }

    # Recrée un emprunt à partir d'un dictionnaire et des objets liés
    @staticmethod
    def depuis_dict(d, livre, adherent):
        retour = date.fromisoformat(d["date_retour"]) if d["date_retour"] else None
        return Emprunt(livre, adherent,
                       date.fromisoformat(d["date_emprunt"]),
                       date.fromisoformat(d["date_retour_prevue"]),
                       retour)