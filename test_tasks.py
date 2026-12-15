"""Unit tests for the task logic and storage. Run with: python -m unittest -v"""
import os
import tempfile
import unittest

import storage
import tasks


class TaskLogicTests(unittest.TestCase):
    def setUp(self):
        self.items = []

    def test_add_assigns_incrementing_ids(self):
        a = tasks.add_task(self.items, "A", "Low")
        b = tasks.add_task(self.items, "B", "High")
        self.assertEqual((a["id"], b["id"]), (1, 2))
        self.assertEqual(a["status"], "Pending")

    def test_add_rejects_empty_title_and_bad_priority(self):
        with self.assertRaises(ValueError):
            tasks.add_task(self.items, "   ", "Low")
        with self.assertRaises(ValueError):
            tasks.add_task(self.items, "X", "Urgent")

    def test_mark_done_and_filter(self):
        tasks.add_task(self.items, "A", "Low")
        tasks.add_task(self.items, "B", "Low")
        tasks.mark_done(self.items, 1)
        self.assertEqual(len(tasks.filter_tasks(self.items, "Done")), 1)
        self.assertEqual(len(tasks.filter_tasks(self.items, "Pending")), 1)

    def test_edit_task(self):
        tasks.add_task(self.items, "Old", "Low")
        tasks.edit_task(self.items, 1, title="New", priority="High")
        self.assertEqual((self.items[0]["title"], self.items[0]["priority"]), ("New", "High"))
        with self.assertRaises(ValueError):
            tasks.edit_task(self.items, 1)

    def test_delete_and_missing_id(self):
        tasks.add_task(self.items, "A", "Low")
        tasks.delete_task(self.items, 1)
        self.assertEqual(self.items, [])
        with self.assertRaises(LookupError):
            tasks.delete_task(self.items, 99)


class StorageTests(unittest.TestCase):
    def test_round_trip_and_missing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "t.json")
            self.assertEqual(storage.load_tasks(path), [])
            data = [{"id": 1, "title": "A"}]
            storage.save_tasks(data, path)
            self.assertEqual(storage.load_tasks(path), data)

    def test_corrupted_file_returns_empty_list(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "t.json")
            with open(path, "w") as f:
                f.write("{not json")
            self.assertEqual(storage.load_tasks(path), [])


if __name__ == "__main__":
    unittest.main()
