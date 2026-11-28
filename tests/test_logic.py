import unittest
from datetime import date

import logic


class DeadlineTests(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(logic.parse_deadline("25.11.2026"), "2026-11-25")
        self.assertEqual(logic.parse_deadline("5.1.2027"), "2027-01-05")
        self.assertIsNone(logic.parse_deadline("   "))

    def test_parse_rejects_garbage(self):
        for bad in ("2026-11-25", "31.02.2026", "abc", "32.01.2026"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    logic.parse_deadline(bad)

    def test_format(self):
        self.assertEqual(logic.format_deadline("2026-11-25"), "25.11.2026")


class SortAndOverdueTests(unittest.TestCase):
    def test_sort_order(self):
        tasks = [
            {"title": "no date", "done": False},
            {"title": "done", "done": True, "deadline": "2026-11-01"},
            {"title": "later", "done": False, "deadline": "2026-12-30"},
            {"title": "overdue", "done": False, "deadline": "2026-11-01"},
            {"title": "soon", "done": False, "deadline": "2026-11-25"},
        ]
        tasks.sort(key=logic.sort_key)
        self.assertEqual(
            [t["title"] for t in tasks],
            ["overdue", "soon", "later", "no date", "done"],
        )

    def test_overdue(self):
        today = date(2026, 11, 24)
        self.assertTrue(logic.is_overdue({"done": False, "deadline": "2026-11-23"}, today))
        self.assertFalse(logic.is_overdue({"done": False, "deadline": "2026-11-24"}, today))
        self.assertFalse(logic.is_overdue({"done": True, "deadline": "2026-11-01"}, today))
        self.assertFalse(logic.is_overdue({"done": False, "deadline": None}, today))
        self.assertFalse(logic.is_overdue({"done": False}, today))


class IdAndNewTaskTests(unittest.TestCase):
    def test_next_id(self):
        self.assertEqual(logic.next_id([]), 1)
        self.assertEqual(logic.next_id([{"id": 3}, {"id": 7}]), 8)

    def test_find_task(self):
        tasks = [{"id": 1}, {"id": 2}]
        self.assertEqual(logic.find_task(tasks, 2), {"id": 2})
        self.assertIsNone(logic.find_task(tasks, 99))

    def test_new_task_has_all_fields(self):
        task = logic.new_task([{"id": 4}], "Купить хлеб", "2026-11-25")
        self.assertEqual(task["id"], 5)
        self.assertEqual(task["title"], "Купить хлеб")
        self.assertEqual(task["deadline"], "2026-11-25")
        self.assertFalse(task["done"])
        for key in ("description", "priority", "category", "subtasks"):
            self.assertIn(key, task)

    def test_new_tasks_do_not_share_lists(self):
        a = logic.new_task([], "a")
        b = logic.new_task([], "b")
        a["subtasks"].append({"text": "x", "done": False})
        self.assertEqual(b["subtasks"], [])


if __name__ == "__main__":
    unittest.main()
