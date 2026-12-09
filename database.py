"""MySQL persistence layer. All user values use parameterized SQL."""
import mysql.connector
from mysql.connector import Error


def get_connection(config):
    return mysql.connector.connect(
        host=config["MYSQL_HOST"],
        port=config["MYSQL_PORT"],
        database=config["MYSQL_DATABASE"],
        user=config["MYSQL_USER"],
        password=config["MYSQL_PASSWORD"],
        connection_timeout=config["MYSQL_CONNECT_TIMEOUT"],
        charset="utf8mb4",
    )


def initialize_database(config):
    connection = get_connection(config)
    try:
        cursor = connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                source_text TEXT NOT NULL,
                target_language VARCHAR(16) NOT NULL,
                translated_text TEXT NOT NULL,
                emotion VARCHAR(32) NOT NULL,
                confidence DECIMAL(7,6) NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                INDEX idx_analysis_created_at (created_at),
                INDEX idx_analysis_emotion (emotion)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
              COLLATE=utf8mb4_unicode_ci
        """)
        connection.commit()
    finally:
        connection.close()


def save_analysis(config, source_text, target_language, translated_text,
                  emotion, confidence):
    initialize_database(config)
    connection = get_connection(config)
    try:
        cursor = connection.cursor()
        cursor.execute(
            """INSERT INTO analysis_history
               (source_text, target_language, translated_text, emotion, confidence)
               VALUES (%s, %s, %s, %s, %s)""",
            (source_text, target_language, translated_text, emotion, confidence),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def get_recent_history(config, limit=10):
    initialize_database(config)
    connection = get_connection(config)
    try:
        cursor = connection.cursor(dictionary=True)
        # LIMIT is an internally clamped integer, never user-provided SQL.
        safe_limit = max(1, min(int(limit), 50))
        cursor.execute(
            """SELECT id, source_text, target_language, translated_text,
                      emotion, confidence, created_at
               FROM analysis_history
               ORDER BY created_at DESC, id DESC
               LIMIT %s""",
            (safe_limit,),
        )
        return cursor.fetchall()
    finally:
        connection.close()
