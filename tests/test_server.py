import unittest
from http.server import HTTPServer
import threading
import time
import urllib.request
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from server import CalculatorHandler

class TestHTTPServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(('127.0.0.1', 0), CalculatorHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever)
        cls.thread.daemon = True
        cls.thread.start()
        time.sleep(0.5)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_health(self):
        response = urllib.request.urlopen(f'http://127.0.0.1:{self.port}/health')
        data = json.loads(response.read())
        self.assertEqual(response.status, 200)
        self.assertEqual(data['status'], 'ok')

    def test_add(self):
        response = urllib.request.urlopen(f'http://127.0.0.1:{self.port}/add?a=2&b=3')
        data = json.loads(response.read())
        self.assertEqual(response.status, 200)
        self.assertEqual(data['result'], 5.0)

    def test_add_bad_request(self):
        try:
            urllib.request.urlopen(f'http://127.0.0.1:{self.port}/add?a=abc&b=3')
            self.fail("Expected HTTP 400")
        except urllib.error.HTTPError as e:
            self.assertEqual(e.code, 400)

if __name__ == '__main__':
    unittest.main()
