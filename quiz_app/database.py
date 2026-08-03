"""MySQL configuration, schema setup, and database connection helpers."""
from __future__ import annotations

import os
from contextlib import contextmanager

import mysql.connector


DB_CONFIG = {
    # Local MySQL server details; environment values can replace these defaults.
    "host": os.getenv("QUIZPRO_MYSQL_HOST", "localhost"),
    "port": int(os.getenv("QUIZPRO_MYSQL_PORT", "3306")),
    "user": os.getenv("QUIZPRO_MYSQL_USER", "root"),
    # Environment variables override these local-development defaults.
    "password": os.getenv("QUIZPRO_MYSQL_PASSWORD", "Root@123"),
    "database": os.getenv("QUIZPRO_MYSQL_DATABASE", "sampleproject"),
}


class Database:
    """Owns MySQL setup and returns short-lived connections for services."""

    def setup(self) -> None:
        """Create the database and tables once, without inserting application data."""
        # Connect without a database first, because it may not exist yet.
        server = mysql.connector.connect(**{key: value for key, value in DB_CONFIG.items() if key != "database"})
        try:
            cursor = server.cursor()
            # utf8mb4 supports normal text as well as all Unicode characters.
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_CONFIG['database']}` CHARACTER SET utf8mb4")
            server.commit()
            cursor.close()
        finally:
            server.close()


    @contextmanager
    def connection(self, dictionary: bool = False):
        """Yield a MySQL connection and always close it after use."""
        connection = mysql.connector.connect(**DB_CONFIG)
        try:
            yield connection
        finally:
            connection.close()

    @contextmanager
    def cursor(self, dictionary: bool = False):
        """Yield a transaction cursor; commit successful writes and roll back failures."""
        with self.connection() as connection:
            cursor = connection.cursor(dictionary=dictionary)
            try:
                yield connection, cursor
                connection.commit()
            except Exception:
                connection.rollback()
                raise
            finally:
                cursor.close()
