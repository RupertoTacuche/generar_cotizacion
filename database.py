import sqlite3
import json
from datetime import datetime

DB_NAME = "cotizaciones.db"

def init_db():
    """Inicializa la base de datos SQLite y crea la tabla si no existe."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cotizaciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            folio TEXT NOT NULL,
            fecha TEXT NOT NULL,
            cliente TEXT NOT NULL,
            telefono TEXT,
            items_json TEXT NOT NULL,
            total REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def obtener_siguiente_folio():
    """Calcula el folio consecutivo automáticamente (ej. COT-001, COT-002)."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM cotizaciones")
    total_registros = cursor.fetchone()[0]
    conn.close()
    
    siguiente_numero = total_registros + 1
    return f"COT-{siguiente_numero:03d}"

def guardar_cotizacion(folio, cliente, telefono, items, total):
    """Guarda los detalles de la cotización en la base de datos."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    items_json = json.dumps(items, ensure_ascii=False)
    
    cursor.execute("""
        INSERT INTO cotizaciones (folio, fecha, cliente, telefono, items_json, total)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (folio, fecha_actual, cliente, telefono, items_json, total))
    
    conn.commit()
    conn.close()

def obtener_historial():
    """Recupera el historial de cotizaciones guardadas."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT folio, fecha, cliente, total FROM cotizaciones ORDER BY id DESC")
    registros = cursor.fetchall()
    conn.close()
    return registros