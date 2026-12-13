import os
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from server import app


class API(unittest.TestCase):
    client = TestClient(app)
    body = {'report': 'RiskLens · December 2022. Pressure is high.'}
    headers = {'X-RiskLens': 'brief'}

    def post(self):
        return self.client.post('/api/brief', json=self.body, headers=self.headers)

    @patch.dict(os.environ, {}, clear=True)
    def test_missing(self):
        self.assertEqual(self.post().status_code, 503)
        self.assertEqual(self.client.post('/api/brief', json=self.body).status_code, 403)

    @patch.dict(os.environ, {'GEMINI_API_KEY': 'fixture-only-token'})
    @patch('server.requests.post')
    def test_private_key(self, send):
        page = self.client.get('/').text
        for value in ['fixture-only-token','gemini-key','x-goog-api-key','generativelanguage.googleapis.com']:
            self.assertNotIn(value, page)
        send.return_value.status_code = 200
        def reply(value):
            send.return_value.json.return_value = {'candidates':[{'content':{'parts':[{'text':value}]}}]}
            return self.post()
        self.assertEqual(reply('Summary').json(), {'text':'Summary'})
        self.assertEqual(send.call_args.kwargs['headers']['x-goog-api-key'], 'fixture-only-token')
        self.assertEqual(reply('fixture-only-token').status_code, 502)
        send.return_value.status_code = 429
        self.assertEqual(self.post().status_code, 429)
