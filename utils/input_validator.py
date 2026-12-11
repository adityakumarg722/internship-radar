
class InputValidator:

    @staticmethod
    def get_positive_integer(prompt):
        """
        Accepts only positive integer input.
        Rejects text, zero and negative numbers.
        """

        while True:

            value = input(prompt).strip()

            try:
                number = int(value)

                if number <= 0:
                    print("Please enter a number greater than zero.")
                    continue

                return number

            except ValueError:
                print("Invalid input. Please enter a whole number.")

    @staticmethod
    def get_non_empty_text(prompt):
        """
        Keeps asking until the user enters non-empty text.
        """

        while True:

            value = input(prompt).strip()

            if value:
                return value

            print("This field cannot be empty.")

    @staticmethod
    def get_optional_text(prompt):
        """
        Returns entered text, or None if left blank.
        """

        value = input(prompt).strip()

        return value if value else None