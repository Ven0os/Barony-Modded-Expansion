# -*- coding: utf-8 -*-
"""Barony Patcher : change les stats du mod, puis écrit data/balance.json dans le jeu."""
import json, os, sys, tkinter as tk
from tkinter import ttk, messagebox, filedialog

ICI = os.path.dirname(os.path.abspath(__file__))
CATALOGUE = json.load(open(os.path.join(ICI, "catalogue.json"), encoding="utf-8"))
REGLAGES = os.path.join(ICI, "reglages.json")   # dossiers choisis
PATCH = os.path.join(ICI, "balance.json")       # seulement les valeurs changées

GROUPES = {"class": "Classes", "golem": "Races", "soldat": "Races", "spell": "Sorts",
           "fusilier": "Gunslinger : fusil et objets", "assassin": "Assassin : capacités",
           "chronomancien": "Chronomancer : capacités", "colosse": "Colossus : capacités",
           "mangesort": "Hexeater : capacités", "cartes": "Gambler : cartes", "maison": "House of Cards",
           "croupier": "Dealer (boss)", "marchand": "Marchand", "legendes": "Armes légendaires",
           "general": "Sanctifier, Thanaturge, Colossus et communs"}

def classer(cle):
    """(catégorie, sous-groupe, nom affiché)"""
    morceaux = cle.split(".")
    if morceaux[0] in ("class", "spell"):
        return GROUPES[morceaux[0]], morceaux[1].replace("_", " "), morceaux[-1].replace("skill_", "Skill ").replace("_", " ") if morceaux[0] == "class" else "Coût en mana"
    sous = {"golem": "Stone Golem", "soldat": "Card Soldier"}.get(morceaux[0], "")
    return GROUPES.get(morceaux[0], morceaux[0]), sous, morceaux[1].replace("_", " ").capitalize()

def lire(chemin, sinon):
    try:
        with open(chemin, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return sinon

class Patcher:
    def __init__(self, root):
        self.root = root
        self.valeurs = {k: v for k, v in lire(PATCH, {}).items() if k in CATALOGUE}
        self.dossiers = [d for d in lire(REGLAGES, {}).get("dossiers", []) if os.path.isdir(d)]
        root.title("Barony Patcher")
        root.geometry("900x640")
        haut = ttk.Frame(root, padding=8); haut.pack(fill="x")
        ttk.Label(haut, text="Chercher :").pack(side="left")
        self.cherche = tk.StringVar()
        ttk.Entry(haut, textvariable=self.cherche, width=30).pack(side="left", padx=6)
        self.seulement = tk.BooleanVar()
        ttk.Checkbutton(haut, text="Seulement les valeurs changées", variable=self.seulement, command=self.remplir).pack(side="left", padx=8)
        milieu = ttk.Frame(root, padding=(8, 0)); milieu.pack(fill="both", expand=True)
        self.arbre = ttk.Treeview(milieu, columns=("base", "patch", "unite"))
        for col, titre, large in (("#0", "Réglage", 470), ("base", "De base", 100), ("patch", "Patch", 100), ("unite", "Unité", 90)):
            self.arbre.heading(col, text=titre); self.arbre.column(col, width=large, anchor="w")
        barre = ttk.Scrollbar(milieu, command=self.arbre.yview); self.arbre.configure(yscrollcommand=barre.set)
        self.arbre.pack(side="left", fill="both", expand=True); barre.pack(side="right", fill="y")
        self.arbre.tag_configure("change", foreground="#b35c00")
        self.arbre.bind("<<TreeviewSelect>>", self.choisir)
        bas = ttk.Frame(root, padding=8); bas.pack(fill="x")
        self.note = ttk.Label(bas, text="Choisis un réglage.", wraplength=860); self.note.pack(anchor="w")
        ligne = ttk.Frame(bas); ligne.pack(fill="x", pady=6)
        ttk.Label(ligne, text="Nouvelle valeur :").pack(side="left")
        self.saisie = tk.StringVar()
        champ = ttk.Entry(ligne, textvariable=self.saisie, width=12); champ.pack(side="left", padx=6)
        champ.bind("<Return>", lambda e: self.changer())
        ttk.Button(ligne, text="Changer", command=self.changer).pack(side="left")
        ttk.Button(ligne, text="Remettre de base", command=self.remettre).pack(side="left", padx=6)
        ttk.Button(ligne, text="Appliquer au jeu", command=self.appliquer).pack(side="right")
        ttk.Button(ligne, text="Ajouter un dossier du jeu…", command=self.ajouter).pack(side="right", padx=6)
        self.etat = ttk.Label(bas, foreground="#555", wraplength=860); self.etat.pack(anchor="w")
        self.cherche.trace_add("write", lambda *a: self.remplir())
        self.remplir(); self.montrer_dossiers()

    def remplir(self):
        choisi = self.arbre.selection()
        self.arbre.delete(*self.arbre.get_children())
        q = self.cherche.get().lower()
        noeuds = {}
        for cle in sorted(CATALOGUE, key=lambda c: (classer(c)[0], classer(c)[1])):
            cat, sous, nom = classer(cle)
            if q and q not in f"{cat} {sous} {nom} {cle}".lower():
                continue
            if self.seulement.get() and cle not in self.valeurs:
                continue
            parent = ""
            for chemin, titre in (((cat,), cat), ((cat, sous), sous)):
                if not titre:
                    continue
                if chemin not in noeuds:
                    noeuds[chemin] = self.arbre.insert(parent, "end", text=titre, open=bool(q) or self.seulement.get())
                parent = noeuds[chemin]
            info = CATALOGUE[cle]
            self.arbre.insert(parent, "end", iid=cle, text=nom, tags=("change",) if cle in self.valeurs else (),
                              values=(info["value"], self.valeurs.get(cle, ""), {"seconds": "secondes", "tiles": "cases"}.get(info["unit"], info["unit"])))
        if choisi and self.arbre.exists(choisi[0]):
            self.arbre.selection_set(choisi[0]); self.arbre.see(choisi[0])

    def cle(self):
        sel = self.arbre.selection()
        return sel[0] if sel and sel[0] in CATALOGUE else None

    def choisir(self, _=None):
        cle = self.cle()
        if not cle:
            return
        info = CATALOGUE[cle]
        self.saisie.set(self.valeurs.get(cle, info["value"]))
        self.note.config(text=f"{cle}   (de base : {info['value']})   {info['note']}")

    def changer(self):
        cle = self.cle()
        if not cle:
            return
        base = CATALOGUE[cle]["value"]
        try:
            v = float(self.saisie.get().replace(",", "."))
            if isinstance(base, int):
                if v != int(v):
                    raise ValueError
                v = int(v)
            if abs(v) > 100000:
                raise ValueError
        except (ValueError, OverflowError):
            messagebox.showerror("Barony Patcher", "Il faut un nombre" + (" entier." if isinstance(base, int) else "."))
            return
        if v == base:
            self.valeurs.pop(cle, None)
        else:
            self.valeurs[cle] = v
        self.enregistrer()

    def remettre(self):
        if self.cle():
            self.valeurs.pop(self.cle(), None); self.enregistrer(); self.choisir()

    def enregistrer(self):
        with open(PATCH, "w", encoding="utf-8") as f:
            json.dump(self.valeurs, f, indent=1, sort_keys=True)
        self.remplir(); self.montrer_dossiers()

    def ajouter(self):
        d = filedialog.askdirectory(title="Dossier du jeu moddé (celui qui contient barony.exe)")
        if not d:
            return
        if not os.path.isfile(os.path.join(d, "barony.exe")) or not os.path.isdir(os.path.join(d, "data")):
            messagebox.showerror("Barony Patcher", "Ce dossier ne contient pas barony.exe et data.")
            return
        if d not in self.dossiers:
            self.dossiers.append(d)
        with open(REGLAGES, "w", encoding="utf-8") as f:
            json.dump({"dossiers": self.dossiers}, f, indent=1)
        self.montrer_dossiers()

    def montrer_dossiers(self):
        self.etat.config(text=f"{len(self.valeurs)} valeur(s) changée(s). « Appliquer » écrit data\\balance.json dans : " + (" ; ".join(self.dossiers) or "aucun dossier"))

    def appliquer(self):
        if not self.dossiers:
            self.ajouter()
        faits, rates = [], []
        for d in self.dossiers:
            try:
                with open(os.path.join(d, "data", "balance.json"), "w", encoding="utf-8") as f:
                    json.dump(self.valeurs, f, indent=1, sort_keys=True)
                faits.append(d)
            except OSError as e:
                rates.append(f"{d} : {e}")
        messagebox.showinfo("Barony Patcher", f"Patch écrit dans {len(faits)} dossier(s). Relance le jeu."
                            + ("\n\nÉchec :\n" + "\n".join(rates) if rates else ""))

if __name__ == "__main__":
    root = tk.Tk()
    if "--verifie" in sys.argv:   # sans fenêtre à l'écran
        root.withdraw()
        p = Patcher(root)
        feuilles = []
        def parcourir(n=""):
            for c in p.arbre.get_children(n):
                feuilles.append(c) if c in CATALOGUE else parcourir(c)
        parcourir()
        print(len(feuilles), "réglages affichés sur", len(CATALOGUE))
        root.destroy()
    else:
        Patcher(root); root.mainloop()
