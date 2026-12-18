import unittest
from tests.helpers import cells, execute_example

class Task2ALU(unittest.TestCase):
    def test_pow(self):
        machine = execute_example(2, "alu")
        self.assertEqual(cells(machine, 200, 2), [8, 125])
        self.assertEqual(machine.memory.read(221), 3)
        self.assertEqual(machine.stack, [])
