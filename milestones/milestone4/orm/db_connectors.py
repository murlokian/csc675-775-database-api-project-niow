import mysql.connector
from mysql.connector import pooling
from dotenv import load_dotenv
import os

load_dotenv()

# GRADER NOTE - using MySQL v9.6

# Load environment variables from .env file

class MySQL:
    _pool = None

    @classmethod
    def _get_pool(cls):
        """
        Creates the connection pool once and reuses it.
        Called internally by instance() on first use.
        """
        if cls._pool is None:
            try:
                cls._pool = pooling.MySQLConnectionPool(
                    pool_name="foodfight_pool",
                    pool_size=5,
                    pool_reset_session=True,
                    host=os.getenv("DB_HOST"),
                    user=os.getenv("DB_USER"),
                    password=os.getenv("DB_PASSWORD"),
                    database=os.getenv("DB_NAME"),
                    # autocommit=True
                )
            except mysql.connector.Error as e:
                raise RuntimeError(f"Failed to create connection pool: {e}")

        return cls._pool

    @staticmethod
    def instance():
        """
        Returns a connection from the pool and a cursor.
        The connection must still be closed after use — returning
        it to the pool rather than destroying it.

        Returns:
            tuple: (connection, cursor) where:
                - connection is mysql.connector connection object
                - cursor is a cursor object to execute SQL queries

        Raises:
            RuntimeError: If a connection cannot be obtained from the pool.
        """
        try:
            connection = MySQL._get_pool().get_connection()
        except mysql.connector.Error as e:
            raise RuntimeError(f"Failed to get connection from pool: {e}")

        cursor = connection.cursor(dictionary=True)
        return connection, cursor