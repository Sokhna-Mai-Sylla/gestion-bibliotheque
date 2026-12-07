import tkinter as tk
from tkinter import ttk, messagebox
from outils import afficher_resultat


# Écran du catalogue : liste, recherche, filtre et formulaire des livres
class FenetreCatalogue(ttk.Frame):
    # Les champs du formulaire : (clé, texte affiché)
    CHAMPS = [
        ("isbn", "ISBN"),
        ("titre", "Titre"),
        ("auteur", "Auteur"),
        ("editeur", "Éditeur"),
        ("annee", "Année"),
        ("categorie", "Catégorie"),
        ("quantite", "Quantité"),
    ]

    def __init__(self, parent, biblio):
        super().__init__(parent)
        self.biblio = biblio
        # Une variable Tkinter par champ du formulaire
        self.vars = {cle: tk.StringVar() for cle, _ in self.CHAMPS}
        self.recherche = tk.StringVar()
        self.filtre = tk.StringVar(value="Toutes")
        # ISBN du livre sélectionné dans le tableau (None si aucun)
        self.selection = None
        self.creer_widgets()
        self.vider()
        self.rafraichir()

    # Construit tous les éléments de l'écran
    def creer_widgets(self):
        # Barre du haut : recherche et filtre par catégorie
        haut = ttk.Frame(self)
        haut.pack(fill="x", padx=10, pady=8)
        ttk.Label(haut, text="Recherche").pack(side="left")
        ttk.Entry(haut, textvariable=self.recherche).pack(side="left", fill="x", expand=True, padx=8)
        ttk.Label(haut, text="Catégorie").pack(side="left")
        self.liste_categories = ttk.Combobox(haut, textvariable=self.filtre, state="readonly", width=18)
        self.liste_categories.pack(side="left", padx=8)

        # Boutons et formulaire placés en bas en premier pour ne jamais être coupés
        boutons = ttk.Frame(self)
        boutons.pack(side="bottom", pady=(5, 10))
        ttk.Button(boutons, text="Ajouter", command=self.ajouter).pack(side="left", padx=5)
        ttk.Button(boutons, text="Modifier", command=self.modifier).pack(side="left", padx=5)
        ttk.Button(boutons, text="Supprimer", command=self.supprimer).pack(side="left", padx=5)
        ttk.Button(boutons, text="Vider le formulaire", command=self.vider).pack(side="left", padx=5)

        # Formulaire sur 3 colonnes (étiquette + champ)
        formulaire = ttk.LabelFrame(self, text="Livre")
        formulaire.pack(side="bottom", fill="x", padx=10, pady=8)
        for i, (cle, texte) in enumerate(self.CHAMPS):
            ligne = i // 3
            colonne = (i % 3) * 2
            ttk.Label(formulaire, text=texte).grid(row=ligne, column=colonne, sticky="e", padx=(10, 5), pady=4)
            ttk.Entry(formulaire, textvariable=self.vars[cle], width=24).grid(
                row=ligne, column=colonne + 1, padx=(0, 10), pady=4)

        # Tableau des livres
        cadre_tableau = ttk.Frame(self)
        cadre_tableau.pack(fill="both", expand=True, padx=10)
        colonnes = ("isbn", "titre", "auteur", "editeur", "annee", "categorie", "dispo")
        titres = ("ISBN", "Titre", "Auteur", "Éditeur", "Année", "Catégorie", "Dispo / Total")
        largeurs = (90, 180, 140, 110, 60, 100, 90)
        self.tableau = ttk.Treeview(cadre_tableau, columns=colonnes, show="headings", height=5)
        for colonne, titre, largeur in zip(colonnes, titres, largeurs):
            self.tableau.heading(colonne, text=titre)
            self.tableau.column(colonne, width=largeur)
        self.tableau.pack(fill="both", expand=True)

        # Événements : clic sur une ligne, choix d'une catégorie, saisie dans la recherche
        self.tableau.bind("<<TreeviewSelect>>", self.choisir)
        self.liste_categories.bind("<<ComboboxSelected>>", lambda e: self.afficher())
        self.recherche.trace_add("write", lambda *args: self.afficher())

    # Met à jour la liste des catégories puis le tableau
    def rafraichir(self):
        categories = ["Toutes"] + self.biblio.categories()
        self.liste_categories["values"] = categories
        if self.filtre.get() not in categories:
            self.filtre.set("Toutes")
        self.afficher()

    # Remplit le tableau selon la recherche et la catégorie choisies
    def afficher(self):
        self.tableau.delete(*self.tableau.get_children())
        categorie = self.filtre.get()
        for livre in self.biblio.rechercher(self.recherche.get().strip()):
            if categorie != "Toutes" and livre.categorie != categorie:
                continue
            self.tableau.insert("", "end", iid=livre.isbn, values=(
                livre.isbn, livre.titre, livre.auteur, livre.editeur,
                livre.annee, livre.categorie, f"{livre.disponibles}/{livre.quantite}"))

    # Recopie dans le formulaire le livre sélectionné dans le tableau
    def choisir(self, event=None):
        choix = self.tableau.selection()
        if not choix:
            return
        livre = self.biblio.chercher_isbn(choix[0])
        if livre is None:
            return
        self.selection = livre.isbn
        for cle, _ in self.CHAMPS:
            self.vars[cle].set(getattr(livre, cle))

    # Vide tous les champs du formulaire et annule la sélection
    def vider(self):
        for variable in self.vars.values():
            variable.set("")
        # Valeurs proposées par défaut pour un nouveau livre
        self.vars["auteur"].set("Cheikh Ahmadou Bamba")
        self.vars["editeur"].set("Non renseigné")
        self.selection = None
        self.tableau.selection_remove(self.tableau.selection())

    # Lit le formulaire et convertit l'année et la quantité en nombres
    def lire(self):
        d = {cle: variable.get().strip() for cle, variable in self.vars.items()}
        # Une quantité laissée vide compte pour 1 exemplaire
        if d["quantite"] == "":
            d["quantite"] = "1"
        try:
            d["annee"] = int(d["annee"])
            d["quantite"] = int(d["quantite"])
        except ValueError:
            messagebox.showerror("Erreur", "L'année et la quantité doivent être des nombres entiers.")
            return None
        return d

    # Ajoute le livre saisi dans le formulaire
    def ajouter(self):
        d = self.lire()
        if d is None:
            return
        ok, message = self.biblio.ajouter_livre(
            d["isbn"], d["titre"], d["auteur"], d["editeur"],
            d["annee"], d["categorie"], d["quantite"])
        afficher_resultat(ok, message)
        if ok:
            self.vider()
            self.rafraichir()

    # Modifie le livre sélectionné avec les valeurs du formulaire (l'ISBN peut être corrigé)
    def modifier(self):
        if self.selection is None:
            messagebox.showwarning("Sélection", "Choisissez d'abord un livre dans la liste.")
            return
        d = self.lire()
        if d is None:
            return
        ok, message = self.biblio.modifier_livre(
            self.selection, d["titre"], d["auteur"], d["editeur"],
            d["annee"], d["categorie"], d["quantite"], d["isbn"])
        afficher_resultat(ok, message)
        if ok:
            self.vider()
            self.rafraichir()

    # Supprime le livre sélectionné, après confirmation
    def supprimer(self):
        if self.selection is None:
            messagebox.showwarning("Sélection", "Choisissez d'abord un livre dans la liste.")
            return
        if not messagebox.askyesno("Confirmation", "Voulez-vous vraiment supprimer ce livre ?"):
            return
        ok, message = self.biblio.supprimer_livre(self.selection)
        afficher_resultat(ok, message)
        if ok:
            self.vider()
            self.rafraichir()