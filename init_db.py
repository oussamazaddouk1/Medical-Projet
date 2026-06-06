import sqlite3

DB_NAME = 'Clinque'
def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()

        # Table Users (Super Admin, Toba, Patients)
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS users
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           username
                           TEXT
                           UNIQUE
                           NOT
                           NULL,
                           password
                           TEXT
                           NOT
                           NULL,
                           role
                           TEXT
                           NOT
                           NULL
                       )
                       ''')

        # Table Events (Rendez-vous)
        # Zidna 'doctor_id' bach n3rfou had RDV m3a mn
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS events
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           title
                           TEXT,
                           start_time
                           TEXT,
                           user_id
                           INTEGER, -- Patient
                           doctor_id
                           INTEGER, -- Médecin
                           FOREIGN
                           KEY
                       (
                           user_id
                       ) REFERENCES users
                       (
                           id
                       ),
                           FOREIGN KEY
                       (
                           doctor_id
                       ) REFERENCES users
                       (
                           id
                       )
                           )
                       ''')

        # Table Contacts (Pour les médecins)
        cursor.execute('''
                       CREATE TABLE IF NOT EXISTS contacts
                       (
                           id
                           INTEGER
                           PRIMARY
                           KEY
                           AUTOINCREMENT,
                           nom
                           TEXT
                           NOT
                           NULL,
                           telephone
                           TEXT,
                           email
                           TEXT,
                           doctor_id
                           INTEGER,
                           FOREIGN
                           KEY
                       (
                           doctor_id
                       ) REFERENCES users
                       (
                           id
                       )
                           )
                       ''')

        # Création des comptes par défaut (Ila makauoch)
        try:
            # Super Admin
            cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                           ('Directeur', '123', 'super_admin'))
            # Un Médecin pour tester
            cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                           ('Dr.Alami', '123', 'admin'))
            # Un Patient pour tester
            cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                           ('Ahmed', '123', 'patient'))
        except:
            pass  # Déjà kaynin

        print("✅ Base de données prête !")


if __name__ == '__main__':
    init_db()