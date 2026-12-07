import tkinter as tk
from tkinter import ttk
from theme import PRIMAIRE, PRIMAIRE_FONCE, VERT, ROUGE, BLANC, TEXTE


# Tableau de bord : cartes de chiffres, retards, plus empruntés et catégories
class FenetreStats(ttk.Frame):
    def __init__(self, parent, biblio):
        super().__init__(parent)
        self.biblio = biblio
        # Les étiquettes des chiffres, retrouvées par leur clé
        self.cartes = {}
        self.creer_widgets()
        self.rafraichir()

    # Crée un tableau avec les colonnes données et le retourne
    def creer_tableau(self, parent, colonnes, titres, largeurs):
        tableau = ttk.Treeview(parent, columns=colonnes, show="headings", height=5)
        for colonne, titre, largeur in zip(colonnes, titres, largeurs):
            tableau.heading(colonne, text=titre)
            tableau.column(colonne, width=largeur, minwidth=40)
        tableau.pack(fill="both", expand=True, padx=5, pady=5)
        return tableau

    # Construit les cartes et les trois blocs de l'écran
    def creer_widgets(self):
        ttk.Label(self, text="📊 Tableau de bord", style="Titre.TLabel").pack(
            anchor="w", padx=15, pady=(10, 0))

        # Les 5 cartes de chiffres : (clé, titre, couleur du chiffre)
        ligne = ttk.Frame(self)
        ligne.pack(fill="x", padx=10)
        modeles = [("livres", "Titres", PRIMAIRE_FONCE), ("dispo", "Disponibles", VERT),
                   ("empruntes", "Empruntés", PRIMAIRE), ("adherents", "Adhérents", PRIMAIRE_FONCE),
                   ("retard", "En retard", ROUGE)]
        for i, (cle, titre, couleur) in enumerate(modeles):
            carte = ttk.Frame(ligne, style="Carte.TFrame", padding=10)
            carte.grid(row=0, column=i, padx=5, pady=8, sticky="nsew")
            ligne.columnconfigure(i, weight=1)
            ttk.Label(carte, text=titre, style="CarteTitre.TLabel").pack(anchor="w")
            valeur = tk.Label(carte, text="0", bg=BLANC, fg=couleur,
                              font=("Georgia", 22, "bold"))
            valeur.pack(anchor="w")
            self.cartes[cle] = valeur

        # Trois blocs côte à côte : retards, plus empruntés, catégories
        corps = ttk.Frame(self)
        corps.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        corps.rowconfigure(0, weight=1)
        for i, poids in enumerate((4, 3, 3)):
            corps.columnconfigure(i, weight=poids, uniform="colonnes")

        cadre_retard = ttk.LabelFrame(corps, text="Livres en retard et pénalités")
        cadre_retard.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        self.tableau_retard = self.creer_tableau(
            cadre_retard, ("livre", "adherent", "jours", "penalite"),
            ("Livre", "Adhérent", "Jours", "Pénalité (FCFA)"), (170, 130, 60, 110))

        cadre_top = ttk.LabelFrame(corps, text="Les livres les plus empruntés")
        cadre_top.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        self.tableau_top = self.creer_tableau(
            cadre_top, ("rang", "titre", "nb"),
            ("N°", "Titre", "Emprunts"), (45, 220, 80))

        cadre_cat = ttk.LabelFrame(corps, text="Livres par catégorie")
        cadre_cat.grid(row=0, column=2, sticky="nsew", padx=5, pady=5)
        self.canvas = tk.Canvas(cadre_cat, bg=BLANC, highlightthickness=0, height=170)
        self.canvas.pack(fill="both", expand=True, padx=5, pady=5)

        # Mise à jour quand l'onglet s'affiche et quand la fenêtre change de taille
        self.bind("<Map>", lambda e: self.rafraichir())
        self.canvas.bind("<Configure>", lambda e: self.dessiner_graphique())

    # Recalcule les chiffres, les tableaux et le graphique
    def rafraichir(self):
        livres = self.biblio.livres
        retards = self.biblio.emprunts_en_retard()
        total, disponibles, empruntes = self.biblio.statistiques()

        self.cartes["livres"].config(text=str(len(livres)))
        self.cartes["dispo"].config(text=str(disponibles))
        self.cartes["empruntes"].config(text=str(empruntes))
        self.cartes["adherents"].config(text=str(len(self.biblio.adherents)))
        self.cartes["retard"].config(text=str(len(retards)))

        # Livres en retard, les plus en retard en premier
        self.tableau_retard.delete(*self.tableau_retard.get_children())
        for e in sorted(retards, key=lambda e: e.jours_retard(), reverse=True):
            self.tableau_retard.insert("", "end", values=(
                e.livre.titre, f"{e.adherent.prenom} {e.adherent.nom}",
                e.jours_retard(), e.penalite()))

        self.tableau_top.delete(*self.tableau_top.get_children())
        for rang, (livre, nb) in enumerate(self.biblio.plus_empruntes(5), start=1):
            self.tableau_top.insert("", "end", values=(rang, livre.titre, nb))

        self.dessiner_graphique()

    # Dessine le graphique en barres du nombre de livres par catégorie
    def dessiner_graphique(self):
        self.canvas.delete("all")
        # Compte le nombre de livres dans chaque catégorie
        categories = {}
        for livre in self.biblio.livres:
            categories[livre.categorie] = categories.get(livre.categorie, 0) + 1
        if not categories:
            self.canvas.create_text(10, 10, anchor="nw", fill="#9A9099",
                                    font=("Segoe UI", 10),
                                    text="Ajoute des livres pour voir le graphique")
            return
        largeur = max(self.canvas.winfo_width() - 150, 60)
        maxi = max(categories.values())
        couleurs = [PRIMAIRE, VERT, "#C9A8BD", PRIMAIRE_FONCE, "#A9BFB2", ROUGE]
        y = 10
        # On affiche les 5 catégories les plus fournies
        classement = sorted(categories.items(), key=lambda c: -c[1])[:5]
        for i, (nom, n) in enumerate(classement):
            self.canvas.create_text(6, y + 11, anchor="w", text=nom, fill=TEXTE,
                                    font=("Segoe UI", 10))
            # La longueur de la barre est proportionnelle au nombre de livres
            longueur = 15 + (largeur - 15) * n / maxi
            self.canvas.create_rectangle(95, y, 95 + longueur, y + 22,
                                         fill=couleurs[i % len(couleurs)], outline="")
            self.canvas.create_text(101 + longueur, y + 11, anchor="w", text=str(n),
                                    fill=TEXTE, font=("Segoe UI", 10, "bold"))
            y += 32