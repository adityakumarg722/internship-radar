
class Menu:

    @staticmethod
    def display():

        print("\n===================================")
        print("         INTERNSHIP RADAR")
        print("===================================")
        print("1. Student Dashboard")
        print("2. Browse Internships")
        print("3. Search Internships")
        print("4. Check Skill Match")
        print("5. My Applications")
        print("6. My Bookmarks")
        print("7. Manage My Profile & Skills")
        print("8. Save Internship to Applications")
        print("9. Update Application Status")
        print("10. Bookmark Internship")
        print("11. Remove Bookmark")
        print("12. Check Internship Eligibility")
        print("13. Exit")
        print("===================================")

    @staticmethod
    def get_choice():
        return input("Enter your choice: ").strip()
