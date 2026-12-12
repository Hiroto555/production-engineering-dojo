import argparse
import sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from queue import Empty, Queue
from threading import Event

import buggy
import fixed


class NotificationTest(unittest.TestCase):
    implementation = fixed

    def setUp(self):
        # スレッドをまたいで貸すけれど、同時に借りられるのは一人だけ。
        db = sqlite3.connect(":memory:", check_same_thread=False)
        self.addCleanup(db.close)
        with db:
            db.execute("CREATE TABLE checks (id INTEGER PRIMARY KEY, name TEXT)")
            db.execute("INSERT INTO checks VALUES (1, '夜間集計')")
        self.pool = Queue(maxsize=1)
        self.pool.put(db)

    @contextmanager
    def borrow(self):
        try:
            db = self.pool.get(timeout=0.2)
        except Empty:
            self.fail("DB接続が空きません。1本中1本が貸し出し中です。")
        try:
            yield db
        finally:
            self.pool.put(db)

    def test_db_available_while_waiting_for_http(self):
        received = Event()
        allow_reply = Event()

        class Webhook(BaseHTTPRequestHandler):
            def do_POST(self):
                body = self.rfile.read(int(self.headers["Content-Length"]))
                received.set()
                if not allow_reply.wait(timeout=5):
                    self.send_error(504)
                    return
                self.send_response(200)
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format, *args):
                pass

        def send_http(message):
            with closing(HTTPConnection(*server.server_address, timeout=10)) as client:
                client.request("POST", "/", body=message.encode())
                with client.getresponse() as response:
                    self.assertEqual(response.status, 200)
                    return response.read().decode()

        with HTTPServer(("127.0.0.1", 0), Webhook) as server:
            server.timeout = 5
            with ThreadPoolExecutor(max_workers=2) as workers:
                request = workers.submit(server.handle_request)
                notification = workers.submit(
                    self.implementation.notify, self.borrow, send_http
                )
                try:
                    self.assertTrue(received.wait(timeout=5), "通知が届きませんでした")
                    # 返事を止めたまま、別の仕事で同じプールを使ってみよう。
                    with self.borrow() as db:
                        (count,) = db.execute("SELECT COUNT(*) FROM checks").fetchone()
                        self.assertEqual(count, 1)
                finally:
                    allow_reply.set()
                self.assertEqual(notification.result(), "夜間集計の確認が遅れています")
                request.result()

    def test_connection_returned_after_http_timeout(self):
        def timeout(message):
            raise TimeoutError("返信待ちの時間切れ")

        with self.assertRaises(TimeoutError):
            self.implementation.notify(self.borrow, timeout)
        with self.borrow() as db:
            self.assertEqual(db.execute("SELECT 1").fetchone(), (1,))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("version", choices=["buggy", "fixed"])
    args = parser.parse_args()
    NotificationTest.implementation = {"buggy": buggy, "fixed": fixed}[args.version]
    unittest.main(argv=["test_repro.py"], verbosity=2)
