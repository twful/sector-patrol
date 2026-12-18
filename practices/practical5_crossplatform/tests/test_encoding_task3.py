import unittest
from tests.helpers import check_encoding

class Task3Encoding(unittest.TestCase):
    def test_specification(self):
        check_encoding(self, 3, [
            {"A":143,"B":635}, {"A":227,"B":517},
            {"A":251,"B":32}, {"A":48,"B":739},
        ], ["8F 7B 02 00 00", "E3 05 02", "FB 20 00 00 00", "30 E3 02 00 00"])
