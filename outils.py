import unicodedata
from tkinter import messagebox


# Affiche un message de succès ou d'erreur selon le résultat d'une opération
def afficher_resultat(ok, message):
    if ok:
        messagebox.showinfo("Succès", message)
    else:
        messagebox.showerror("Erreur", message)


# Transforme une date en texte JJ/MM/AAAA (texte vide s'il n'y a pas de date)
def format_date(d):
    if d is None:
        return ""
    return d.strftime("%d/%m/%Y")


# Fabrique une clé de tri : sans accents et sans majuscules
def cle_tri(texte):
    decompose = unicodedata.normalize("NFD", texte)
    sans_accent = "".join(c for c in decompose if unicodedata.category(c) != "Mn")
    return sans_accent.lower()