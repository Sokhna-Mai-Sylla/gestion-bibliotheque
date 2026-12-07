from livre import Livre
from adherent import Adherent
from emprunt import Emprunt
from datetime import date
from outils import cle_tri


# Contient les livres, adhérents et emprunts, et les règles de gestion
class Bibliotheque:
    def __init__(self, database):
        self.database = database
        self.livres = []
        self.adherents = []
        self.emprunts = []
        # Au démarrage, on recharge les données sauvegardées
        self.charger()

    # Lit le fichier et recrée les objets Livre, Adherent et Emprunt
    def charger(self):
        data = self.database.lire()
        self.livres = [Livre.depuis_dict(d) for d in data.get("livres", [])]
        self.adherents = [Adherent.depuis_dict(d) for d in data.get("adherents", [])]
        self.emprunts = []
        for d in data.get("emprunts", []):
            # Un emprunt est relié à son livre et à son adhérent
            livre = self.chercher_isbn(d["isbn"])
            adherent = self.chercher_adherent(d["id_adherent"])
            if livre is not None and adherent is not None:
                self.emprunts.append(Emprunt.depuis_dict(d, livre, adherent))

    # Écrit toutes les données dans le fichier
    def sauvegarder(self):
        self.database.ecrire({
            "livres": [l.en_dict() for l in self.livres],
            "adherents": [a.en_dict() for a in self.adherents],
            "emprunts": [e.en_dict() for e in self.emprunts],
        })

    # Retourne le livre qui a cet ISBN, ou None s'il n'existe pas
    def chercher_isbn(self, isbn):
        for livre in self.livres:
            if livre.isbn == isbn:
                return livre
        return None

    # Retourne l'adhérent qui a cet identifiant, ou None
    def chercher_adherent(self, id_adherent):
        for adherent in self.adherents:
            if adherent.id_adherent == id_adherent:
                return adherent
        return None

    # Ajoute un livre après avoir vérifié les données
    def ajouter_livre(self, isbn, titre, auteur, editeur, annee, categorie, quantite):
        if not isbn or not titre or not auteur:
            return False, "L'ISBN, le titre et l'auteur sont obligatoires."
        if annee <= 0:
            return False, "L'année n'est pas valide."
        if quantite < 1:
            return False, "La quantité doit être au moins 1."
        # L'ISBN identifie le livre : il ne doit pas exister deux fois
        if self.chercher_isbn(isbn) is not None:
            return False, "Cet ISBN existe déjà."
        if not categorie:
            categorie = "Non classé"
        self.livres.append(Livre(isbn, titre, auteur, editeur, annee, categorie, quantite))
        self.sauvegarder()
        return True, "Livre ajouté."

    # Modifie un livre existant (l'ISBN peut aussi être corrigé)
    def modifier_livre(self, isbn, titre, auteur, editeur, annee, categorie, quantite, nouvel_isbn=None):
        livre = self.chercher_isbn(isbn)
        if livre is None:
            return False, "Livre introuvable."
        # Sans nouvel ISBN donné, on garde l'ancien
        if nouvel_isbn is None:
            nouvel_isbn = isbn
        if not nouvel_isbn or not titre or not auteur:
            return False, "L'ISBN, le titre et l'auteur sont obligatoires."
        # Le nouvel ISBN ne doit pas déjà appartenir à un autre livre
        if nouvel_isbn != isbn and self.chercher_isbn(nouvel_isbn) is not None:
            return False, "Cet ISBN existe déjà."
        if annee <= 0:
            return False, "L'année n'est pas valide."
        if quantite < 1:
            return False, "La quantité doit être au moins 1."
        # Écart entre la nouvelle et l'ancienne quantité
        ecart = quantite - livre.quantite
        # On ne peut pas descendre sous le nombre d'exemplaires déjà empruntés
        if livre.disponibles + ecart < 0:
            return False, "Quantité trop faible : des exemplaires sont empruntés."
        if not categorie:
            categorie = "Non classé"
        livre.isbn = nouvel_isbn
        livre.titre = titre
        livre.auteur = auteur
        livre.editeur = editeur
        livre.annee = annee
        livre.categorie = categorie
        livre.quantite = quantite
        livre.disponibles += ecart
        self.sauvegarder()
        return True, "Livre modifié."

    # Supprime un livre, sauf si des exemplaires sont encore empruntés
    def supprimer_livre(self, isbn):
        livre = self.chercher_isbn(isbn)
        if livre is None:
            return False, "Livre introuvable."
        if livre.disponibles < livre.quantite:
            return False, "Des exemplaires de ce livre sont encore empruntés."
        self.livres.remove(livre)
        # On retire aussi l'historique des emprunts de ce livre
        self.emprunts = [e for e in self.emprunts if e.livre.isbn != isbn]
        self.sauvegarder()
        return True, "Livre supprimé."

    # Retourne les livres dont le titre, l'auteur ou l'ISBN contient le mot, triés par titre
    def rechercher(self, mot):
        mot = mot.lower()
        resultat = []
        for livre in self.livres:
            if mot in livre.titre.lower() or mot in livre.auteur.lower() or mot in livre.isbn.lower():
                resultat.append(livre)
        # Tri alphabétique sur le titre, sans tenir compte des accents ni des majuscules
        return sorted(resultat, key=lambda l: cle_tri(l.titre))

    # Retourne la liste triée des catégories, sans doublon
    def categories(self):
        liste = []
        for livre in self.livres:
            if livre.categorie not in liste:
                liste.append(livre.categorie)
        return sorted(liste, key=cle_tri)

    # Retourne les livres d'une catégorie donnée
    def livres_par_categorie(self, categorie):
        return [l for l in self.livres if l.categorie == categorie]

    # Retourne les adhérents triés par prénom puis par nom
    def adherents_tries(self):
        return sorted(self.adherents, key=lambda a: (cle_tri(a.prenom), cle_tri(a.nom)))

    # Fabrique le prochain identifiant d'adhérent (AD001, AD002...)
    def prochain_id(self):
        numeros = [int(a.id_adherent[2:]) for a in self.adherents if a.id_adherent[2:].isdigit()]
        suivant = max(numeros) + 1 if numeros else 1
        return f"AD{suivant:03d}"

    # Enregistre un nouvel adhérent avec un identifiant automatique
    def ajouter_adherent(self, nom, prenom, contact):
        if not nom or not prenom:
            return False, "Le nom et le prénom sont obligatoires."
        adherent = Adherent(self.prochain_id(), nom, prenom, contact)
        self.adherents.append(adherent)
        self.sauvegarder()
        return True, f"Adhérent enregistré avec l'identifiant {adherent.id_adherent}."

    # Enregistre un emprunt après avoir vérifié la disponibilité du livre
    def emprunter(self, isbn, id_adherent, date_emprunt=None):
        livre = self.chercher_isbn(isbn)
        adherent = self.chercher_adherent(id_adherent)
        if livre is None or adherent is None:
            return False, "Livre ou adhérent introuvable."
        # Un adhérent ne peut pas emprunter deux fois le même livre en même temps
        for e in self.emprunts_en_cours():
            if e.livre.isbn == livre.isbn and e.adherent.id_adherent == adherent.id_adherent:
                return False, "Cet adhérent a déjà emprunté ce livre et ne l'a pas encore rendu."
        # Vérification de la disponibilité avant l'emprunt
        if not livre.est_disponible():
            return False, "Ce livre n'est pas disponible."
        if date_emprunt is not None and date_emprunt > date.today():
            return False, "La date d'emprunt ne peut pas être dans le futur."
        emprunt = Emprunt(livre, adherent, date_emprunt)
        # Un exemplaire de moins est disponible
        livre.disponibles -= 1
        self.emprunts.append(emprunt)
        self.sauvegarder()
        retour = emprunt.date_retour_prevue.strftime("%d/%m/%Y")
        if emprunt.est_en_retard():
            return True, (f"Emprunt enregistré. Retour prévu le {retour}. "
                          f"Attention : déjà en retard de {emprunt.jours_retard()} jour(s).")
        return True, f"Emprunt enregistré. Retour prévu le {retour}."

    # Enregistre le retour d'un livre et indique la pénalité éventuelle
    def retourner(self, emprunt):
        if emprunt.est_rendu():
            return False, "Ce livre a déjà été rendu."
        emprunt.enregistrer_retour()
        # L'exemplaire redevient disponible
        emprunt.livre.disponibles += 1
        self.sauvegarder()
        if emprunt.est_en_retard():
            return True, (f"Retour enregistré. Retard : {emprunt.jours_retard()} jour(s), "
                          f"pénalité : {emprunt.penalite()} FCFA.")
        return True, "Retour enregistré."

    # Retourne les emprunts dont le livre n'est pas encore rendu
    def emprunts_en_cours(self):
        return [e for e in self.emprunts if not e.est_rendu()]

    # Retourne les emprunts en cours qui dépassent la date de retour prévue
    def emprunts_en_retard(self):
        return [e for e in self.emprunts if not e.est_rendu() and e.est_en_retard()]

    # Retourne les livres les plus empruntés, du plus au moins emprunté
    def plus_empruntes(self, nombre=5):
        # On compte le nombre d'emprunts de chaque livre
        compte = {}
        for e in self.emprunts:
            compte[e.livre.isbn] = compte.get(e.livre.isbn, 0) + 1
        classement = sorted(compte.items(), key=lambda x: x[1], reverse=True)
        resultat = []
        for isbn, nb in classement[:nombre]:
            livre = self.chercher_isbn(isbn)
            if livre is not None:
                resultat.append((livre, nb))
        return resultat

    # Retourne (total d'exemplaires, disponibles, empruntés)
    def statistiques(self):
        total = sum(l.quantite for l in self.livres)
        disponibles = sum(l.disponibles for l in self.livres)
        return total, disponibles, total - disponibles