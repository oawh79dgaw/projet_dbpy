
# Training (Affichage Resultats)
# AMC nov 26
# PRO DB PY

import tkinter as tk
from tkinter import messagebox
from math import sqrt
import database
import datetime

# Graphical variables
l = 1200
h = 500
target_x = 10
target_y = 10
scale = 47.5
mycircle = None

# Important data
pseudo = ""
exercice = ""
date_debut = ""
date_fin = ""


def open_window_affichage_resultats(window):

    global window_affichage_resultats, hex_color
    global lbl_title, canvas
    global pseudo, exercice, date_debut, date_fin

    window_affichage_resultats = tk.Toplevel(window)
    window_affichage_resultats.title("Affichage braintraining")
    window_affichage_resultats.geometry("1550x650")

    rgb_color = (139, 201, 194)
    hex_color = '#%02x%02x%02x' % rgb_color

    window_affichage_resultats.configure(bg=hex_color)

    # Titre
    lbl_title = tk.Label(
        window_affichage_resultats,
        text="TRAINING : AFFICHAGE",
        font=("Arial", 18)
    )

    lbl_title.grid(
        row=0, column=0, columnspan=10,
        padx=5, pady=10
    )

    # Variables de recherche
    pseudo = tk.StringVar(value="")
    exercice = tk.StringVar(value="")
    date_debut = tk.StringVar(value="")
    date_fin = tk.StringVar(value="")

    frame_recherche = tk.Frame(
        window_affichage_resultats,
        bg="#eeeeee"
    )

    frame_recherche.grid(
        row=1, column=0, columnspan=8,
        padx=10, pady=5, sticky="ew"
    )

    # Pseudo
    tk.Label(
        frame_recherche,
        text="Pseudo:",
        font=("Arial", 12)
    ).grid(row=0, column=0, padx=10, pady=5)

    entry_pseudo = tk.Entry(
        frame_recherche,
        textvariable=pseudo,
        font=("Arial", 12),
        width=13
    )

    entry_pseudo.grid(row=0, column=1, padx=5)

    # Exercice
    tk.Label(
        frame_recherche,
        text="Exercice:",
        font=("Arial", 12)
    ).grid(row=0, column=2, padx=10, pady=5)

    entry_exercice = tk.Entry(
        frame_recherche,
        textvariable=exercice,
        font=("Arial", 12),
        width=13
    )

    entry_exercice.grid(row=0, column=3, padx=5)

    # Date début
    tk.Label(
        frame_recherche,
        text="Date début:",
        font=("Arial", 12)
    ).grid(row=0, column=4, padx=10, pady=5)

    entry_date_debut = tk.Entry(
        frame_recherche,
        textvariable=date_debut,
        font=("Arial", 12),
        width=13
    )

    entry_date_debut.grid(row=0, column=5, padx=5)

    # Date fin
    tk.Label(
        frame_recherche,
        text="Date fin:",
        font=("Arial", 12)
    ).grid(row=0, column=6, padx=10, pady=5)

    entry_date_fin = tk.Entry(
        frame_recherche,
        textvariable=date_fin,
        font=("Arial", 12),
        width=13
    )

    entry_date_fin.grid(row=0, column=7, padx=5)

    # Liste des boutons du tableau
    boutons_resultats = []

    # Variables pour ajouter un résultat
    var_pseudo = tk.StringVar(value="")

    var_date = tk.StringVar(
        value=datetime.datetime.now().strftime(
            "%d.%m.%Y %H:%M:%S"
        )
    )

    var_temps = tk.StringVar(value="00:00:00")
    var_exercice = tk.StringVar(value="")
    var_nb_ok = tk.StringVar(value="0")
    var_nb_total = tk.StringVar(value="0")

    # ----------------------------------------
    # Dessiner les barres de réussite
    # ----------------------------------------

    def dessiner_barre(c, x, y, nb_ok, nb_total):

        if nb_total > 0:
            pourcentage = nb_ok / nb_total * 100
        else:
            pourcentage = 0

        if pourcentage >= 75:
            couleur = "green"

        elif pourcentage >= 50:
            couleur = "orange"

        else:
            couleur = "red"

        largeur = max(5, min(120, pourcentage * 1.2))

        c.create_rectangle(
            x,
            y - 10,
            x + largeur,
            y + 10,
            fill=couleur,
            outline=couleur
        )

    # ----------------------------------------
    # Vérification des valeurs
    # ----------------------------------------

    def verifier_valeurs(temps, nb_ok, nb_total):

        try:
            heures, minutes, secondes = map(
                int, temps.split(":")
            )

        except ValueError:
            raise ValueError(
                "Le temps doit être au format HH:MM:SS."
            )

        if heures < 0 or heures > 838:
            raise ValueError("Nombre d'heures invalide.")

        if not 0 <= minutes <= 59:
            raise ValueError("Nombre de minutes invalide.")

        if not 0 <= secondes <= 59:
            raise ValueError("Nombre de secondes invalide.")

        duration = datetime.timedelta(
            hours=heures,
            minutes=minutes,
            seconds=secondes
        )

        try:
            nb_ok = int(nb_ok)
            nb_total = int(nb_total)

        except ValueError:
            raise ValueError(
                "Les nombres d'essais doivent être des entiers."
            )

        if nb_ok < 0 or nb_total < 0:
            raise ValueError(
                "Les nombres doivent être positifs ou nuls."
            )

        if nb_total > 32767:
            raise ValueError(
                "Le nombre total ne peut pas dépasser 32767."
            )

        if nb_ok > nb_total:
            raise ValueError(
                "Le nombre OK ne peut pas dépasser le total."
            )

        return duration, nb_ok, nb_total

    # ----------------------------------------
    # DELETE : Supprimer un résultat
    # ----------------------------------------

    def supprimer_resultat(id_resultat):

        confirmation = messagebox.askyesno(
            "Suppression",
            "Voulez-vous vraiment supprimer ce résultat ?",
            parent=window_affichage_resultats
        )

        if confirmation:

            try:
                database.delete_result(id_resultat)

            except database.mysql.connector.Error as erreur:

                messagebox.showerror(
                    "Erreur MySQL",
                    str(erreur),
                    parent=window_affichage_resultats
                )

                return

            voir_resultats()

    # ----------------------------------------
    # UPDATE : Modifier un résultat
    # ----------------------------------------

    def modifier_resultat(
        id_resultat, nom, date, temps,
        exo, nb_ok, nb_total
    ):

        fenetre_modification = tk.Toplevel(
            window_affichage_resultats
        )

        fenetre_modification.title("Modifier un résultat")
        fenetre_modification.geometry("450x350")
        fenetre_modification.configure(bg=hex_color)

        fenetre_modification.transient(
            window_affichage_resultats
        )

        fenetre_modification.grab_set()

        tk.Label(
            fenetre_modification,
            text="MODIFIER UN RÉSULTAT",
            font=("Arial", 16)
        ).grid(
            row=0, column=0, columnspan=2,
            padx=10, pady=10
        )

        # Informations non modifiables
        tk.Label(
            fenetre_modification,
            text="Élève : " + nom,
            bg=hex_color,
            font=("Arial", 12)
        ).grid(row=1, column=0, columnspan=2)

        tk.Label(
            fenetre_modification,
            text="Exercice : " + exo,
            bg=hex_color,
            font=("Arial", 12)
        ).grid(row=2, column=0, columnspan=2)

        tk.Label(
            fenetre_modification,
            text=date.strftime("%d.%m.%Y %H:%M:%S"),
            bg=hex_color,
            font=("Arial", 12)
        ).grid(row=3, column=0, columnspan=2)

        # Conversion du temps
        secondes = int(temps.total_seconds())
        heures = secondes // 3600
        minutes = secondes % 3600 // 60
        secondes = secondes % 60

        # Variables modifiables
        modif_temps = tk.StringVar(
            value=f"{heures:02d}:{minutes:02d}:{secondes:02d}"
        )

        modif_nb_ok = tk.StringVar(value=str(nb_ok))
        modif_nb_total = tk.StringVar(value=str(nb_total))

        # Temps
        tk.Label(
            fenetre_modification,
            text="Temps (HH:MM:SS) :",
            bg=hex_color,
            font=("Arial", 12)
        ).grid(row=4, column=0, padx=10, pady=10)

        tk.Entry(
            fenetre_modification,
            textvariable=modif_temps,
            font=("Arial", 12)
        ).grid(row=4, column=1)

        # Nombre OK
        tk.Label(
            fenetre_modification,
            text="Nombre OK :",
            bg=hex_color,
            font=("Arial", 12)
        ).grid(row=5, column=0, padx=10, pady=10)

        tk.Entry(
            fenetre_modification,
            textvariable=modif_nb_ok,
            font=("Arial", 12)
        ).grid(row=5, column=1)

        # Nombre total
        tk.Label(
            fenetre_modification,
            text="Nombre total :",
            bg=hex_color,
            font=("Arial", 12)
        ).grid(row=6, column=0, padx=10, pady=10)

        tk.Entry(
            fenetre_modification,
            textvariable=modif_nb_total,
            font=("Arial", 12)
        ).grid(row=6, column=1)

        # Enregistrer les modifications
        def enregistrer_modification():

            try:

                duration, nouveau_ok, nouveau_total = (
                    verifier_valeurs(
                        modif_temps.get(),
                        modif_nb_ok.get(),
                        modif_nb_total.get()
                    )
                )

                database.update_result(
                    id_resultat,
                    duration,
                    nouveau_ok,
                    nouveau_total
                )

            except ValueError as erreur:

                messagebox.showerror(
                    "Valeurs invalides",
                    str(erreur),
                    parent=fenetre_modification
                )

                return

            except database.mysql.connector.Error as erreur:

                messagebox.showerror(
                    "Erreur MySQL",
                    str(erreur),
                    parent=fenetre_modification
                )

                return

            fenetre_modification.destroy()

            voir_resultats()

        # Bouton Enregistrer
        tk.Button(
            fenetre_modification,
            text="Enregistrer",
            font=("Arial", 12),
            command=enregistrer_modification
        ).grid(row=7, column=0, padx=10, pady=10)

        # Bouton Annuler
        tk.Button(
            fenetre_modification,
            text="Annuler",
            font=("Arial", 12),
            command=fenetre_modification.destroy
        ).grid(row=7, column=1, padx=10, pady=10)

    # ----------------------------------------
    # CREATE : Ajouter un résultat
    # ----------------------------------------

    def ajouter_resultat():

        try:

            nom = var_pseudo.get().strip()
            exo = var_exercice.get().strip()

            if nom == "" or exo == "":
                raise ValueError(
                    "Le pseudo et l'exercice sont obligatoires."
                )

            if len(nom) > 50:
                raise ValueError("Le pseudo est trop long.")

            date = datetime.datetime.strptime(
                var_date.get(),
                "%d.%m.%Y %H:%M:%S"
            )

            duration, nb_ok, nb_total = verifier_valeurs(
                var_temps.get(),
                var_nb_ok.get(),
                var_nb_total.get()
            )

            database.create_result(
                nom,
                exo,
                date,
                duration,
                nb_ok,
                nb_total
            )

        except ValueError as erreur:

            messagebox.showerror(
                "Valeurs invalides",
                str(erreur),
                parent=window_affichage_resultats
            )

            return

        except database.mysql.connector.Error as erreur:

            messagebox.showerror(
                "Erreur MySQL",
                str(erreur),
                parent=window_affichage_resultats
            )

            return

        # Réinitialisation des champs
        var_pseudo.set("")
        var_exercice.set("")

        var_date.set(
            datetime.datetime.now().strftime(
                "%d.%m.%Y %H:%M:%S"
            )
        )

        var_temps.set("00:00:00")
        var_nb_ok.set("0")
        var_nb_total.set("0")

        # Actualisation du tableau
        voir_resultats()

        messagebox.showinfo(
            "Ajout",
            "Le résultat a bien été ajouté.",
            parent=window_affichage_resultats
        )

    # ----------------------------------------
    # READ : Afficher les résultats
    # ----------------------------------------

    def voir_resultats():

        # Suppression des anciens boutons
        for bouton in boutons_resultats:
            bouton.destroy()

        boutons_resultats.clear()

        canvas.delete("all")
        canvas_total.delete("all")

        canvas.yview_moveto(0)

        filtre_pseudo = pseudo.get().strip()
        filtre_exercice = exercice.get().strip()
        filtre_debut = date_debut.get().strip()
        filtre_fin = date_fin.get().strip()

        # Conversion des dates
        try:

            if filtre_debut != "":
                filtre_debut = datetime.datetime.strptime(
                    filtre_debut, "%d.%m.%Y"
                ).strftime("%Y-%m-%d")

            if filtre_fin != "":
                filtre_fin = datetime.datetime.strptime(
                    filtre_fin, "%d.%m.%Y"
                ).strftime("%Y-%m-%d")

        except ValueError:

            canvas.create_text(
                500, 30,
                text="Format de date attendu : JJ.MM.AAAA",
                fill="red",
                font=("Arial", 12)
            )

            return

        # Vérification des dates
        if filtre_debut and filtre_fin:

            if filtre_debut > filtre_fin:

                canvas.create_text(
                    500, 30,
                    text="La date de début dépasse la date de fin.",
                    fill="red",
                    font=("Arial", 12)
                )

                return

        # Récupération des résultats dans la BDD
        try:

            resultats = database.get_results(
                filtre_pseudo,
                filtre_exercice,
                filtre_debut,
                filtre_fin
            )

        except database.mysql.connector.Error as erreur:

            canvas.create_text(
                500, 30,
                text="Erreur MySQL : " + str(erreur),
                fill="red",
                font=("Arial", 12),
                width=950
            )

            return

        # Titres des colonnes
        titres = [
            "Élève",
            "Date heure",
            "Temps",
            "Exercice",
            "nb OK",
            "nb Total",
            "% réussi",
            "Modifier",
            "Supprimer"
        ]

        positions = [
            65, 205, 345, 460, 560,
            660, 790, 990, 1110
        ]

        for i in range(len(titres)):

            canvas.create_text(
                positions[i],
                15,
                text=titres[i],
                font=("Arial", 12)
            )

        y = 45

        nb_lignes = 0
        total_ok = 0
        total_questions = 0
        temps_total = 0

        # Parcours des résultats
        for resultat in resultats:

            id_resultat, nom, date, temps, exo, nb_ok, nb_total = resultat

            date_affichage = date.strftime(
                "%d.%m.%Y %H:%M:%S"
            )

            secondes = int(temps.total_seconds())

            heures = secondes // 3600
            minutes = secondes % 3600 // 60
            secondes = secondes % 60

            temps_affichage = (
                f"{heures:02d}:{minutes:02d}:{secondes:02d}"
            )

            valeurs = [
                nom,
                date_affichage,
                temps_affichage,
                exo,
                nb_ok,
                nb_total
            ]

            # Affichage des valeurs
            for i in range(len(valeurs)):

                canvas.create_text(
                    positions[i],
                    y,
                    text=valeurs[i],
                    font=("Arial", 11)
                )

            # Barre de réussite
            dessiner_barre(
                canvas,
                730,
                y,
                nb_ok,
                nb_total
            )

            # Bouton Modifier
            btn_modifier = tk.Button(
                canvas,
                text="Modifier",
                font=("Arial", 10),
                command=lambda r=resultat: modifier_resultat(*r)
            )

            canvas.create_window(
                990,
                y,
                window=btn_modifier
            )

            boutons_resultats.append(btn_modifier)

            # Bouton Supprimer
            btn_supprimer = tk.Button(
                canvas,
                text="Supprimer",
                font=("Arial", 10),
                command=lambda r=id_resultat: supprimer_resultat(r)
            )

            canvas.create_window(
                1110,
                y,
                window=btn_supprimer
            )

            boutons_resultats.append(btn_supprimer)

            # Calcul des totaux
            nb_lignes += 1
            total_ok += nb_ok
            total_questions += nb_total
            temps_total += temps.total_seconds()

            y += 32

        # Aucun résultat
        if nb_lignes == 0:

            canvas.create_text(
                500, 45,
                text="Aucun résultat trouvé",
                font=("Arial", 12)
            )

        # Défilement du canvas
        canvas.configure(
            scrollregion=(0, 0, l, max(370, y + 15))
        )

        canvas.yview_moveto(0)

        # Titres des totaux
        titres_total = [
            "NbLignes",
            "Temps total",
            "Nb OK",
            "Nb Total",
            "% Total"
        ]

        positions_total = [
            65, 205, 345, 480, 615
        ]

        valeurs_total = [
            nb_lignes,
            str(datetime.timedelta(
                seconds=int(temps_total)
            )),
            total_ok,
            total_questions
        ]

        # Affichage des titres
        for i in range(len(titres_total)):

            canvas_total.create_text(
                positions_total[i],
                15,
                text=titres_total[i],
                font=("Arial", 12)
            )

        # Affichage des totaux
        for i in range(len(valeurs_total)):

            canvas_total.create_text(
                positions_total[i],
                42,
                text=valeurs_total[i],
                font=("Arial", 11)
            )

        # Barre de réussite totale
        dessiner_barre(
            canvas_total,
            550,
            42,
            total_ok,
            total_questions
        )

    # ----------------------------------------
    # Bouton Voir résultats
    # ----------------------------------------

    btn_voir_resultats = tk.Button(
        frame_recherche,
        text="Voir résultats",
        font=("Arial", 12),
        command=voir_resultats
    )

    btn_voir_resultats.grid(
        row=1,
        column=0,
        columnspan=2,
        padx=10,
        pady=5,
        sticky="w"
    )

    # ----------------------------------------
    # Canvas principal
    # ----------------------------------------

    canvas = tk.Canvas(
        window_affichage_resultats,
        width=l,
        height=370,
        bg="#eeeeee",
        highlightthickness=0
    )

    canvas.grid(
        row=2,
        column=0,
        columnspan=8,
        padx=10,
        pady=5,
        sticky="nsew"
    )

    # Barre de défilement
    scrollbar = tk.Scrollbar(
        window_affichage_resultats,
        orient="vertical",
        command=canvas.yview
    )

    scrollbar.grid(
        row=2,
        column=8,
        sticky="ns",
        pady=5
    )

    canvas.configure(
        yscrollcommand=scrollbar.set
    )

    # ----------------------------------------
    # Tableau des totaux
    # ----------------------------------------

    lbl_total = tk.Label(
        window_affichage_resultats,
        text="Total",
        font=("Arial", 12),
        width=15
    )

    lbl_total.grid(
        row=3,
        column=0,
        columnspan=8,
        pady=5
    )

    canvas_total = tk.Canvas(
        window_affichage_resultats,
        width=l,
        height=60,
        bg="#eeeeee",
        highlightthickness=0
    )

    canvas_total.grid(
        row=4,
        column=0,
        columnspan=8,
        padx=10,
        pady=5,
        sticky="ew"
    )

    # ----------------------------------------
    # Colonne supplémentaire : Ajouter
    # ----------------------------------------

    frame_ajout = tk.Frame(
        window_affichage_resultats,
        bg="#eeeeee",
        width=280
    )

    frame_ajout.grid(
        row=2,
        column=9,
        rowspan=3,
        padx=10,
        pady=5,
        sticky="nsew"
    )

    # Titre de la colonne
    tk.Label(
        frame_ajout,
        text="AJOUTER UN RÉSULTAT",
        font=("Arial", 14),
        bg="#eeeeee"
    ).grid(row=0, column=0, padx=10, pady=10)

    # Élève
    tk.Label(
        frame_ajout,
        text="Élève :",
        font=("Arial", 12),
        bg="#eeeeee"
    ).grid(row=1, column=0, pady=3)

    entry_ajout_pseudo = tk.Entry(
        frame_ajout,
        textvariable=var_pseudo,
        font=("Arial", 12),
        width=24
    )

    entry_ajout_pseudo.grid(
        row=2, column=0, padx=10, pady=3
    )

    # Date heure
    tk.Label(
        frame_ajout,
        text="Date heure :",
        font=("Arial", 12),
        bg="#eeeeee"
    ).grid(row=3, column=0, pady=3)

    entry_ajout_date = tk.Entry(
        frame_ajout,
        textvariable=var_date,
        font=("Arial", 12),
        width=24
    )

    entry_ajout_date.grid(
        row=4, column=0, padx=10, pady=3
    )

    # Temps
    tk.Label(
        frame_ajout,
        text="Temps (HH:MM:SS) :",
        font=("Arial", 12),
        bg="#eeeeee"
    ).grid(row=5, column=0, pady=3)

    entry_ajout_temps = tk.Entry(
        frame_ajout,
        textvariable=var_temps,
        font=("Arial", 12),
        width=24
    )

    entry_ajout_temps.grid(
        row=6, column=0, padx=10, pady=3
    )

    # Exercice
    tk.Label(
        frame_ajout,
        text="Exercice :",
        font=("Arial", 12),
        bg="#eeeeee"
    ).grid(row=7, column=0, pady=3)

    entry_ajout_exercice = tk.Entry(
        frame_ajout,
        textvariable=var_exercice,
        font=("Arial", 12),
        width=24
    )

    entry_ajout_exercice.grid(
        row=8, column=0, padx=10, pady=3
    )

    # Nombre OK
    tk.Label(
        frame_ajout,
        text="Nb OK :",
        font=("Arial", 12),
        bg="#eeeeee"
    ).grid(row=9, column=0, pady=3)

    entry_ajout_nb_ok = tk.Entry(
        frame_ajout,
        textvariable=var_nb_ok,
        font=("Arial", 12),
        width=24
    )

    entry_ajout_nb_ok.grid(
        row=10, column=0, padx=10, pady=3
    )

    # Nombre total
    tk.Label(
        frame_ajout,
        text="Nb Total :",
        font=("Arial", 12),
        bg="#eeeeee"
    ).grid(row=11, column=0, pady=3)

    entry_ajout_nb_total = tk.Entry(
        frame_ajout,
        textvariable=var_nb_total,
        font=("Arial", 12),
        width=24
    )

    entry_ajout_nb_total.grid(
        row=12, column=0, padx=10, pady=3
    )

    # Bouton Ajouter
    btn_ajouter = tk.Button(
        frame_ajout,
        text="Ajouter le résultat",
        font=("Arial", 12),
        command=ajouter_resultat
    )

    btn_ajouter.grid(
        row=13,
        column=0,
        padx=10,
        pady=15
    )

    # Redimensionnement
    frame_ajout.grid_columnconfigure(0, weight=1)

    window_affichage_resultats.grid_columnconfigure(
        7, weight=1
    )

    window_affichage_resultats.grid_rowconfigure(
        2, weight=1
    )

    # Affichage des résultats au démarrage
    voir_resultats()