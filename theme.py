from tkinter import ttk

# Palette de couleurs : prune douce
FOND = "#F7F3F6"
PRIMAIRE = "#8A5F7E"
PRIMAIRE_FONCE = "#4A2C42"
PRIMAIRE_CLAIR = "#EFE6EC"
ACCENT = "#E6D6E1"
VERT = "#7FA08C"
ROUGE = "#C98080"
TEXTE = "#2E2230"
BLANC = "#FFFFFF"
LIGNE_PAIRE = "#FFFFFF"
LIGNE_IMPAIRE = "#F3EDF1"
BORDURE = "#E3D6DF"

# On remplace la méthode insert des tableaux pour que chaque ligne
# reçoive automatiquement l'étiquette "pair" ou "impair" (lignes alternées)
_insert_original = ttk.Treeview.insert


def _insert(self, parent, index, iid=None, **kw):
    if "tags" not in kw:
        kw["tags"] = ("pair" if len(self.get_children(parent)) % 2 == 0 else "impair",)
    return _insert_original(self, parent, index, iid=iid, **kw)


ttk.Treeview.insert = _insert


# Applique les couleurs et polices à toute l'application
def appliquer_theme(racine):
    racine.configure(bg=FOND)
    s = ttk.Style(racine)
    # Le thème "clam" permet de changer les couleurs des widgets
    s.theme_use("clam")

    # Style général
    s.configure(".", background=FOND, foreground=TEXTE, font=("Segoe UI", 10))
    s.configure("TFrame", background=FOND)
    s.configure("TLabel", background=FOND, foreground=TEXTE)
    s.configure("TLabelframe", background=FOND, bordercolor=BORDURE)
    s.configure("TLabelframe.Label", background=FOND, foreground=PRIMAIRE_FONCE,
                font=("Georgia", 11, "bold"))

    # Crée un style de bouton : couleur normale, au survol et au clic
    def bouton(nom, fond, survol, texte=BLANC):
        s.configure(nom, background=fond, foreground=texte, padding=(16, 8),
                    borderwidth=0, font=("Segoe UI", 10, "bold"), focusthickness=0)
        s.map(nom, background=[("pressed", PRIMAIRE_FONCE), ("active", survol)],
              foreground=[("active", texte)])

    # Un style par rôle de bouton
    bouton("TButton", PRIMAIRE, PRIMAIRE_FONCE)
    bouton("Vert.TButton", VERT, "#668A74")
    bouton("Rouge.TButton", ROUGE, "#AD6666")
    bouton("Gris.TButton", "#A59DA3", "#8B838A")
    bouton("Or.TButton", ACCENT, "#D5BDCE", TEXTE)

    # Champs de saisie et listes déroulantes
    s.configure("TEntry", fieldbackground=BLANC, padding=6, bordercolor=BORDURE)
    s.map("TEntry", bordercolor=[("focus", PRIMAIRE)])
    s.configure("TCombobox", fieldbackground=BLANC, background=BLANC, padding=6,
                arrowcolor=PRIMAIRE_FONCE, bordercolor=BORDURE)
    s.map("TCombobox", fieldbackground=[("readonly", BLANC)],
          bordercolor=[("focus", PRIMAIRE)])

    # Onglets
    s.configure("TNotebook", background=FOND, borderwidth=0, tabmargins=(10, 8, 10, 0))
    s.configure("TNotebook.Tab", padding=(22, 10), background=PRIMAIRE_CLAIR,
                foreground=PRIMAIRE_FONCE, font=("Segoe UI", 10, "bold"), borderwidth=0)
    s.map("TNotebook.Tab",
          background=[("selected", PRIMAIRE_FONCE), ("active", ACCENT)],
          foreground=[("selected", BLANC)])

    # Tableaux
    s.configure("Treeview", background=BLANC, fieldbackground=BLANC, foreground=TEXTE,
                rowheight=32, borderwidth=0, font=("Segoe UI", 10))
    s.configure("Treeview.Heading", background=PRIMAIRE_FONCE, foreground=BLANC,
                font=("Georgia", 11, "bold"), padding=9, borderwidth=0)
    s.map("Treeview.Heading", background=[("active", PRIMAIRE)])
    s.map("Treeview", background=[("selected", ACCENT)],
          foreground=[("selected", TEXTE)])

    # Cartes et titres de l'écran Statistiques
    s.configure("Carte.TFrame", background=BLANC)
    s.configure("CarteTitre.TLabel", background=BLANC, foreground="#8A7D87",
                font=("Segoe UI", 10))
    s.configure("CarteValeur.TLabel", background=BLANC, foreground=PRIMAIRE_FONCE,
                font=("Georgia", 26, "bold"))
    s.configure("Titre.TLabel", background=FOND, foreground=PRIMAIRE_FONCE,
                font=("Georgia", 18, "bold"))