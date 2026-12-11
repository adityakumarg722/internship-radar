
class Display:

    @staticmethod
    def show_internships(internships):

        if not internships:
            print("\nNo internships found.")
            return

        print("\n========== INTERNSHIPS ==========")

        for internship in internships:

            print("\nID:", internship["internship_id"])
            print("Role:", internship["role"])
            print("Company:", internship["company_name"])
            print("Location:", internship["location"])
            print("Work Mode:", internship["work_mode"])
            print("Stipend:", internship["stipend"])
            print("---------------------------------")

    @staticmethod
    def show_applications(applications):

        if not applications:
            print("\nNo applications found.")
            return

        print("\n========== MY APPLICATIONS ==========")

        for application in applications:

            print("\nCompany:", application["company_name"])
            print("Role:", application["role"])
            print("Status:", application["status"])

    @staticmethod
    def show_bookmarks(bookmarks):

        if not bookmarks:
            print("\nNo bookmarks found.")
            return

        print("\n========== MY BOOKMARKS ==========")

        for bookmark in bookmarks:

            print("\nCompany:", bookmark["company_name"])
            print("Role:", bookmark["role"])
            print("Location:", bookmark["location"])
