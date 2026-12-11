
class ProfileMenu:

    @staticmethod
    def display():
        print("\n========== PROFILE MANAGEMENT ==========")
        print("1. View Profile")
        print("2. View My Skills")
        print("3. Add Skill")
        print("4. Update Skill Proficiency")
        print("5. Remove Skill")
        print("6. Back to Main Menu")
        print("========================================")

    @staticmethod
    def get_choice():
        return input("Enter your choice: ").strip()
