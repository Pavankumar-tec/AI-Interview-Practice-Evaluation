"""Exercise the same CLI and Flask routes used in the local demonstration."""
import os
from pathlib import Path
import runpy
import sys
import tempfile
import unittest
from unittest.mock import patch

from flask import Flask


ENTRY = Path(__file__).resolve().parents[1] / 'app.py'


class OfflineDemoCase(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.instance = Path(temp.name) / 'instance'
        # Fail immediately on imports of either external configuration or the
        # live adapter. Keep the guards in place through all HTTP requests.
        blocked = patch.dict(sys.modules, {'config': None, 'services.llm_service': None})
        blocked.start()
        self.addCleanup(blocked.stop)
        overrides = patch.dict(os.environ, {
            'HOST': 'example.invalid', 'PORT': 'invalid', 'LLM_PROVIDER': 'unavailable',
        })
        overrides.start()
        self.addCleanup(overrides.stop)

    def launch(self, *options, port=5000):
        argv = [str(ENTRY), '--offline', *options]
        with patch.object(sys, 'argv', argv), \
             patch.object(Flask, 'auto_find_instance_path', return_value=str(self.instance)), \
             patch.object(Flask, 'run') as run:
            module = runpy.run_path(str(ENTRY), run_name='__main__')
        run.assert_called_once_with(host='127.0.0.1', port=port, debug=False, load_dotenv=False)
        self.assertEqual(module['DATABASE_PATH'], self.instance / 'practice-demo.sqlite3')
        app = module['app']
        app.testing = True
        return app.test_client()


class OfflineDemoTests(OfflineDemoCase):
    def test_cli_ignores_server_and_provider_environment(self):
        client = self.launch('--port', '5055', port=5055)
        self.assertEqual(client.get('/api/practice-mode').get_json(), {'mode': 'offline'})
        self.assertEqual(client.get('/api/research/benchmark').get_json()['status'], 'not_measured')

    def test_local_feedback_persists_through_restart_and_export(self):
        client = self.launch()
        session = client.post('/api/learning/start', json={'concept_id': 'indexes'}).get_json()
        url = '/api/learning/' + session['id']
        self.assertEqual(session['stage'], 'explain')
        for stage, expected in zip(('explain', 'defend', 'learn', 'transfer'),
                                   ('defend', 'learn', 'transfer', 'complete')):
            payload = {'stage': stage, 'answer': 'An index can speed up a lookup.'}
            response = client.post(url + '/advance', json=payload)
            self.assertEqual(response.status_code, 200)
            state = response.get_json()
            self.assertEqual(state['stage'], expected)
            if expected == 'defend':
                self.assertNotIn('evaluation', state['history'][0])
                client = self.launch()
                self.assertEqual(client.get(url).get_json(), state)
                self.assertEqual(client.post(url + '/advance', json=payload).status_code, 409)
            exported = client.get(url + '/export')
            self.assertIn('attachment', exported.headers['Content-Disposition'])
            self.assertEqual(exported.get_json(), state)

        self.assertEqual(len(state['history']), 4)
        for entry in state['history']:
            if entry['stage'] == 'learn':
                self.assertNotIn('evaluation', entry)
            else:
                feedback = entry['evaluation']
                self.assertEqual(feedback['engine'], 'offline_lexical_demo')
                self.assertFalse(feedback['research_eligible'])
                self.assertTrue(feedback['suggestions'])


if __name__ == '__main__':
    unittest.main()
