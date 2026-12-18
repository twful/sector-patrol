import unittest
from tests.helpers import cells, execute_example
from tests.vector_data import VECTORS, expected

class Task3Vectors(unittest.TestCase):
    def test_examples(self):
        for i, vector in enumerate(VECTORS[3], 1):
            with self.subTest(example=i):
                machine = execute_example(3, f"vector{i}")
                self.assertEqual(cells(machine, 1000, 5), expected(3, vector))
