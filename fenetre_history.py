from tkinter import ttk
from outils import format_date


# Écran de l'historique : tous les emprunts, du plus récent au plus ancien
class FenetreHistorique(ttk.Frame):
    def __init__(self, parent, biblio):
        super().__init__(parent)
        self.biblio = biblio
        self.creer_widgets()
        self.rafraichir()

    # Construit le tableau de l'historique
    def creer_widgets(self):
        cadre = ttk.LabelFrame(self, text="Historique des emprunts")
        cadre.pack(fill="both", expand=True, padx=10, pady=10)
        colonnes = ("livre", "adherent", "emprunt", "prevu", "retour", "retard", "penalite", "statut")
        titres = ("Livre", "Adhérent", "Emprunt", "Retour prévu", "Retour effectif",
                  "Retard (jours)", "Pénalité (FCFA)", "Statut")
        largeurs = (190, 160, 100, 110, 120, 110, 120, 130)
        self.tableau = ttk.Treeview(cadre, columns=colonnes, show="headings", height=15)
        for colonne, titre, largeur in zip(colonnes, titres, largeurs):
            self.tableau.heading(colonne, text=titre)
            self.tableau.column(colonne, width=largeur, minwidth=60)
        self.tableau.pack(fill="both", expand=True, padx=5, pady=5)

    # Retourne le statut d'un emprunt sous forme de texte
    def statut(self, e):
        if e.est_rendu():
            return "Rendu en retard" if e.est_en_retard() else "Rendu"
        return "En retard" if e.est_en_retard() else "En cours"

    # Recharge tous les emprunts, les plus récents en haut
    def rafraichir(self):
        self.tableau.delete(*self.tableau.get_children())
        emprunts = self.biblio.emprunts
        ordre = sorted(range(len(emprunts)), key=lambda i: (emprunts[i].date_emprunt, i), reverse=True)
        for i in ordre:
            e = emprunts[i]
            self.tableau.insert("", "end", values=(
                e.livre.titre, f"{e.adherent.prenom} {e.adherent.nom}",
                format_date(e.date_emprunt), format_date(e.date_retour_prevue),
                format_date(e.date_retour), e.jours_retard(), e.penalite(), self.statut(e)))