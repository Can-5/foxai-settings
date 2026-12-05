"""Veritabanı katmanı: profiller ve ayarlar (SQLite). Hesap/kimlik doğrulama kaldırıldı."""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

DB_PATH = Path.home() / ".local" / "share" / "foxai-settings" / "settings.db"


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Tabloları oluşturur (idempotent). Mevcut accounts tablosunu yok sayar."""
    conn = _connect()
    try:
        conn.executescript(
            """
            -- Eski accounts tablosunu temizle (varsa)
            DROP TABLE IF EXISTS accounts;

            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                avatar_color TEXT NOT NULL DEFAULT '#007aff',
                is_default INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                profile_id INTEGER NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                UNIQUE(profile_id, key),
                FOREIGN KEY(profile_id) REFERENCES profiles(id)
            );

            CREATE INDEX IF NOT EXISTS idx_settings_profile_key
                ON settings(profile_id, key);

            -- İlk çalıştırmada varsayılan profili garanti et
            INSERT OR IGNORE INTO profiles (id, name, avatar_color, is_default, created_at)
            VALUES (1, 'Bana Özel', '#007aff', 1, datetime('now'));
            """
        )
        conn.commit()
    finally:
        conn.close()


def get_profiles() -> list[dict[str, Any]]:
    """Tüm profilleri döndürür (account_id filtresi kaldırıldı)."""
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT * FROM profiles ORDER BY is_default DESC, name"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def create_profile(name: str, avatar_color: str) -> int:
    """Yeni profil oluşturur ve varsayılan yapar."""
    conn = _connect()
    try:
        # Eski varsayılanı kaldır
        conn.execute("UPDATE profiles SET is_default = 0")
        cur = conn.execute(
            "INSERT INTO profiles (name, avatar_color, is_default, created_at) "
            "VALUES (?, ?, 1, ?)",
            (name, avatar_color, datetime.utcnow().isoformat()),
        )
        pid = cur.lastrowid
        conn.commit()
        return pid
    finally:
        conn.close()


def set_default_profile(profile_id: int) -> None:
    """Profili varsayılan olarak işaretler."""
    conn = _connect()
    try:
        conn.execute("UPDATE profiles SET is_default = 0")
        conn.execute(
            "UPDATE profiles SET is_default = 1 WHERE id = ?", (profile_id,)
        )
        conn.commit()
    finally:
        conn.close()


def delete_profile(profile_id: int) -> None:
    """Profili silir (en az bir profil kalmalı)."""
    conn = _connect()
    try:
        conn.execute("DELETE FROM profiles WHERE id = ?", (profile_id,))
        conn.commit()
    finally:
        conn.close()


def get_setting(profile_id: int, key: str, default: Any = None) -> Any:
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT value FROM settings WHERE profile_id = ? AND key = ?",
            (profile_id, key),
        ).fetchone()
        if row is None:
            return default
        try:
            return json.loads(row["value"])
        except (json.JSONDecodeError, TypeError):
            return row["value"]
    finally:
        conn.close()


def set_setting(profile_id: int, key: str, value: Any) -> None:
    conn = _connect()
    try:
        payload = json.dumps(value, ensure_ascii=False)
        now = datetime.utcnow().isoformat()
        conn.execute(
            "INSERT INTO settings (profile_id, key, value, updated_at) "
            "VALUES (?, ?, ?, ?) "
            "ON CONFLICT(profile_id, key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
            (profile_id, key, payload, now),
        )
        conn.commit()
    finally:
        conn.close()


def load_all_settings(profile_id: int) -> dict[str, Any]:
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT key, value FROM settings WHERE profile_id = ?", (profile_id,)
        ).fetchall()
        out: dict[str, Any] = {}
        for r in rows:
            try:
                out[r["key"]] = json.loads(r["value"])
            except (json.JSONDecodeError, TypeError):
                out[r["key"]] = r["value"]
        return out
    finally:
        conn.close()