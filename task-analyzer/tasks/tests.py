import unittest
from tasks.scoring import calculate_task_score, detect_cycles
from datetime import date, timedelta


class ScoringTests(unittest.TestCase):
    def test_overdue_task_gets_high_score(self):
        t = {'title': 'old', 'due_date': '2000-01-01', 'importance': 5, 'estimated_hours': 2}
        res = calculate_task_score(t)
        self.assertGreater(res['score'], 100)

    def test_missing_importance_defaults(self):
        tomorrow = (date.today() + timedelta(days=1)).isoformat()
        t = {'title': 'tom', 'due_date': tomorrow, 'estimated_hours': 1}
        res = calculate_task_score(t)
        # should include importance default 5 -> score > 0
        self.assertGreater(res['score'], 0)

    def test_detect_cycles(self):
        tasks = [
            {'id': 1, 'title': 'a', 'dependencies': [2]},
            {'id': 2, 'title': 'b', 'dependencies': [3]},
            {'id': 3, 'title': 'c', 'dependencies': [1]},
        ]
        self.assertTrue(detect_cycles(tasks))


if __name__ == '__main__':
    unittest.main()
