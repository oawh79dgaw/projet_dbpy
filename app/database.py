import mysql.connector
from datetime import datetime

def open_db():
    return mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password="root",
        database="braintraining",
        buffered=True,
        autocommit=True
    )

db_connection = open_db()

def get_excercice(name):

    query = "SELECT id FROM excercices WHERE name = %s"

    cursor = db_connection.cursor()

    try:

        cursor.execute(query, (name,))
        row = cursor.fetchone()

        if row is None:
            raise ValueError("Cet exercice n'existe pas.")

        return row[0]

    finally:
        cursor.close()


def save_result(username, excercice_id, start_date, nb_try, nb_ok):

    date = datetime.now()
    duration = date - start_date

    print(username, excercice_id, date, nb_try, nb_ok)

    query = """
        INSERT INTO results
        (username, excercice_id, date, duration, nb_try, nb_ok)
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    cursor = db_connection.cursor()

    try:

        cursor.execute(
            query,
            (
                username,
                excercice_id,
                date,
                duration,
                nb_try,
                nb_ok
            )
        )
        return True
    finally:
        cursor.close()

def get_results(pseudo="", exercice="", date_debut="", date_fin=""):

    query = """
        SELECT results.id,
               results.username,
               results.date,
               results.duration,
               excercices.name,
               results.nb_ok,
               results.nb_try
        FROM results
        INNER JOIN excercices
        ON results.excercice_id = excercices.id
        WHERE 1 = 1
    """

    params = []

    if pseudo != "":
        query += " AND results.username = %s"
        params.append(pseudo)

    if exercice != "":
        query += " AND excercices.name = %s"
        params.append(exercice)

    if date_debut != "":
        query += " AND DATE(results.date) >= %s"
        params.append(date_debut)

    if date_fin != "":
        query += " AND DATE(results.date) <= %s"
        params.append(date_fin)

    query += " ORDER BY results.date ASC, results.id ASC"

    cursor = db_connection.cursor()
    try:
        cursor.execute(query, tuple(params))
        return cursor.fetchall()
    finally:
        cursor.close()

def delete_result(id_resultat):
    query = """
        DELETE FROM results
        WHERE id = %s
    """

    cursor = db_connection.cursor()
    try:
        cursor.execute(query, (id_resultat,))
        return True
    finally:
        cursor.close()

def update_result(id_resultat, duration, nb_ok, nb_total):
    query = """
        UPDATE results
        SET duration = %s,
            nb_ok = %s,
            nb_try = %s
        WHERE id = %s
    """
    cursor = db_connection.cursor()
    try:
        cursor.execute(query, (duration, nb_ok, nb_total, id_resultat))
        return True
    finally:
        cursor.close()

def create_result(username, exercice, date, duration, nb_ok, nb_total):

    excercice_id = get_excercice(exercice)

    query = """
        INSERT INTO results
        (
            username,
            excercice_id,
            date,
            duration,
            nb_try,
            nb_ok
        )
        VALUES (%s, %s, %s, %s, %s, %s)
    """

    cursor = db_connection.cursor()
    try:
        cursor.execute(query, (username, excercice_id, date,duration, nb_total, nb_ok))
        return True
    finally:
        cursor.close()