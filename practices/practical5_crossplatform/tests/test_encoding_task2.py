import unittest
from tests.helpers import check_encoding

class Task2Encoding(unittest.TestCase):
    def test_specification(self):
        check_encoding(self, 2, [
            {"A":24,"B":38}, {"A":46,"B":309},
            {"A":38}, {"A":61,"B":180,"C":1},
        ], ["98 09", "6E 4D 00 00 00", "26", "3D 2D 02 00"])
