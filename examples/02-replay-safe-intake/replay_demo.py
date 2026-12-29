"""Recover a fictional seed packet intake after its acknowledgment is lost."""

from collections.abc import Callable
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory


class Intake:
    def __init__(self, client_db: Path, inventory_db: Path):
        self.client_db = client_db
        self.inventory_db = inventory_db
        with closing(sqlite3.connect(client_db)) as client:
            client.execute("""
                CREATE TABLE IF NOT EXISTS requests (
                    intake_id TEXT PRIMARY KEY,
                    variety TEXT NOT NULL,
                    packets INTEGER NOT NULL CHECK (packets > 0),
                    receipt INTEGER
                )
            """)
        with closing(sqlite3.connect(inventory_db)) as inventory:
            inventory.execute("""
                CREATE TABLE IF NOT EXISTS arrivals (
                    receipt INTEGER PRIMARY KEY,
                    intake_id TEXT NOT NULL UNIQUE,
                    variety TEXT NOT NULL,
                    packets INTEGER NOT NULL CHECK (packets > 0)
                )
            """)

    def submit(self, intake_id: str, variety: str, packets: int) -> None:
        if not intake_id or not variety or packets <= 0:
            raise ValueError("An intake needs an ID, a variety, and a positive packet count")
        with closing(sqlite3.connect(self.client_db)) as client, client:
            client.execute("BEGIN IMMEDIATE")
            previous = client.execute(
                "SELECT variety, packets FROM requests WHERE intake_id = ?", (intake_id,)
            ).fetchone()
            if previous is None:
                client.execute(
                    "INSERT INTO requests (intake_id, variety, packets) VALUES (?, ?, ?)",
                    (intake_id, variety, packets),
                )
            elif previous != (variety, packets):
                raise ValueError("The intake ID already identifies a different request")

    def resume(self, intake_id: str, after_arrival: Callable[[], None] | None = None) -> int:
        with closing(sqlite3.connect(self.client_db)) as client:
            request = client.execute(
                "SELECT variety, packets, receipt FROM requests WHERE intake_id = ?", (intake_id,)
            ).fetchone()
            if request is None:
                raise KeyError(intake_id)
            variety, packets, receipt = request
            if receipt is not None:
                return receipt

            receipt = self._record_arrival(intake_id, variety, packets)
            if after_arrival is not None:
                after_arrival()
            with client:
                client.execute(
                    "UPDATE requests SET receipt = ? WHERE intake_id = ?", (receipt, intake_id)
                )
            return receipt

    def _record_arrival(self, intake_id: str, variety: str, packets: int) -> int:
        with closing(sqlite3.connect(self.inventory_db)) as inventory, inventory:
            inventory.execute("BEGIN IMMEDIATE")
            previous = inventory.execute(
                "SELECT receipt, variety, packets FROM arrivals WHERE intake_id = ?", (intake_id,)
            ).fetchone()
            if previous is not None:
                receipt, recorded_variety, recorded_packets = previous
                if (recorded_variety, recorded_packets) != (variety, packets):
                    raise ValueError("The inventory has a different arrival for this intake ID")
                return receipt

            arrival = inventory.execute(
                "INSERT INTO arrivals (intake_id, variety, packets) VALUES (?, ?, ?)",
                (intake_id, variety, packets),
            )
            return arrival.lastrowid

    def packets_received(self, variety: str) -> int:
        with closing(sqlite3.connect(self.inventory_db)) as inventory:
            return inventory.execute(
                "SELECT COALESCE(SUM(packets), 0) FROM arrivals WHERE variety = ?", (variety,)
            ).fetchone()[0]


def main() -> None:
    class SimulatedInterruption(Exception):
        pass

    def interrupt() -> None:
        raise SimulatedInterruption

    with TemporaryDirectory() as directory:
        client_db = Path(directory) / "client.sqlite3"
        inventory_db = Path(directory) / "inventory.sqlite3"
        intake = Intake(client_db, inventory_db)
        intake.submit("garden-12", "Snap pea", 8)
        print("Fictional demo | school garden inventory")
        try:
            intake.resume("garden-12", after_arrival=interrupt)
        except SimulatedInterruption:
            print("Arrival committed. Simulated interruption before acknowledgment.")

        reopened = Intake(client_db, inventory_db)
        print(f"Packets before replay: {reopened.packets_received('Snap pea')}")
        print(f"Recovered receipt: {reopened.resume('garden-12')}")
        print(f"Packets after replay: {reopened.packets_received('Snap pea')}")


if __name__ == "__main__":
    main()
