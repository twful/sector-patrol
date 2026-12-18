import unittest
from tests.helpers import cells, execute_example
from tests.vector_data import VECTORS, expected

class Task1Vectors(unittest.TestCase):
    def test_examples(self):
        for i, vector in enumerate(VECTORS[1], 1):
            with self.subTest(example=i):
                machine = execute_example(1, f"vector{i}")
                self.assertEqual(cells(machine, 1000, 8), vector)
                self.assertEqual(cells(machine, 1100, 8), expected(1, vector))
