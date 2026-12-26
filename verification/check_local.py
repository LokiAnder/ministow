"""Exercise the loopback API against disposable demo and work books."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from unittest import TestCase, main
from urllib.error import HTTPError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from ministow.server import LocalServer
from ministow.store import Book


class LocalWorkflow(TestCase):
    def test_two_clients_one_issue(self):
        with TemporaryDirectory() as folder, LocalServer(Path(folder), 0) as server:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                def request(route='demo/state', body=None):
                    req = Request(server.origin+'/api/'+route,
                                  data=json.dumps(body).encode() if body else None,
                                  headers={'Content-Type':'application/json','X-MiniStow':'1'})
                    with urlopen(req, timeout=5) as reply:
                        return reply.read() if route.endswith('/backup') else json.load(reply)

                before, work = request(), request('work/state')
                def issue(_):
                    try:
                        request('demo/commands', dict(action='issue', slot='A01', qty=1,
                                                     revision=before['revision']))
                        return 200
                    except HTTPError as exc:
                        exc.close()
                        return exc.code

                with ThreadPoolExecutor(2) as pool:
                    self.assertEqual(sorted(pool.map(issue, range(2))), [200, 409])
                after = request()
                self.assertEqual(after['slots'][0]['qty'], before['slots'][0]['qty']-1)
                request('demo/commands', dict(action='audit', scenario='mixed',
                                               revision=after['revision']))
                self.assertEqual(request()['slots'], after['slots'])
                self.assertEqual(request('work/state')['slots'], work['slots'])
                restored = Path(folder)/'restored.sqlite3'
                restored.write_bytes(request('demo/backup'))
                self.assertEqual(Book(restored, 'demo').state()['slots'], after['slots'])
            finally:
                server.shutdown()
                worker.join()


if __name__ == '__main__':
    main()

