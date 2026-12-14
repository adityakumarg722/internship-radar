
import mysql.connector
from database.connection import get_connection


class UserRepository:

    def create_user(self, full_name, email, degree, graduation_year):
        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                INSERT INTO users
                (full_name, email, degree, graduation_year)
                VALUES (%s, %s, %s, %s)
            """

            values = (full_name, email, degree, graduation_year)

            cursor.execute(query, values)
            connection.commit()

            return cursor.lastrowid

        except mysql.connector.Error as error:
            connection.rollback()

            if error.errno == 1062:
                print("A user with this email already exists.")
            else:
                print("Database error creating user:", error)

            return False

        except Exception as error:
            connection.rollback()
            print("Unexpected error creating user:", error)
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def get_user_by_email(self, email):
        connection = get_connection()

        if connection is None:
            return None

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT *
                FROM users
                WHERE email = %s
            """

            cursor.execute(query, (email,))
            return cursor.fetchone()

        except Exception as error:
            print("Error retrieving user:", error)
            return None

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def get_all_users(self):
        connection = get_connection()

        if connection is None:
            return []

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = "SELECT * FROM users"

            cursor.execute(query)
            return cursor.fetchall()

        except Exception as error:
            print("Error retrieving users:", error)
            return []

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def update_user(self, user_id, full_name, degree, graduation_year):
        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                UPDATE users
                SET full_name = %s,
                    degree = %s,
                    graduation_year = %s
                WHERE user_id = %s
            """

            values = (full_name, degree, graduation_year, user_id)

            cursor.execute(query, values)
            connection.commit()

            return cursor.rowcount > 0

        except Exception as error:
            connection.rollback()
            print("Error updating user:", error)
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def delete_user(self, user_id):
        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                DELETE FROM users
                WHERE user_id = %s
            """

            cursor.execute(query, (user_id,))
            connection.commit()

            return cursor.rowcount > 0

        except Exception as error:
            connection.rollback()
            print("Error deleting user:", error)
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def get_user_by_id(self, user_id):
        connection = get_connection()

        if connection is None:
            return None

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT
                    user_id,
                    full_name,
                    email,
                    role,
                    degree,
                    graduation_year,
                    created_at
                FROM users
                WHERE user_id = %s
            """

            cursor.execute(query, (user_id,))
            return cursor.fetchone()

        except Exception as error:
            print("Error retrieving user:", error)
            return None

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()
