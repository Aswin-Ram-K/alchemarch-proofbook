from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase, main

from replay_demo import Intake


class SimulatedInterruption(Exception):
    pass


class IntakeTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.client_db = Path(directory.name) / "client.sqlite3"
        self.inventory_db = Path(directory.name) / "inventory.sqlite3"
        self.intake = Intake(self.client_db, self.inventory_db)

    def test_recorded_request_can_resume_before_any_arrival(self):
        self.intake.submit("garden-12", "Snap pea", 8)
        reopened = Intake(self.client_db, self.inventory_db)
        self.assertEqual(reopened.packets_received("Snap pea"), 0)
        self.assertEqual(reopened.resume("garden-12"), 1)
        self.assertEqual(reopened.packets_received("Snap pea"), 8)

    def test_recovery_returns_the_original_receipt_after_acknowledgment_is_lost(self):
        def interrupt():
            raise SimulatedInterruption

        self.intake.submit("garden-12", "Snap pea", 8)
        with self.assertRaises(SimulatedInterruption):
            self.intake.resume("garden-12", after_arrival=interrupt)

        with closing(sqlite3.connect(self.client_db)) as client:
            self.assertEqual(client.execute("SELECT receipt FROM requests").fetchall(), [(None,)])
        with closing(sqlite3.connect(self.inventory_db)) as inventory:
            original = inventory.execute("SELECT receipt FROM arrivals").fetchone()[0]

        reopened = Intake(self.client_db, self.inventory_db)
        self.assertEqual(reopened.resume("garden-12"), original)
        self.assertEqual(reopened.resume("garden-12"), original)
        self.assertEqual(reopened.packets_received("Snap pea"), 8)
        with closing(sqlite3.connect(self.client_db)) as client:
            self.assertEqual(client.execute("SELECT receipt FROM requests").fetchall(), [(original,)])

    def test_a_retry_of_the_same_request_keeps_one_arrival(self):
        self.intake.submit("garden-12", "Snap pea", 8)
        receipt = self.intake.resume("garden-12")
        self.intake.submit("garden-12", "Snap pea", 8)
        self.assertEqual(self.intake.resume("garden-12"), receipt)
        self.assertEqual(self.intake.packets_received("Snap pea"), 8)

    def test_reusing_the_same_id_for_different_payload_is_rejected(self):
        self.intake.submit("garden-12", "Snap pea", 8)
        with self.assertRaises(ValueError):
            self.intake.submit("garden-12", "Snap pea", 10)
        self.assertEqual(self.intake.resume("garden-12"), 1)
        self.assertEqual(self.intake.packets_received("Snap pea"), 8)

    def test_inventory_rejects_conflicting_payload_from_a_different_client(self):
        self.intake.submit("garden-12", "Snap pea", 8)
        self.intake.resume("garden-12")
        other = Intake(self.client_db.with_name("other.sqlite3"), self.inventory_db)
        other.submit("garden-12", "Snap pea", 10)
        with self.assertRaises(ValueError):
            other.resume("garden-12")
        self.assertEqual(other.packets_received("Snap pea"), 8)

    def test_distinct_requests_can_record_equal_quantities(self):
        for intake_id in ("garden-12", "garden-13"):
            self.intake.submit(intake_id, "Snap pea", 8)
        first = self.intake.resume("garden-12")
        second = self.intake.resume("garden-13")
        self.assertNotEqual(first, second)
        self.assertEqual(self.intake.packets_received("Snap pea"), 16)


if __name__ == "__main__":
    main()
