
import mysql.connector
from database.connection import get_connection


class BookmarkRepository:

    def add_bookmark(self, user_id, internship_id):
        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                INSERT INTO bookmarks
                (user_id, internship_id)
                VALUES (%s, %s)
            """

            cursor.execute(query, (user_id, internship_id))

            connection.commit()
            return True

        except mysql.connector.Error as error:
            connection.rollback()

            if error.errno == 1062:
                print("This internship is already bookmarked.")
            else:
                print("Database error adding bookmark:", error)

            return False

        except Exception as error:
            connection.rollback()
            print("Unexpected error adding bookmark:", error)
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def remove_bookmark(self, user_id, internship_id):
        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                DELETE FROM bookmarks
                WHERE user_id = %s
                AND internship_id = %s
            """

            cursor.execute(query, (user_id, internship_id))

            connection.commit()
            return cursor.rowcount > 0

        except Exception as error:
            connection.rollback()
            print("Error removing bookmark:", error)
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def get_user_bookmarks(self, user_id):
        connection = get_connection()

        if connection is None:
            return []

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT
                    b.user_id,
                    b.internship_id,
                    b.bookmarked_at,
                    i.role,
                    c.company_name,
                    i.location,
                    i.work_mode,
                    i.stipend
                FROM bookmarks b
                JOIN internships i
                    ON b.internship_id = i.internship_id
                JOIN companies c
                    ON i.company_id = c.company_id
                WHERE b.user_id = %s
                ORDER BY b.bookmarked_at DESC
            """

            cursor.execute(query, (user_id,))
            return cursor.fetchall()

        except Exception as error:
            print("Error retrieving bookmarks:", error)
            return []

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()
