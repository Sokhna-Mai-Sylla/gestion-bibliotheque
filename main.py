import tkinter as tk
from tkinter import ttk
from database import Database
from bibliotheque import Bibliotheque
from theme import (appliquer_theme, PRIMAIRE, PRIMAIRE_FONCE, BLANC,
                   LIGNE_PAIRE, LIGNE_IMPAIRE)
from fenetre_catalogue import FenetreCatalogue
from fenetre_adherents import FenetreAdherents
from fenetre_emprunt import FenetreEmprunt
from fenetre_history import FenetreHistorique
from fenetre_stats import FenetreStats

# Les livres dessinés sur les étagères du bandeau : (largeur, hauteur, couleur)
LIVRES = [
    (18, 60, "#C9A8BD"), (22, 48, "#A9BFB2"), (16, 66, "#B58CA6"),
    (24, 54, "#F1E8EE"), (20, 70, "#D8BFCF"), (18, 50, "#A9BFB2"),
    (26, 62, "#C9A8BD"), (16, 56, "#E6D6E1"), (22, 68, "#B58CA6"),
    (20, 46, "#F1E8EE"),
]


# Dessine une étagère de livres colorés (inverse=True la dessine à l'envers)
def etagere(parent, inverse=False):
    largeur, hauteur = 230, 92
    c = tk.Canvas(parent, width=largeur, height=hauteur, bg=PRIMAIRE_FONCE,
                  highlightthickness=0)
    base = hauteur - 12
    x = 12
    for l, h, couleur in (reversed(LIVRES) if inverse else LIVRES):
        # Le dos du livre, puis deux petites bandes blanches décoratives
        c.create_rectangle(x, base - h, x + l, base, fill=couleur, outline="#2E1A2A")
        c.create_rectangle(x + 3, base - h + 8, x + l - 3, base - h + 11,
                           fill=BLANC, outline="")
        c.create_rectangle(x + 3, base - 14, x + l - 3, base - 11,
                           fill=BLANC, outline="")
        x += l
    # La planche de l'étagère
    c.create_rectangle(4, base, largeur - 4, base + 8, fill=PRIMAIRE, outline="#2E1A2A")
    return c


# Fenêtre principale : bandeau du haut et onglets
class Application(tk.Tk):
    def __init__(self):
        super().__init__()
        appliquer_theme(self)
        self.title("Bibliothèque Cheikhoul Khadim")
        self.geometry("1100x650")
        # Ouverture en plein écran
        self.state("zoomed")
        # La bibliothèque charge ses données depuis le fichier JSON
        self.biblio = Bibliotheque(Database())

        self.creer_bandeau()

        # Les 5 onglets, tous reliés à la même bibliothèque
        self.onglets = ttk.Notebook(self)
        self.onglets.pack(fill="both", expand=True, padx=8, pady=8)
        self.onglets.add(FenetreCatalogue(self.onglets, self.biblio), text="📚 Catalogue")
        self.onglets.add(FenetreAdherents(self.onglets, self.biblio), text="👥 Adhérents")
        self.onglets.add(FenetreEmprunt(self.onglets, self.biblio), text="🔄 Emprunts")
        self.onglets.add(FenetreHistorique(self.onglets, self.biblio), text="🕘 Historique")
        self.onglets.add(FenetreStats(self.onglets, self.biblio), text="📊 Statistiques")
        self.habiller(self.onglets)
        # À chaque changement d'onglet, on met l'écran à jour
        self.onglets.bind("<<NotebookTabChanged>>", self.changer_onglet)

    # Crée le bandeau avec le nom et les deux étagères
    def creer_bandeau(self):
        bandeau = tk.Frame(self, bg=PRIMAIRE_FONCE)
        bandeau.pack(fill="x")
        contenu = tk.Frame(bandeau, bg=PRIMAIRE_FONCE)
        contenu.pack(pady=14)

        etagere(contenu).pack(side="left", padx=(0, 25))
        tk.Label(contenu, text="Bibliothèque Cheikhoul Khadim",
                 bg=PRIMAIRE_FONCE, fg=BLANC,
                 font=("Georgia", 30, "bold")).pack(side="left")
        etagere(contenu, inverse=True).pack(side="left", padx=(25, 0))

    # Parcourt tous les éléments : centre les tableaux et colore les boutons
    def habiller(self, widget):
        for enfant in widget.winfo_children():
            if isinstance(enfant, ttk.Treeview):
                for colonne in enfant["columns"]:
                    enfant.column(colonne, anchor="center", stretch=True)
                    enfant.heading(colonne, anchor="center")
                # Couleurs des lignes alternées
                enfant.tag_configure("pair", background=LIGNE_PAIRE)
                enfant.tag_configure("impair", background=LIGNE_IMPAIRE)
            elif isinstance(enfant, ttk.Button):
                self.colorer_bouton(enfant)
            self.habiller(enfant)

    # Donne une couleur et une icône au bouton selon son texte
    def colorer_bouton(self, bouton):
        texte = str(bouton.cget("text"))
        t = texte.lower()
        # Le bouton de retour est testé en premier (il contient aussi le mot « enregistrer »)
        if any(m in t for m in ("retour", "rendre", "retourner")):
            bouton.configure(style="Or.TButton", text="↩ " + texte)
        elif any(m in t for m in ("ajouter", "enregistrer", "emprunter")):
            bouton.configure(style="Vert.TButton", text="➕ " + texte)
        elif "supprimer" in t:
            bouton.configure(style="Rouge.TButton", text="✖ " + texte)
        elif "modifier" in t:
            bouton.configure(text="✏️ " + texte)
        elif any(m in t for m in ("vider", "annuler", "effacer")):
            bouton.configure(style="Gris.TButton")

    # Rafraîchit l'écran de l'onglet qui vient d'être ouvert
    def changer_onglet(self, event):
        onglet = self.nametowidget(self.onglets.select())
        if hasattr(onglet, "rafraichir"):
            onglet.rafraichir()


# Point de départ du programme
if __name__ == "__main__":
    Application().mainloop()