import sqlite3

DB_NAME = "database1.db"

def add_title_column():
    try:
        with sqlite3.connect(DB_NAME) as conn:
            # كنحاولو نزيدو الخانة title
            conn.execute("ALTER TABLE events ADD COLUMN title TEXT DEFAULT 'Rendez-vous'")
            print("✅ Succès : Colonne 'title' ajoutée !")
    except Exception as e:
        print(f"⚠️ Info : {e}")

if __name__ == "__main__":
    add_title_column()