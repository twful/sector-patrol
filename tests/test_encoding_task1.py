import unittest
from tests.helpers import check_encoding

class Task1Encoding(unittest.TestCase):
    def test_specification(self):
        check_encoding(self, 1, [
            {"A":26,"B":28,"C":43}, {"A":46,"B":9,"C":55},
            {"A":49,"B":238,"C":60,"D":20}, {"A":59,"B":23,"C":65},
        ], ["1A 67 05 00 00 00", "6E E2 06 00 00 00",
            "B1 3B 80 47 01 00", "FB 25 08 00 00 00"])
