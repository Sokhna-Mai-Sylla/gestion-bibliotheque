import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from emprunt import Emprunt
from outils import afficher_resultat, format_date, cle_tri


# Écran des emprunts : nouvel emprunt, liste des emprunts en cours et retour
class FenetreEmprunt(ttk.Frame):
    def __init__(self, parent, biblio):
        super().__init__(parent)
        self.biblio = biblio
        # Listes gardées en mémoire pour retrouver l'élément choisi dans les listes déroulantes
        self.livres = []
        self.adherents = []
        # Date d'emprunt proposée : aujourd'hui, au format JJ/MM/AAAA
        self.date_saisie = tk.StringVar(value=date.today().strftime("%d/%m/%Y"))
        self.creer_widgets()
        self.rafraichir()

    # Construit le formulaire d'emprunt et le tableau des emprunts en cours
    def creer_widgets(self):
        formulaire = ttk.LabelFrame(self, text="Nouvel emprunt")
        formulaire.pack(fill="x", padx=10, pady=10)
        ttk.Label(formulaire, text="Livre").grid(row=0, column=0, sticky="e", padx=5, pady=4)
        self.choix_livre = ttk.Combobox(formulaire, state="readonly", width=65)
        self.choix_livre.grid(row=0, column=1, padx=5, pady=4)
        ttk.Label(formulaire, text="Adhérent").grid(row=1, column=0, sticky="e", padx=5, pady=4)
        self.choix_adherent = ttk.Combobox(formulaire, state="readonly", width=65)
        self.choix_adherent.grid(row=1, column=1, padx=5, pady=4)
        ttk.Label(formulaire, text="Date d'emprunt").grid(row=2, column=0, sticky="e", padx=5, pady=4)
        cadre_date = ttk.Frame(formulaire)
        cadre_date.grid(row=2, column=1, sticky="w", padx=5, pady=4)
        ttk.Entry(cadre_date, textvariable=self.date_saisie, width=14).pack(side="left")
        ttk.Label(cadre_date, text="  format JJ/MM/AAAA").pack(side="left")
        ttk.Label(formulaire, text=f"Durée de l'emprunt : {Emprunt.DUREE} jours").grid(
            row=3, column=1, sticky="w", padx=5, pady=4)
        ttk.Button(formulaire, text="Emprunter", command=self.emprunter).grid(
            row=4, column=1, sticky="w", padx=5, pady=8)

        en_cours = ttk.LabelFrame(self, text="Emprunts en cours")
        en_cours.pack(fill="both", expand=True, padx=10, pady=10)
        # Le bouton de retour est placé en bas en premier pour ne jamais être coupé
        ttk.Button(en_cours, text="Enregistrer le retour", command=self.retourner).pack(
            side="bottom", pady=8)
        colonnes = ("livre", "adherent", "emprunt", "retour", "statut")
        titres = ("Livre", "Adhérent", "Date d'emprunt", "Retour prévu", "Statut")
        largeurs = (220, 180, 120, 120, 130)
        self.tableau = ttk.Treeview(en_cours, columns=colonnes, show="headings", height=6)
        for colonne, titre, largeur in zip(colonnes, titres, largeurs):
            self.tableau.heading(colonne, text=titre)
            self.tableau.column(colonne, width=largeur, minwidth=70)
        self.tableau.pack(fill="both", expand=True, padx=5, pady=5)

    # Recharge les listes déroulantes, la date du jour et le tableau
    def rafraichir(self):
        # Livres et adhérents en ordre alphabétique
        self.livres = sorted(self.biblio.livres, key=lambda l: cle_tri(l.titre))
        self.adherents = self.biblio.adherents_tries()
        self.choix_livre["values"] = [
            f"{l.isbn} - {l.titre} ({l.disponibles}/{l.quantite} disponibles)" for l in self.livres]
        self.choix_adherent["values"] = [
            f"{a.id_adherent} - {a.prenom} {a.nom}" for a in self.adherents]
        self.choix_livre.set("")
        self.choix_adherent.set("")
        self.date_saisie.set(date.today().strftime("%d/%m/%Y"))

        self.tableau.delete(*self.tableau.get_children())
        emprunts = self.biblio.emprunts
        # Les emprunts les plus récents en haut (l'iid est la position dans la liste)
        ordre = sorted(range(len(emprunts)), key=lambda i: (emprunts[i].date_emprunt, i), reverse=True)
        for i in ordre:
            e = emprunts[i]
            if e.est_rendu():
                continue
            if e.est_en_retard():
                statut = f"En retard ({e.jours_retard()} j)"
            else:
                statut = "En cours"
            self.tableau.insert("", "end", iid=str(i), values=(
                e.livre.titre, f"{e.adherent.prenom} {e.adherent.nom}",
                format_date(e.date_emprunt), format_date(e.date_retour_prevue), statut))

    # Convertit la date saisie en objet date, ou retourne None si elle est invalide
    def lire_date(self):
        try:
            return datetime.strptime(self.date_saisie.get().strip(), "%d/%m/%Y").date()
        except ValueError:
            return None

    # Enregistre l'emprunt du livre et de l'adhérent choisis
    def emprunter(self):
        i = self.choix_livre.current()
        j = self.choix_adherent.current()
        if i < 0 or j < 0:
            messagebox.showwarning("Sélection", "Choisissez un livre et un adhérent.")
            return
        date_emprunt = self.lire_date()
        if date_emprunt is None:
            messagebox.showerror("Date invalide", "Écrivez la date au format JJ/MM/AAAA, par exemple 18/10/2026.")
            return
        ok, message = self.biblio.emprunter(
            self.livres[i].isbn, self.adherents[j].id_adherent, date_emprunt)
        afficher_resultat(ok, message)
        self.rafraichir()

    # Enregistre le retour de l'emprunt sélectionné dans le tableau
    def retourner(self):
        choix = self.tableau.selection()
        if not choix:
            messagebox.showwarning("Sélection", "Choisissez un emprunt dans la liste.")
            return
        emprunt = self.biblio.emprunts[int(choix[0])]
        ok, message = self.biblio.retourner(emprunt)
        afficher_resultat(ok, message)
        self.rafraichir()