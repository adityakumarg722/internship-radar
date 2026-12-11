
import mysql.connector
from database.connection import get_connection


class SkillRepository:

    VALID_PROFICIENCIES = {
        "Beginner",
        "Intermediate",
        "Advanced"
    }

    def get_user_skills(self, user_id):
        connection = get_connection()

        if connection is None:
            return []

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT
                    s.skill_id,
                    s.skill_name,
                    us.proficiency
                FROM user_skills us
                JOIN skills s
                    ON us.skill_id = s.skill_id
                WHERE us.user_id = %s
                ORDER BY s.skill_name
            """

            cursor.execute(query, (user_id,))
            return cursor.fetchall()

        except Exception as error:
            print("Error retrieving user skills:", error)
            return []

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def get_all_skills(self):
        connection = get_connection()

        if connection is None:
            return []

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT skill_id, skill_name
                FROM skills
                ORDER BY skill_name
            """

            cursor.execute(query)
            return cursor.fetchall()

        except Exception as error:
            print("Error retrieving available skills:", error)
            return []

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def add_user_skill(self, user_id, skill_id, proficiency):
        if proficiency not in self.VALID_PROFICIENCIES:
            print("Invalid proficiency level.")
            return False

        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                INSERT INTO user_skills
                (user_id, skill_id, proficiency)
                VALUES (%s, %s, %s)
            """

            cursor.execute(
                query,
                (user_id, skill_id, proficiency)
            )

            connection.commit()
            return True

        except mysql.connector.Error as error:
            connection.rollback()

            if error.errno == 1062:
                print("This skill is already in your profile.")
            else:
                print("Database error adding skill:", error)

            return False

        except Exception as error:
            connection.rollback()
            print("Unexpected error adding skill:", error)
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def update_user_skill(self, user_id, skill_id, proficiency):
        if proficiency not in self.VALID_PROFICIENCIES:
            print("Invalid proficiency level.")
            return False

        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                UPDATE user_skills
                SET proficiency = %s
                WHERE user_id = %s
                AND skill_id = %s
            """

            cursor.execute(
                query,
                (proficiency, user_id, skill_id)
            )

            connection.commit()
            return cursor.rowcount > 0

        except Exception as error:
            connection.rollback()
            print("Error updating skill:", error)
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()

    def remove_user_skill(self, user_id, skill_id):
        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            query = """
                DELETE FROM user_skills
                WHERE user_id = %s
                AND skill_id = %s
            """

            cursor.execute(query, (user_id, skill_id))

            connection.commit()
            return cursor.rowcount > 0

        except Exception as error:
            connection.rollback()
            print("Error removing skill:", error)
            return False

        finally:
            try:
                if cursor:
                    cursor.close()
            finally:
                connection.close()
