import sqlite3
import os
from datetime import datetime

DB_PATH = "hodex_memory.db"

def init_db():
    """Veritabanını ve gerekli tabloları oluşturur."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Hafıza tablosu: Kullanıcının hatırlanmasını istediği bilgiler (Örn: "Benim kahve tercihim şekersiz")
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            content TEXT,
            timestamp TEXT
        )
    """)
    
    # Takvim / Notlar tablosu: Belirli tarihlere atanmış notlar veya hatırlatıcılar
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS calendar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_date TEXT,
            event_time TEXT,
            description TEXT,
            created_at TEXT
        )
    """)
    
    # İletişim rehberi tablosu
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            platform TEXT,
            contact_info TEXT
        )
    """)
    
    conn.commit()
    conn.close()

def save_memory(category, content):
    """Kullanıcı hakkında veya genel bir bilgiyi kalıcı hafızaya kaydeder."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO memory (category, content, timestamp) VALUES (?, ?, ?)",
        (category, content, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

def get_all_memories():
    """Hafızadaki tüm bilgileri getirir."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT category, content, timestamp FROM memory ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [{"category": r[0], "content": r[1], "timestamp": r[2]} for r in rows]

def delete_memory(content_query):
    """Hafızadan bilgi siler."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM memory WHERE content LIKE ?", ('%' + content_query + '%',))
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return deleted > 0

def add_calendar_event(event_date, event_time, description):
    """Takvime yeni bir not/etkinlik ekler."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO calendar (event_date, event_time, description, created_at) VALUES (?, ?, ?, ?)",
        (event_date, event_time, description, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()

def get_calendar_events(specific_date=None):
    """Belirli bir tarihteki veya tüm takvim notlarını getirir."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    if specific_date:
        cursor.execute("SELECT event_date, event_time, description FROM calendar WHERE event_date = ? ORDER BY event_time", (specific_date,))
    else:
        cursor.execute("SELECT event_date, event_time, description FROM calendar ORDER BY event_date, event_time")
    rows = cursor.fetchall()
    conn.close()
    return [{"date": r[0], "time": r[1], "description": r[2]} for r in rows]

# Başlangıçta veritabanını hazırla
init_db()
