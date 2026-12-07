import tkinter as tk
from tkinter import ttk
from outils import afficher_resultat


# Écran des adhérents : formulaire d'inscription et liste triée par prénom
class FenetreAdherents(ttk.Frame):
    def __init__(self, parent, biblio):
        super().__init__(parent)
        self.biblio = biblio
        self.prenom = tk.StringVar()
        self.nom = tk.StringVar()
        self.contact = tk.StringVar()
        self.creer_widgets()
        self.rafraichir()

    # Construit le formulaire et le tableau
    def creer_widgets(self):
        formulaire = ttk.LabelFrame(self, text="Nouvel adhérent")
        formulaire.pack(fill="x", padx=10, pady=10)
        champs = [("Prénom", self.prenom), ("Nom", self.nom), ("Contact", self.contact)]
        for i, (texte, variable) in enumerate(champs):
            ttk.Label(formulaire, text=texte).grid(row=i, column=0, sticky="e", padx=5, pady=4)
            ttk.Entry(formulaire, textvariable=variable, width=35).grid(row=i, column=1, padx=5, pady=4)
        ttk.Button(formulaire, text="Enregistrer", command=self.enregistrer).grid(
            row=3, column=1, sticky="w", padx=5, pady=8)

        liste = ttk.LabelFrame(self, text="Liste des adhérents")
        liste.pack(fill="both", expand=True, padx=10, pady=10)
        colonnes = ("id", "prenom", "nom", "contact")
        titres = ("Identifiant", "Prénom", "Nom", "Contact")
        largeurs = (110, 200, 200, 160)
        self.tableau = ttk.Treeview(liste, columns=colonnes, show="headings")
        for colonne, titre, largeur in zip(colonnes, titres, largeurs):
            self.tableau.heading(colonne, text=titre)
            self.tableau.column(colonne, width=largeur, minwidth=60)
        self.tableau.pack(fill="both", expand=True, padx=5, pady=5)

    # Enregistre l'adhérent saisi, puis vide le formulaire
    def enregistrer(self):
        ok, message = self.biblio.ajouter_adherent(
            self.nom.get().strip(), self.prenom.get().strip(), self.contact.get().strip())
        afficher_resultat(ok, message)
        if ok:
            self.prenom.set("")
            self.nom.set("")
            self.contact.set("")
            self.rafraichir()

    # Recharge la liste des adhérents dans le tableau, par ordre alphabétique
    def rafraichir(self):
        self.tableau.delete(*self.tableau.get_children())
        for a in self.biblio.adherents_tries():
            self.tableau.insert("", "end", iid=a.id_adherent,
                                values=(a.id_adherent, a.prenom, a.nom, a.contact))