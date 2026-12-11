from database.connection import get_connection


class InternshipRepository:

    def get_all_internships(self):

        connection = get_connection()

        if connection is None:
            return []

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT
                    i.internship_id,
                    i.role,
                    i.description,
                    i.location,
                    i.work_mode,
                    i.stipend,
                    i.duration_months,
                    i.application_deadline,
                    c.company_name

                FROM internships i

                JOIN companies c
                ON i.company_id = c.company_id

                ORDER BY i.created_at DESC
            """

            cursor.execute(query)

            internships = cursor.fetchall()

            return internships

        except Exception as error:
            print("Error retrieving internships:", error)
            return []

        finally:
            if cursor:
                cursor.close()

            connection.close()


    def search_internships(
        self,
        role=None,
        company=None,
        location=None,
        work_mode=None
    ):

        connection = get_connection()

        if connection is None:
            return []

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT
                    i.internship_id,
                    i.role,
                    i.description,
                    i.location,
                    i.work_mode,
                    i.stipend,
                    i.duration_months,
                    i.experience_required,
                    i.application_deadline,
                    i.application_url,
                    c.company_name
                FROM internships i
                JOIN companies c
                    ON i.company_id = c.company_id
                WHERE 1=1
            """

            params = []

            if role:
                query += " AND i.role LIKE %s"
                params.append(f"%{role}%")

            if company:
                query += " AND c.company_name LIKE %s"
                params.append(f"%{company}%")

            if location:
                query += " AND i.location LIKE %s"
                params.append(f"%{location}%")

            if work_mode:
                query += " AND i.work_mode = %s"
                params.append(work_mode)

            query += " ORDER BY i.internship_id"

            cursor.execute(query, tuple(params))

            return cursor.fetchall()

        except Exception as error:
            print("Error searching internships:", error)
            return []

        finally:
            if cursor:
                cursor.close()

            connection.close()


    def get_internship_by_id(self, internship_id):

        connection = get_connection()

        if connection is None:
            return None

        cursor = None

        try:

            cursor = connection.cursor(dictionary=True)

            query = """
                SELECT
                    i.internship_id,
                    i.role,
                    i.description,
                    i.location,
                    i.work_mode,
                    i.stipend,
                    i.duration_months,
                    i.experience_required,
                    i.application_deadline,
                    i.application_url,
                    c.company_name,
                    c.website

                FROM internships i

                JOIN companies c
                ON i.company_id = c.company_id

                WHERE i.internship_id = %s
            """

            cursor.execute(query, (internship_id,))

            internship = cursor.fetchone()

            return internship

        except Exception as error:

            print("Error retrieving internship:", error)
            return None

        finally:

            if cursor:
                cursor.close()

            connection.close()

    
    def get_internship_skills(self, internship_id):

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
                    isk.importance

                FROM internship_skills isk

                JOIN skills s
                ON isk.skill_id = s.skill_id

                WHERE isk.internship_id = %s

                ORDER BY
                    CASE isk.importance
                        WHEN 'Required' THEN 1
                        WHEN 'Preferred' THEN 2
                    END
            """

            cursor.execute(query, (internship_id,))

            skills = cursor.fetchall()

            return skills

        except Exception as error:

            print("Error retrieving internship skills:", error)
            return []

        finally:

            if cursor:
                cursor.close()

            connection.close()
