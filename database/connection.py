
import mysql.connector
from config import DB_CONFIG


def get_connection():
    connection = None
    connected = False

    try:
        connection = mysql.connector.connect(**DB_CONFIG)

        if connection.is_connected():
            connected = True
            return connection

        print("Database connection could not be established.")

    except mysql.connector.Error as error:
        print("Database connection failed:", error)

    finally:
        # Close the connection if it was created but not successfully returned.
        if connection is not None and not connected:
            try:
                connection.close()
            except mysql.connector.Error:
                pass

    return None
