
import unittest
from unittest.mock import patch

from utils.input_validator import InputValidator

class TestInputValidator(unittest.TestCase):

    @patch("builtins.input", side_effect=["abc", "-5", "0", "25"])
    def test_positive_integer(self, mock_input):

        result = InputValidator.get_positive_integer("Enter ID: ")

        self.assertEqual(result, 25)

    @patch("builtins.input", return_value="   ")
    def test_optional_text_empty(self, mock_input):

        result = InputValidator.get_optional_text("Notes: ")

        self.assertIsNone(result)

    @patch("builtins.input", return_value="Python")
    def test_optional_text_filled(self, mock_input):

        result = InputValidator.get_optional_text("Notes: ")

        self.assertEqual(result, "Python")

if __name__ == "__main__":
    unittest.main()