import unittest
from tests.helpers import cells, execute_example

class Task1ALU(unittest.TestCase):
    def test_abs(self):
        machine = execute_example(1, "alu")
        self.assertEqual(cells(machine, 1200, 3), [17, 0, 9])
