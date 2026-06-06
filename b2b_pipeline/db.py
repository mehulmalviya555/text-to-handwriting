import sqlite3
import os

DB_PATH = 'leads.db'

def get_connection(db_path=DB_PATH):
    return sqlite3.connect(db_path)

def initialize_database(db_path=DB_PATH):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            website_url TEXT,
            phone TEXT,
            email TEXT NOT NULL,
            lead_status TEXT DEFAULT 'Pending Review'
        )
    """)
    conn.commit()
    conn.close()

def add_lead(company_name, email, website_url=None, phone=None, lead_status='Pending Review', db_path=DB_PATH):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO leads (company_name, website_url, phone, email, lead_status)
        VALUES (?, ?, ?, ?, ?)
    """, (company_name, website_url, phone, email, lead_status))
    conn.commit()
    lead_id = cursor.lastrowid
    conn.close()
    return lead_id

def get_recipient_emails(db_path=DB_PATH):
    conn = get_connection(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT email FROM leads WHERE email IS NOT NULL")
    emails = [row[0] for row in cursor.fetchall()]
    conn.close()
    return emails

if __name__ == '__main__':
    initialize_database()
