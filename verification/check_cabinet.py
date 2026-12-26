"""Cross-check CAD addresses and demo RFID responses in an isolated database."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, main

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'hardware' / 'src')]
from dimensions import ROWS, COLS
from ministow.store import Book


class CabinetTest(TestCase):
    def test_locate_every_drawer(self):
        with TemporaryDirectory() as tmp:
            db = Path(tmp) / 'test.db'
            book = Book(db, 'demo')
            before = book.state()
            addresses = [f'{r}{i:02}' for r in ROWS for i in range(1, COLS + 1)]
            self.assertEqual(len(addresses), 12)
            self.assertEqual([s['slot'] for s in before['slots']], addresses)
            for i, address in enumerate(addresses, 1):
                with self.subTest(address=address):
                    light = book.command(dict(action='locate', slot=address,
                                              revision=before['revision']))['light']
                    self.assertEqual(light['slot'], address)
                    self.assertEqual(light['epc'], f'E2D00001000000000000{i:04X}')
                    self.assertEqual(book.state()['light']['key'], light['key'])
                    book.command(dict(action='stop', key=light['key']))
                    self.assertIsNone(book.state()['light'])
            self.assertEqual(book.state()['slots'], before['slots'])
            self.assertEqual(Book(db, 'demo').state()['slots'], before['slots'])


if __name__ == '__main__':
    main()
