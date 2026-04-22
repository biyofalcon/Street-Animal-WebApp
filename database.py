import sqlite3
import pandas as pd

def init_db():
    conn = sqlite3.connect('animals.db')
    c = conn.cursor()
    # Animals Table with all necessary columns
    c.execute('''
        CREATE TABLE IF NOT EXISTS animals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            species TEXT,
            breed TEXT,
            description TEXT,
            location TEXT,
            needs TEXT,
            contact_name TEXT,
            contact_phone TEXT,
            photo_path TEXT,
            status TEXT DEFAULT 'Reported',
            report_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    # Volunteers Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS volunteers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT,
            availability TEXT,
            interest TEXT,
            resume_path TEXT,
            reference_path TEXT,
            submit_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def add_animal(name, species, breed, description, location, needs, c_name, c_phone, photo_path):
    conn = sqlite3.connect('animals.db')
    c = conn.cursor()
    query = '''INSERT INTO animals 
               (name, species, breed, description, location, needs, contact_name, contact_phone, photo_path) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)'''
    c.execute(query, (name, species, breed, description, location, needs, c_name, c_phone, photo_path))
    conn.commit()
    conn.close()

def get_animals(status=None):
    conn = sqlite3.connect('animals.db')
    if status:
        # Burada status'un 'Saved' olarak sorgulandığından emin ol
        query = "SELECT * FROM animals WHERE status = ?"
        df = pd.read_sql_query(query, conn, params=(status,))
    else:
        query = "SELECT * FROM animals"
        df = pd.read_sql_query(query, conn)
    conn.close()
    return df

def update_status(animal_id, new_status):
    conn = sqlite3.connect('animals.db')
    c = conn.cursor()
    c.execute('UPDATE animals SET status = ? WHERE id = ?', (new_status, animal_id))
    conn.commit()
    conn.close()

def add_volunteer(name, phone, email, availability, interest, resume, reference):
    conn = sqlite3.connect('animals.db')
    c = conn.cursor()
    query = '''INSERT INTO volunteers 
               (name, phone, email, availability, interest, resume_path, reference_path) 
               VALUES (?, ?, ?, ?, ?, ?, ?)'''
    c.execute(query, (name, phone, email, availability, interest, resume, reference))
    conn.commit()
    conn.close()

def get_stats():
    conn = sqlite3.connect('animals.db')
    c = conn.cursor()
    
    # Count animals in care (Reported)
    c.execute("SELECT COUNT(*) FROM animals WHERE status = 'Reported'")
    in_care = c.fetchone()[0]
    
    # Count saved animals
    c.execute("SELECT COUNT(*) FROM animals WHERE status = 'Saved'")
    saved = c.fetchone()[0]
    
    # Count volunteers
    c.execute("SELECT COUNT(*) FROM volunteers")
    volunteers = c.fetchone()[0]
    
    conn.close()
    return in_care, volunteers, saved