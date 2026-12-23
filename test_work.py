import math
import random
import unittest
from task1 import Teacher, sample_data, create_schedule, print_schedule
from task2 import sphere_function, hill_climbing, random_local_search, simulated_annealing

METHODS = (hill_climbing, random_local_search, simulated_annealing)


class ScheduleTests(unittest.TestCase):
    def test_sample(self):
        subjects, teachers = sample_data()
        result = create_schedule(subjects, teachers)
        self.assertEqual(len(result), 3)
        self.assertEqual([x.first_name for x in result], ["Наталія", "Дмитро", "Олександр"])
        covered = set()
        for teacher in result:
            self.assertTrue(teacher.assigned_subjects <= teacher.can_teach_subjects)
            self.assertFalse(covered & teacher.assigned_subjects)
            covered |= teacher.assigned_subjects
        self.assertEqual(covered, subjects)
        self.assertTrue(all(not t.assigned_subjects for t in teachers))

    def test_impossible(self):
        subjects, teachers = sample_data()
        self.assertIsNone(create_schedule(subjects | {"Історія"}, teachers))
        self.assertIsNone(create_schedule({"Математика"}, []))

    def test_empty(self):
        self.assertEqual(create_schedule(set(), []), [])

    def test_age_tie(self):
        teachers = [Teacher("A","X",42,"a@example.com",{"X"}),
                    Teacher("B","X",30,"b@example.com",{"X"})]
        self.assertEqual(create_schedule({"X"}, teachers)[0].first_name, "B")

    def test_priority_over_age(self):
        teachers = [Teacher("A","X",20,"a@example.com",{"X"}),
                    Teacher("B","X",50,"b@example.com",{"X","Y"})]
        self.assertEqual(create_schedule({"X","Y"}, teachers)[0].first_name, "B")


class SearchTests(unittest.TestCase):
    def test_many_seeds(self):
        bounds = [(-5,5),(-5,5)]
        for algorithm in METHODS:
            for seed in range(50):
                with self.subTest(method=algorithm.__name__, seed=seed):
                    random.seed(seed)
                    point, value = algorithm(sphere_function,bounds)
                    self.assertEqual(len(point), len(bounds))
                    self.assertTrue(all(lo <= p <= hi for p,(lo,hi) in zip(point,bounds)))
                    self.assertAlmostEqual(value,sphere_function(point),places=12)
                    self.assertLess(value,0.1)

    def test_zero_iterations(self):
        for algorithm in METHODS:
            calls = []
            def func(x):
                calls.append(x)
                return sphere_function(x)
            point, value = algorithm(func,[(-5,5),(-5,5)],iterations=0)
            self.assertEqual(len(calls),1)
            self.assertEqual(value,sphere_function(point))

    def test_fixed_coordinate(self):
        for algorithm in METHODS:
            point, value = algorithm(sphere_function,[(2,2)])
            self.assertEqual(point,[2])
            self.assertEqual(value,4)

    def test_invalid_args(self):
        for algorithm in METHODS:
            with self.assertRaises(ValueError):
                algorithm(sphere_function,[(5,-5)])
        with self.assertRaises(ValueError):
            simulated_annealing(sphere_function,[(-5,5)],cooling_rate=1.0)


if __name__ == '__main__':
    unittest.main()
