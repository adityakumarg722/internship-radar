
from urllib.parse import urlparse

from database.connection import get_connection


class InternshipRepository:

    @staticmethod
    def _display_status_sql():
        return """
            CASE
                WHEN i.listing_status = 'Demo'
                    THEN 'Demo'

                WHEN i.listing_status = 'Expired'
                    OR (
                        i.expires_at IS NOT NULL
                        AND i.expires_at < CURRENT_DATE
                    )
                    THEN 'Expired'

                WHEN i.listing_status = 'Verified'
                    AND i.source_type IS NOT NULL
                    AND TRIM(i.source_type) != ''
                    AND i.source_url IS NOT NULL
                    AND TRIM(i.source_url) != ''
                    AND i.verified_at IS NOT NULL
                    THEN 'Verified'

                ELSE 'Unverified'
            END
        """

    def get_all_internships(self):

        connection = get_connection()

        if connection is None:
            return []

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = f"""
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
                    i.listing_status,
                    i.source_type,
                    i.source_url,
                    i.verified_at,
                    i.expires_at,
                    {self._display_status_sql()} AS display_status,
                    c.company_name

                FROM internships i

                JOIN companies c
                    ON i.company_id = c.company_id

                ORDER BY i.created_at DESC
            """

            cursor.execute(query)
            return cursor.fetchall()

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

            query = f"""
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
                    i.listing_status,
                    i.source_type,
                    i.source_url,
                    i.verified_at,
                    i.expires_at,
                    {self._display_status_sql()} AS display_status,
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

            query += " ORDER BY i.created_at DESC"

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

            query = f"""
                SELECT
                    i.internship_id,
                    i.company_id,
                    i.role,
                    i.description,
                    i.location,
                    i.work_mode,
                    i.stipend,
                    i.duration_months,
                    i.experience_required,
                    i.application_deadline,
                    i.application_url,
                    i.listing_status,
                    i.source_type,
                    i.source_url,
                    i.verified_at,
                    i.expires_at,
                    {self._display_status_sql()} AS display_status,
                    c.company_name,
                    c.website

                FROM internships i

                JOIN companies c
                    ON i.company_id = c.company_id

                WHERE i.internship_id = %s
            """

            cursor.execute(query, (internship_id,))
            return cursor.fetchone()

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
            return cursor.fetchall()

        except Exception as error:
            print("Error retrieving internship skills:", error)
            return []

        finally:
            if cursor:
                cursor.close()

            connection.close()

    # --------------------------------------------------
    # ADMIN DASHBOARD
    # --------------------------------------------------

    def get_admin_dashboard_stats(self):

        connection = get_connection()

        if connection is None:
            return None

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = f"""
                SELECT
                    COUNT(*) AS total,
                    SUM(display_status = 'Verified') AS verified,
                    SUM(display_status = 'Unverified') AS unverified,
                    SUM(display_status = 'Demo') AS demo,
                    SUM(display_status = 'Expired') AS expired

                FROM (
                    SELECT
                        {self._display_status_sql()} AS display_status

                    FROM internships i
                ) AS listing_statuses
            """

            cursor.execute(query)
            result = cursor.fetchone()

            if result is None:
                return {
                    "total": 0,
                    "verified": 0,
                    "unverified": 0,
                    "demo": 0,
                    "expired": 0
                }

            return {
                key: int(result.get(key) or 0)
                for key in (
                    "total",
                    "verified",
                    "unverified",
                    "demo",
                    "expired"
                )
            }

        except Exception as error:
            print("Error retrieving admin statistics:", error)
            return None

        finally:
            if cursor:
                cursor.close()

            connection.close()

    def get_admin_internships(
        self,
        status=None,
        search=None
    ):

        connection = get_connection()

        if connection is None:
            return None

        cursor = None

        try:
            cursor = connection.cursor(dictionary=True)

            query = f"""
                SELECT *
                FROM (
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
                        i.listing_status,
                        i.source_type,
                        i.source_url,
                        i.verified_at,
                        i.expires_at,

                        {self._display_status_sql()} AS display_status,

                        c.company_name

                    FROM internships i

                    JOIN companies c
                        ON i.company_id = c.company_id
                ) AS listings

                WHERE 1=1
            """

            params = []

            valid_statuses = {
                "Verified",
                "Unverified",
                "Demo",
                "Expired"
            }

            if status:
                if status not in valid_statuses:
                    return []

                query += " AND display_status = %s"
                params.append(status)

            if search:
                query += """
                    AND (
                        role LIKE %s
                        OR company_name LIKE %s
                        OR location LIKE %s
                    )
                """

                search_value = f"%{search}%"
                params.extend([
                    search_value,
                    search_value,
                    search_value
                ])

            query += " ORDER BY internship_id DESC"

            cursor.execute(query, tuple(params))
            return cursor.fetchall()

        except Exception as error:
            print("Error retrieving admin internships:", error)
            return None

        finally:
            if cursor:
                cursor.close()

            connection.close()

    # --------------------------------------------------
    # ADMIN LISTING MODERATION
    # --------------------------------------------------

    def update_listing_verification(
        self,
        internship_id,
        status,
        source_type=None,
        source_url=None,
        expires_at=None
    ):
        """
        Update listing verification information.

        A Verified listing requires a source type and an HTTP/HTTPS URL.
        The verification timestamp is generated by MySQL.
        """

        valid_statuses = {
            "Verified",
            "Unverified",
            "Demo",
            "Expired"
        }

        if status not in valid_statuses:
            return False

        if status == "Verified":

            source_type = (
                source_type.strip()
                if isinstance(source_type, str)
                else ""
            )

            source_url = (
                source_url.strip()
                if isinstance(source_url, str)
                else ""
            )

            if not source_type or not source_url:
                return False

            try:
                parsed_url = urlparse(source_url)

                if (
                    parsed_url.scheme not in {"http", "https"}
                    or not parsed_url.hostname
                ):
                    return False

            except ValueError:
                return False

        elif status == "Demo":
            source_type = None
            source_url = None
            expires_at = None

        connection = get_connection()

        if connection is None:
            return False

        cursor = None

        try:
            cursor = connection.cursor()

            if status == "Verified":

                query = """
                    UPDATE internships

                    SET
                        listing_status = %s,
                        source_type = %s,
                        source_url = %s,
                        verified_at = CURRENT_TIMESTAMP,
                        expires_at = %s

                    WHERE internship_id = %s
                """

                params = (
                    status,
                    source_type,
                    source_url,
                    expires_at,
                    internship_id
                )

            elif status == "Demo":

                query = """
                    UPDATE internships

                    SET
                        listing_status = %s,
                        source_type = NULL,
                        source_url = NULL,
                        verified_at = NULL,
                        expires_at = NULL

                    WHERE internship_id = %s
                """

                params = (status, internship_id)

            else:

                query = """
                    UPDATE internships

                    SET
                        listing_status = %s,
                        source_type = %s,
                        source_url = %s,
                        verified_at = NULL,
                        expires_at = %s

                    WHERE internship_id = %s
                """

                params = (
                    status,
                    source_type,
                    source_url,
                    expires_at,
                    internship_id
                )

            cursor.execute(query, params)

            if cursor.rowcount == 0:
                connection.rollback()
                return False

            connection.commit()
            return True

        except Exception as error:
            connection.rollback()
            print("Error updating internship verification:", error)
            return False

        finally:
            if cursor:
                cursor.close()

            connection.close()
