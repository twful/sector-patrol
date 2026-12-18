import unittest
from tests.helpers import cells, execute_example

class Task2Memory(unittest.TestCase):
    def test_copy(self):
        machine = execute_example(2, "copy")
        self.assertEqual(cells(machine, 180, 4), [12,7,0,25])
        self.assertEqual(cells(machine, 200, 4), cells(machine, 180, 4))
        self.assertEqual(machine.stack, [])
        self.assertEqual(machine.memory.read(0) & 63, 24)
