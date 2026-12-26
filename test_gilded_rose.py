"""Says what update_quality does with each kind of item, for many values of sell_in and quality."""

import unittest

from gilded_rose import GildedRose, Item

QUALITIES = (0, 1, 2, 47, 48, 49, 50, 80)


class UpdateQualityTest(unittest.TestCase):
    def check(self, name, sell_in_change, quality_after_by_sell_in):
        """After one day, compares the new quality of an item with each of QUALITIES."""
        for sell_in, expected in quality_after_by_sell_in.items():
            with self.subTest(name=name, sell_in=sell_in):
                items = [Item(name, sell_in, quality) for quality in QUALITIES]
                GildedRose(items).update_quality()
                self.assertEqual(expected, tuple(item.quality for item in items))
                self.assertEqual({sell_in + sell_in_change}, {item.sell_in for item in items})

    def test_aged_brie(self):
        self.check(
            "Aged Brie",
            -1,
            {
                11: (1, 2, 3, 48, 49, 50, 50, 80),
                1: (1, 2, 3, 48, 49, 50, 50, 80),
                0: (2, 3, 4, 49, 50, 50, 50, 80),
                -1: (2, 3, 4, 49, 50, 50, 50, 80),
            },
        )

    def test_backstage_passes(self):
        self.check(
            "Backstage passes to a TAFKAL80ETC concert",
            -1,
            {
                11: (1, 2, 3, 48, 49, 50, 50, 80),
                10: (2, 3, 4, 49, 50, 50, 50, 80),
                6: (2, 3, 4, 49, 50, 50, 50, 80),
                5: (3, 4, 5, 50, 50, 50, 50, 80),
                1: (3, 4, 5, 50, 50, 50, 50, 80),
                0: (0, 0, 0, 0, 0, 0, 0, 0),
                -1: (0, 0, 0, 0, 0, 0, 0, 0),
            },
        )

    def test_sulfuras(self):
        self.check(
            "Sulfuras, Hand of Ragnaros",
            0,
            {
                11: QUALITIES,
                1: QUALITIES,
                0: QUALITIES,
                -1: QUALITIES,
            },
        )

    def test_any_other_item(self):
        self.check(
            "Elixir of the Mongoose",
            -1,
            {
                11: (0, 0, 1, 46, 47, 48, 49, 79),
                1: (0, 0, 1, 46, 47, 48, 49, 79),
                0: (0, 0, 0, 45, 46, 47, 48, 78),
                -1: (0, 0, 0, 45, 46, 47, 48, 78),
            },
        )


if __name__ == "__main__":
    unittest.main()
