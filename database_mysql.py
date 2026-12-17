import mysql.connector
from mysql.connector import Error

# Configuration MySQL
CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "em_hsolar"
}


def connecter():
    try:
        connexion = mysql.connector.connect(**CONFIG)
        return connexion
    except Error as erreur:
        print("Erreur de connexion MySQL :", erreur)
        return None


def creer_base():
    try:
        connexion = mysql.connector.connect(
            host="localhost",
            user="root",
            password=""
        )
        curseur = connexion.cursor()
        curseur.execute(
            "CREATE DATABASE IF NOT EXISTS em_hsolar"
        )
        curseur.close()
        connexion.close()
        print("Base MySQL EM-HSolar créée avec succès !")
        return True
    except Error as erreur:
        print("Erreur de création :", erreur)
        return False


def creer_tables():
    connexion = connecter()

    if connexion is None:
        return

    curseur = connexion.cursor()

    tables = [
        """
        CREATE TABLE IF NOT EXISTS utilisateurs (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nom VARCHAR(100) NOT NULL,
            email VARCHAR(150) UNIQUE NOT NULL,
            mot_de_passe VARCHAR(255) NOT NULL,
            role VARCHAR(50) DEFAULT 'utilisateur'
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS equipements (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nom VARCHAR(150) NOT NULL,
            quantite INT NOT NULL,
            puissance VARCHAR(100),
            categorie VARCHAR(100),
            etat VARCHAR(50) DEFAULT 'Disponible'
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS simulations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            intensite_soleil FLOAT,
            meteo VARCHAR(50),
            production FLOAT,
            date_simulation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS productions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            energie FLOAT NOT NULL,
            date_production TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS rapports (
            id INT AUTO_INCREMENT PRIMARY KEY,
            titre VARCHAR(200) NOT NULL,
            contenu TEXT,
            date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    ]

    try:
        for table in tables:
            curseur.execute(table)

        connexion.commit()
        print("Toutes les tables MySQL sont créées !")

    except Error as erreur:
        print("Erreur lors de la création des tables :", erreur)

    finally:
        curseur.close()
        connexion.close()


if __name__ == "__main__":
    if creer_base():
        creer_tables()