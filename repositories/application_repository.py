import mysql.connector
from database.connection import get_connection


class ApplicationRepository:

    def add_application(self, user_id, internship_id, status="Saved", notes=None):
        connection = get_connection()

        if connection is None:
            return None

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                INSERT INTO applications
                (user_id, internship_id, status, notes)
                VALUES (%s, %s, %s, %s)
            """

            cursor.execute(
                query,
                (user_id, internship_id, status, notes)
            )

            connection.commit()
            return cursor.lastrowid

        except mysql.connector.Error as error:
            connection.rollback()

            if error.errno == 1062:
                print("This internship is already in your applications.")
            else:
                print("Database error adding application:", error)

            return None

        except Exception as error:
            connection.rollback()
            print("Unexpected error adding application:", error)
            return None

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def update_status(self, user_id, internship_id, status):
        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                UPDATE applications
                SET status = %s
                WHERE user_id = %s
                AND internship_id = %s
            """

            cursor.execute(
                query,
                (status, user_id, internship_id)
            )

            connection.commit()
            return True

        except Exception as error:
            connection.rollback()
            print("Error updating application status:", error)
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def update_notes(self, user_id, internship_id, notes):
        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                UPDATE applications
                SET notes = %s
                WHERE user_id = %s
                AND internship_id = %s
            """

            cursor.execute(
                query,
                (notes, user_id, internship_id)
            )

            connection.commit()
            return True

        except Exception as error:
            connection.rollback()
            print("Error updating application notes:", error)
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def get_user_applications(self, user_id):
        connection = get_connection()

        if connection is None:
            return []

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT
                    a.application_id,
                    a.user_id,
                    a.internship_id,
                    a.status,
                    a.applied_at,
                    a.notes,
                    i.role,
                    c.company_name
                FROM applications a
                JOIN internships i
                    ON a.internship_id = i.internship_id
                JOIN companies c
                    ON i.company_id = c.company_id
                WHERE a.user_id = %s
                ORDER BY a.applied_at DESC
            """

            cursor.execute(query, (user_id,))
            return cursor.fetchall()

        except Exception as error:
            print("Error retrieving applications:", error)
            return []

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()