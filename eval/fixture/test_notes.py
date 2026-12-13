import unittest

from notes import create_note, list_notes


class NotesTest(unittest.TestCase):
    def test_create_note(self):
        self.assertEqual(create_note("A", "B"), {"title": "A", "body": "B"})

    def test_create_note_rejects_empty_title(self):
        with self.assertRaises(ValueError):
            create_note("  ", "B")

    def test_list_notes(self):
        self.assertEqual(list_notes([{"title": "A", "body": "x"}]), ["A"])


if __name__ == "__main__":
    unittest.main()
