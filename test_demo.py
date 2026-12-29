from dataclasses import replace
from unittest import TestCase, main

from demo import Inventory, Request, decide, propose, verify


class InventoryReviewTests(TestCase):
    def setUp(self):
        self.request = Request("PARK-7", "Maple Loop", 2)
        self.base = Inventory((("Maple Loop", 3), ("Orchard Path", 4)))
        self.candidate = propose(self.request, self.base)
        self.check = verify(self.request, self.base, self.candidate)

    def test_matching_passing_check_accepts_the_candidate(self):
        self.assertEqual(dict(self.candidate.signs), {"Maple Loop": 5, "Orchard Path": 4})
        self.assertEqual(decide(self.request, self.base, self.candidate, self.check), "ACCEPT")

    def test_missing_check_holds(self):
        self.assertEqual(decide(self.request, self.base, self.candidate, None), "HOLD (check missing)")

    def test_unrequested_edit_fails_verification(self):
        candidate = Inventory((("Maple Loop", 5), ("Orchard Path", 6)))
        check = verify(self.request, self.base, candidate)
        self.assertFalse(check.passed)
        self.assertEqual(decide(self.request, self.base, candidate, check), "HOLD (check failed)")

    def test_request_mismatch_holds_even_for_matching_content(self):
        for request in (replace(self.request, id="PARK-8"), replace(self.request, extra_signs=3)):
            with self.subTest(request=request):
                self.assertTrue(decide(request, self.base, self.candidate, self.check).startswith("HOLD"))

    def test_a_changed_candidate_cannot_reuse_an_earlier_check(self):
        candidate = Inventory((("Maple Loop", 6), ("Orchard Path", 4)))
        self.assertTrue(decide(self.request, self.base, candidate, self.check).startswith("HOLD"))

    def test_a_changed_base_cannot_reuse_an_earlier_check(self):
        base = Inventory((("Maple Loop", 3), ("Orchard Path", 8)))
        self.assertTrue(decide(self.request, base, self.candidate, self.check).startswith("HOLD"))

    def test_revision_ignores_inventory_row_order(self):
        reordered = Inventory(tuple(reversed(self.base.signs)))
        self.assertEqual(reordered.revision, self.base.revision)


if __name__ == "__main__":
    main()
