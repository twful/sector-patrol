import unittest
from tests.helpers import cells, execute_example
from tests.vector_data import VECTORS, expected

class Task2Vectors(unittest.TestCase):
    def test_examples(self):
        for i, vector in enumerate(VECTORS[2], 1):
            with self.subTest(example=i):
                machine = execute_example(2, f"vector{i}")
                self.assertEqual(cells(machine, 200, 8), expected(2, vector))
                self.assertEqual(machine.memory.read(220), 153)
                self.assertEqual(machine.stack, [])
