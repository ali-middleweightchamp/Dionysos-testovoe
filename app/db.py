import os
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    sku TEXT NOT NULL PRIMARY KEY,
    name TEXT NOT NULL,
    qty INTEGER NOT NULL DEFAULT 0 CHECK (qty >= 0)
);

CREATE TABLE IF NOT EXISTS movements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT NOT NULL REFERENCES products(sku) ON DELETE RESTRICT,
    type TEXT NOT NULL CHECK (type IN ('receive', 'ship')),
    qty INTEGER NOT NULL CHECK (qty > 0),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

def connect() -> sqlite3.Connection:
    # Берем путь к базе из настроек системы (DB_PATH), если их нет — создаем файл warehouse.db в текущей папке
    path = os.getenv("DB_PATH", "warehouse.db") 
    
    # Открываем файл базы и разрешаем обращаться к ней из разных потоков (нужно для веб-серверов)
    conn = sqlite3.connect(path, check_same_thread=False) 
        
    # Возвращаем строки в виде «словарей», чтобы обращаться к полям по именам (row["name"]), а не по номерам
    conn.row_factory = sqlite3.Row

    # Включаем проверку внешних ключей (в SQLite она по умолчанию выключена)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db() -> None:
    conn = connect()
    try:
        conn.executescript(SCHEMA)
    finally:
        conn.close()


def get_db():
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()
    


