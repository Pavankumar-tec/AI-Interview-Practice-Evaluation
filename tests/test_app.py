import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import app as server

class LearningTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.db=patch.object(server,'DATABASE_PATH',Path(self.temp.name)/'test.db');self.db.start()
        self.env=patch.dict('os.environ',{'LLM_PROVIDER':'offline_semantic'});self.env.start()
        self.client=server.app.test_client()
    def tearDown(self):
        self.env.stop();self.db.stop();self.temp.cleanup()

    def test_both_posts_require_json_objects(self):
        start = '/api/learning/start'
        initial = self.client.post(start, json={'concept_id': 'indexes'}).get_json()
        session = f"/api/learning/{initial['id']}"
        for url in (start, session + '/advance'):
            for body in (None, '{', 'null', '[]', '[1]', 'false', '42', '"text"'):
                with self.subTest(url=url, body=body):
                    response = self.client.post(url, data=body, content_type='application/json')
                    self.assertEqual(response.status_code, 400)
                    self.assertIn('error', response.get_json())
            response = self.client.post(url, data='{}', content_type='text/plain')
            self.assertEqual(response.status_code, 400)
            self.assertIn('error', response.get_json())
        self.assertEqual(self.client.get(session).get_json(), initial)

    def test_start_requires_a_known_string_concept_id(self):
        payloads = [{'concept_id': value} for value in (None, 1, False, [], {}, 'unknown')]
        for payload in [{}, *payloads]:
            with self.subTest(payload=payload):
                response = self.client.post('/api/learning/start', json=payload)
                self.assertEqual(response.status_code, 400)
                self.assertIn('error', response.get_json())

    def test_defense_hides_evaluation_until_after_submission(self):
        initial = self.client.post('/api/learning/start', json={'concept_id': 'indexes'}).get_json()
        session = f"/api/learning/{initial['id']}"
        explanation = {'stage': 'explain', 'answer': 'An index helps a lookup.'}
        defense = self.client.post(session + '/advance', json=explanation).get_json()
        for state in (defense, self.client.get(session).get_json(), self.client.get(session + '/export').get_json()):
            self.assertEqual(state['stage'], 'defend')
            self.assertEqual(state['history'], [explanation])
        learned = self.client.post(session + '/advance', json={
            'stage': 'defend', 'answer': 'Writes need to maintain the index.'
        }).get_json()
        self.assertEqual(learned['stage'], 'learn')
        self.assertEqual(learned['history'][0]['evaluation']['engine'], 'offline_lexical_demo')
        self.assertEqual(self.client.get(session + '/export').get_json(), learned)

    def test_complete_loop_persists_and_exports(self):
        state=self.client.post('/api/learning/start',json={'concept_id':'indexes'}).get_json();sid=state['id']
        self.assertNotIn('lesson',state)
        for stage,next_stage in [('explain','defend'),('defend','learn'),('learn','transfer'),('transfer','complete')]:
            response=self.client.post(f'/api/learning/{sid}/advance',json={'stage':stage,'answer':'An index uses storage and adds work for writes.'})
            self.assertEqual(response.status_code,200)
            state=response.get_json();self.assertEqual(state['stage'],next_stage)
        restored=self.client.get(f'/api/learning/{sid}').get_json();self.assertEqual(len(restored['history']),4)
        self.assertIn('attachment',self.client.get(f'/api/learning/{sid}/export').headers['Content-Disposition'])
    def test_stale_and_empty_requests_do_not_advance(self):
        sid=self.client.post('/api/learning/start',json={'concept_id':'http'}).get_json()['id']
        url=f'/api/learning/{sid}/advance'
        self.assertEqual(self.client.post(url,json={'stage':'transfer','answer':'x'}).status_code,409)
        self.assertEqual(self.client.post(url,json={'stage':'explain','answer':'  '}).status_code,400)
        self.assertEqual(self.client.get(f'/api/learning/{sid}').get_json()['stage'],'explain')
    def test_live_error_keeps_answer_stage(self):
        sid=self.client.post('/api/learning/start',json={'concept_id':'http'}).get_json()['id']
        with patch.object(server,'evaluate_interview_response',side_effect=RuntimeError('Provider failed')):
            self.assertEqual(self.client.post(f'/api/learning/{sid}/advance',json={'stage':'explain','answer':'Valid text'}).status_code,502)
        self.assertEqual(self.client.get(f'/api/learning/{sid}').get_json()['history'],[])
    def test_no_generated_research_results(self):
        self.assertEqual(self.client.get('/api/research/benchmark').get_json()['status'],'not_measured')

    def test_vercel_defaults_database_to_temp_dir(self):
        import importlib
        import tempfile as tf
        import config
        try:
            with patch.dict('os.environ', {'VERCEL': '1'}, clear=False):
                os_env = __import__('os').environ
                prev = os_env.pop('DATABASE_PATH', None)
                try:
                    importlib.reload(config)
                    self.assertEqual(config.DATABASE_PATH, Path(tf.gettempdir()) / 'interview_practice.db')
                finally:
                    if prev is not None:
                        os_env['DATABASE_PATH'] = prev
        finally:
            importlib.reload(config)
