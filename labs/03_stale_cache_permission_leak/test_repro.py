"""架空の教室と資料で、一覧を作り直した後の約束を確かめる。"""

import sys
import unittest

if __name__ == "__main__" and sys.argv[1:2] == ["buggy"]:
    from buggy import rebuild_displays

    del sys.argv[1]
elif __package__:
    from .fixed import rebuild_displays
else:
    from fixed import rebuild_displays


class DisplayTests(unittest.TestCase):
    def setUp(self):
        self.links = {("東", "入口"): "花", ("東", "廊下"): "花"}
        self.documents = {"東": {"1": "時間割", "2": "予定表"}}

    def test_refreshes_every_link_after_permission_change(self):
        before = {("東", "花"): frozenset({"1", "2"})}
        after = {("東", "花"): frozenset({"2"})}
        original = rebuild_displays(self.links, before, self.documents)
        updated = rebuild_displays(self.links, after, self.documents)
        self.assertEqual(updated, {
            ("東", "入口"): ("予定表",),
            ("東", "廊下"): ("予定表",),
        })
        self.assertEqual(original, {
            ("東", "入口"): ("時間割", "予定表"),
            ("東", "廊下"): ("時間割", "予定表"),
        })

    def test_missing_or_empty_permission_shows_no_titles(self):
        for permissions in [{}, {("東", "花"): frozenset()}]:
            with self.subTest(permissions=permissions):
                result = rebuild_displays(self.links, permissions, self.documents)
                self.assertEqual(result, {("東", "入口"): (), ("東", "廊下"): ()})

    def test_same_names_and_numbers_in_two_spaces_stay_separate(self):
        links = {("東", "入口"): "花", ("西", "入口"): "花"}
        documents = {"東": {"1": "時間割"}, "西": {"1": "献立表"}}
        permissions = {("西", "花"): frozenset({"1"})}
        result = rebuild_displays(links, permissions, documents)
        self.assertEqual(result, {("東", "入口"): (), ("西", "入口"): ("献立表",)})

    def test_reassigned_link_uses_new_group_and_retired_link_is_absent(self):
        permissions = {
            ("東", "花"): frozenset({"1"}),
            ("東", "星"): frozenset({"2", "3"}),
        }
        original = rebuild_displays(self.links, permissions, self.documents)
        self.assertEqual(original, {("東", "入口"): ("時間割",), ("東", "廊下"): ("時間割",)})

        current_links = {("東", "入口"): "星"}
        result = rebuild_displays(current_links, permissions, self.documents)
        self.assertEqual(result, {("東", "入口"): ("予定表",)})


if __name__ == "__main__":
    unittest.main(verbosity=2)
