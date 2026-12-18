import unittest
from tests.helpers import cells, execute_example

class Task3ALU(unittest.TestCase):
    def test_sgn(self):
        machine = execute_example(3, "alu")
        self.assertEqual(cells(machine, 1200, 3), [-1,0,1])
