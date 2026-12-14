
import mysql.connector

from database.connection import get_connection


class AuthRepositoryError(Exception):
    """Raised when an authentication database operation fails."""
    pass


class AuthRepository:

    def get_user_by_email(self, email):

        connection = get_connection()

        if connection is None:
            raise AuthRepositoryError(
                "Unable to connect to the database."
            )

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT
                    user_id,
                    full_name,
                    email,
                    password_hash,
                    role,
                    degree,
                    graduation_year
                FROM users
                WHERE email = %s
            """

            cursor.execute(query, (email,))

            return cursor.fetchone()

        except Exception as error:
            raise AuthRepositoryError(
                "Unable to retrieve account."
            ) from error

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def create_user(
        self,
        full_name,
        email,
        password_hash,
        degree,
        graduation_year
    ):

        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                INSERT INTO users
                (
                    full_name,
                    email,
                    password_hash,
                    degree,
                    graduation_year
                )
                VALUES (%s, %s, %s, %s, %s)
            """

            values = (
                full_name,
                email,
                password_hash,
                degree,
                graduation_year
            )

            cursor.execute(query, values)
            connection.commit()

            return cursor.lastrowid

        except mysql.connector.Error as error:

            connection.rollback()

            if error.errno == 1062:
                print("An account with this email already exists.")
            else:
                print("Database error during registration:", error)

            return False

        except Exception as error:

            connection.rollback()
            print("Unexpected registration error:", error)

            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def set_password_for_existing_user(
        self,
        user_id,
        password_hash
    ):

        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                UPDATE users
                SET password_hash = %s
                WHERE user_id = %s
                AND password_hash IS NULL
            """

            cursor.execute(
                query,
                (password_hash, user_id)
            )

            connection.commit()

            return cursor.rowcount > 0

        except Exception as error:

            connection.rollback()
            print("Error setting existing account password:", error)

            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()
