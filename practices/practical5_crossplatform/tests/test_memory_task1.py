import unittest
from tests.helpers import cells, execute_example

class Task1Memory(unittest.TestCase):
    def test_copy(self):
        machine = execute_example(1, "copy")
        self.assertEqual(cells(machine, 1000, 4), [12, -7, 0, 25])
        self.assertEqual(cells(machine, 1100, 4), cells(machine, 1000, 4))
        self.assertEqual(machine.memory.read(0), 26)
