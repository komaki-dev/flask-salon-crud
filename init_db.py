import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

def init_db():
    con = sqlite3.connect("salon_db")
    c =con.cursor()
    c.execute('''
CREATE TABLE IF NOT EXISTS users(
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              username TEXT NOT NULL,
              password TEXT NOT NULL,
              email TEXT,
              phone TEXT,
              role TEXT
              )
            ''')
    
    c.execute('''
CREATE TABLE IF NOT EXISTS reservations(
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              user_id INTEGER,
              date TEXT NOT NULL,
              time TEXT NOT NULL,
              menu_id INTEGER NOT NULL,
              created_at TEXT,
              is_cancelled INTEGER DEFAULT 0,
              cancelled_at TEXT,
              FOREIGN KEY (user_id) REFERENCES users(id),
              FOREIGN KEY (menu_id) REFERENCES menus(id)

               )
              ''')
    

    c.execute('''
CREATE TABLE IF NOT EXISTS menus(
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              name TEXT,
              duration INTEGER
              )''')
    
    hashed_pw = generate_password_hash("adminpass")
    c.execute("SELECT * FROM users WHERE username = ?", ("admin",))
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password, role) VALUES (?,?,?)",("admin", hashed_pw,"admin"))
        con.commit()
        con.close


if __name__ == "__main__":
    init_db()