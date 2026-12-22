"""La base de données de ShopVuln (SQLite)."""
import os
import secrets
import sqlite3
from pathlib import Path

from werkzeug.security import generate_password_hash

DB_FILE = Path(os.environ.get("SHOPVULN_DATA", "/data")) / "shop.db"

SCHEMA = """
CREATE TABLE users(id INTEGER PRIMARY KEY, username TEXT, password_hash TEXT, role TEXT, email TEXT);
CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, description TEXT, price REAL);
CREATE TABLE orders(id INTEGER PRIMARY KEY, user_id INTEGER, product_id INTEGER, quantity INTEGER, address TEXT);
CREATE TABLE reviews(id INTEGER PRIMARY KEY, product_id INTEGER, author TEXT, comment TEXT);
CREATE TABLE sessions(id INTEGER PRIMARY KEY, user_id INTEGER);
"""

USERS = [
    ("alice", "alice123", "customer", "alice@example.org"),
    ("bob", "bob456", "customer", "bob@example.org"),
    ("admin", secrets.token_hex(12), "admin", "admin@example.org"),  # change à chaque démarrage
]

PRODUCTS = [
    ("Clavier mécanique", "Touches rétroéclairées, disposition AZERTY.", 89.90),
    ("Souris sans fil", "Autonomie de 12 mois, 3 boutons.", 29.50),
    ("Écran 27 pouces", "Dalle mate, réglable en hauteur.", 249.00),
    ("Webcam HD", "Image 1080p, micro intégré.", 59.00),
]

# utilisateur, produit, quantité, adresse de livraison
ORDERS = [
    (1, 1, 1, "12 rue des Lilas, 69003 Lyon"),
    (2, 3, 1, "8 avenue Foch, 75116 Paris"),
    (1, 2, 2, "12 rue des Lilas, 69003 Lyon"),
    (2, 4, 1, "8 avenue Foch, 75116 Paris"),
]

REVIEWS = [(1, "bob", "Très bon clavier, je recommande.")]


def connect():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def create_if_missing():
    if DB_FILE.exists():
        return
    DB_FILE.parent.mkdir(parents=True, exist_ok=True)
    conn = connect()
    conn.executescript(SCHEMA)
    for username, password, role, email in USERS:
        password_hash = generate_password_hash(password)
        conn.execute("INSERT INTO users(username, password_hash, role, email) VALUES (?, ?, ?, ?)",
                     (username, password_hash, role, email))
    conn.executemany("INSERT INTO products(name, description, price) VALUES (?, ?, ?)", PRODUCTS)
    conn.executemany("INSERT INTO orders(user_id, product_id, quantity, address) VALUES (?, ?, ?, ?)", ORDERS)
    conn.executemany("INSERT INTO reviews(product_id, author, comment) VALUES (?, ?, ?)", REVIEWS)
    conn.execute("INSERT INTO sessions(id, user_id) VALUES (1000, 2)")
    conn.commit()
    conn.close()
