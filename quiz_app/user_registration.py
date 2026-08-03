"""Registration and login service backed by MySQL users table."""
from __future__ import annotations

import hashlib
import re

import mysql.connector

from database import Database


class AuthService:
    """Owns user validation and authentication database operations."""
    def __init__(self, database: Database):
        """Receive the shared database gateway from application startup."""
        self.database = database

    @staticmethod
    def validate(name: str, email: str, password: str) -> str | None:
        """Return a user-friendly validation message, or None when valid."""
        if not name:
            return "Enter your name."
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return "Enter a valid email address."
        if len(password) < 8:
            return "Password must contain at least 8 characters."
        return None

    @staticmethod
    def password_hash(password: str) -> str:
        """Create the password value stored in the users table."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def register(self, name: str, email: str, password: str) -> tuple[bool, str]:
        """Validate and create a user while preventing duplicate emails."""
        error = self.validate(name, email, password)
        if error:
            return False, error
        try:
            with self.database.cursor() as (_, cursor):
                cursor.execute("INSERT INTO users(name,email,password_hash) VALUES(%s,%s,%s)", (name, email.lower(), self.password_hash(password)))
        except mysql.connector.IntegrityError:
            return False, "This email is already registered."
        return True, "Account created. Please sign in."

    def login(self, email: str, password: str) -> dict | None:
        """Return the signed-in user record when the credentials match."""
        with self.database.cursor(dictionary=True) as (_, cursor):
            cursor.execute("SELECT id,name,email,joined_at FROM users WHERE email=%s AND password_hash=%s", (email.lower(), self.password_hash(password)))
            return cursor.fetchone()
