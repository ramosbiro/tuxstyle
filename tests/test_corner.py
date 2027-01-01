import copy
import json
import unittest

from tuxstyle import corner


def told(asks=3, **more):
    seen = {"asks": asks, "beside": [["net", "Network", "net-icon", "Plasmoid"], ["blue", "Bluetooth", "", "Plasmoid"], ["steam", "Steam", "steam", "StatusNotifier"]],
            "bar": [["net", "Network", "net-icon"], ["clock", "Clock", ""], ["org.kde.plasma.icontasks", "Tasks", ""], ["org.kde.plasma.systemtray", "", ""]]}
    return json.dumps({"seen": json.dumps(seen), "tray": 7, "extra": ["net", "blue"], "hidden": ["net"], "shown": [], "disabled": [], "all": False, "away": [], **more})


class CornerTest(unittest.TestCase):
    def setUp(self): self.found = corner.read(told(), "3")

    def states(self): return {one[0]: one[3] for one in corner.rows(self.found)}

    def test_an_old_answer_is_not_taken(self):
        self.assertIsNone(corner.read(told(2), "3"))
        for text in ("", "null", "{}", "[]", told().replace("beside", "x", 0)[:40]):
            self.assertIsNone(corner.read(text, "3"))

    def test_what_is_there(self):
        self.assertEqual(self.states(), {"net": "bar", "clock": "bar", "blue": "auto", "steam": "auto"})
        self.assertEqual(corner.can(self.found, "clock"), ["bar", "off"])
        self.assertEqual(corner.can(self.found, "net"), ["bar", "popup", "off"])

    def test_a_loose_one_leaves_the_bar_and_comes_back(self):
        """The same widget, hidden in the popup and loose on the bar: choosing the popup takes the loose one away."""
        was = copy.deepcopy(corner.kept(self.found))
        self.assertTrue(corner.change(self.found, "net", "popup"))
        self.assertEqual((self.states()["net"], self.found["away"], self.found["hidden"]), ("popup", ["net"], ["net"]))
        corner.change(self.found, "net", "off")
        self.assertEqual((self.states()["net"], self.found["extra"]), ("off", ["blue"]))
        corner.change(self.found, "net", "popup")
        corner.change(self.found, "net", "bar")
        self.assertEqual({key: sorted(v) if isinstance(v, list) else v for key, v in corner.kept(self.found).items()}, {key: sorted(v) if isinstance(v, list) else v for key, v in was.items()})

    def test_every_choice_is_what_it_says(self):
        for name in ("net", "clock", "blue", "steam"):
            for how in corner.can(self.found, name):
                self.assertTrue(corner.change(self.found, name, how))
                self.assertEqual(self.states()[name], how, name)

    def test_what_makes_no_sense_changes_nothing(self):
        was = copy.deepcopy(self.found)
        for name, how in (("clock", "popup"), ("net", "auto"), ("nobody", "off"), ("net", "x"), (None, "bar"), ("org.kde.plasma.icontasks", "off")):
            self.assertFalse(corner.change(self.found, name, how))
        self.assertEqual(self.found, was)

    def test_always_show_all_gives_place_to_the_choice(self):
        self.found = corner.read(told(all=True), "3")
        self.assertEqual(self.states()["steam"], "bar")
        corner.change(self.found, "blue", "popup")
        self.assertEqual(self.states(), {"net": "bar", "clock": "bar", "blue": "popup", "steam": "bar"})
        self.assertFalse(self.found["all"])

    def test_a_program_that_is_closed_can_come_back(self):
        self.found = corner.read(told(disabled=["other"]), "3")
        self.assertEqual(self.states()["other"], "off")
        self.assertTrue(corner.change(self.found, "other", "auto"))
        self.assertEqual(self.found["disabled"], [])


if __name__ == "__main__":
    unittest.main()
