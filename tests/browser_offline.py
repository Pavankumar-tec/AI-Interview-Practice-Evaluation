"""Optional Chromium checks. Run from the root with
python -B -m unittest discover -s tests -p browser_offline.py -v
"""
import json
import threading

from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import WSGIRequestHandler, make_server

from test_offline_demo import OfflineDemoCase


class QuietHandler(WSGIRequestHandler):
    def log_request(self, *args, **kwargs):
        pass  # Keep session links out of the test log.


class BrowserTests(OfflineDemoCase):
    @classmethod
    def setUpClass(cls):
        driver = sync_playwright().start()
        cls.addClassCleanup(driver.stop)
        cls.browser = driver.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        super().setUp()
        server = make_server('127.0.0.1', 0, self.launch().application,
                             threaded=True, request_handler=QuietHandler)
        self.addCleanup(server.server_close)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(server.shutdown)
        self.url = f'http://127.0.0.1:{server.server_port}/'
        self.errors = []

    def page(self, width):
        context = self.browser.new_context(viewport={'width': width, 'height': 844})
        self.addCleanup(context.close)
        context.set_default_timeout(5000)
        context.on('weberror', lambda error: self.errors.append(error.error))
        page = context.new_page()
        page.goto(self.url)
        expect(page.locator('#mode')).to_have_text('Offline demo')
        expect(page.locator('.concept')).to_have_count(12)
        return page

    def check_layout(self, page):
        self.assertFalse(self.errors)
        self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'))

    def export(self, page):
        with page.expect_download() as event:
            page.click('#export')
        return json.loads(event.value.path().read_text(encoding='utf-8'))

    def test_catalog_saved_and_research(self):
        page = self.page(320)
        self.check_layout(page)
        page.click('#how')
        expect(page.locator('#guide-mode')).to_contain_text('keywords')
        page.click('#explore')
        expect(page.locator('#search')).to_be_focused()
        page.click('[data-filter="Algorithms"]')
        page.fill('#search', 'queues')
        expect(page.locator('.open-card strong')).to_have_text('Stacks and queues')
        page.click('.bookmark')
        page.click('#theme')
        page.reload()
        expect(page.locator('html')).to_have_class('dark')
        page.click('[data-filter="Saved"]')
        expect(page.locator('.open-card strong')).to_have_text('Stacks and queues')
        page.click('#quick')
        expect(page.locator('#concept-title')).to_have_text('Stacks and queues')
        page.click('#home')
        page.click('.bookmark')
        expect(page.locator('#empty-heading')).to_have_text('No saved concepts yet')
        expect(page.locator('#quick')).to_be_disabled()
        page.click('#reset')
        expect(page.locator('.concept')).to_have_count(12)
        page.click('#research')
        expect(page.locator('#research-status')).to_contain_text('Study planned')
        expect(page.locator('#research-panel tbody tr')).to_have_count(4)
        page.locator('.skip').focus()
        page.keyboard.press('Enter')
        expect(page.locator('#main')).to_be_focused()
        expect(page.locator('#research-panel')).to_be_visible()
        self.check_layout(page)

    def test_saved_topics_are_shared_but_history_is_per_tab(self):
        page = self.page(1280)
        page.keyboard.press('/')
        expect(page.locator('#search')).to_be_focused()
        page.fill('#search', 'normalization')
        page.click('.bookmark')
        page.click('#quick')
        expect(page.locator('#concept-title')).to_have_text('Data normalization')
        page.click('#home')
        expect(page.locator('#quick')).to_contain_text('Resume practice')
        other = page.context.new_page()
        other.goto(self.url + '#sessions')
        expect(other.locator('#no-sessions')).to_be_visible()
        other.click('#home')
        other.click('[data-filter="Saved"]')
        expect(other.locator('.open-card strong')).to_have_text('Data normalization')
        other.click('.bookmark')
        expect(page.locator('.bookmark')).to_have_attribute('aria-pressed', 'false')
        page.click('#quick')
        expect(page.locator('#workspace')).to_be_visible()
        page.click('#sessions')
        expect(page.locator('.session-link')).to_have_count(1)
        self.check_layout(page)

    def test_complete_and_review(self):
        for width in (390, 1280):
            with self.subTest(width=width):
                page = self.page(width)
                page.click('#sessions')
                expect(page.locator('#no-sessions')).to_be_visible()
                page.click('#no-sessions a')
                page.get_by_role('button', name='Practice Database indexes').click()
                expect(page.locator('#stage-label')).to_contain_text('Explain')
                first_url = page.url
                answer = 'An index speeds up a lookup.'
                page.fill('#answer', answer)
                page.click('#submit')
                expect(page.locator('#stage-label')).to_contain_text('Defend')
                page.reload()
                expect(page.locator('#stage-label')).to_contain_text('Defend')
                if width == 390:
                    page.click('#review-label')
                expect(page.locator('#history blockquote')).to_have_text(answer)
                expect(page.locator('#history p')).to_have_count(0)
                expect(page.locator('#lesson')).to_be_hidden()
                self.assertEqual(self.export(page)['history'], [{'answer': answer, 'stage': 'explain'}])
                self.check_layout(page)
                page.fill('#answer', 'Indexes cost storage and slow writes.')
                page.click('#sessions')
                expect(page.locator('.session-link')).to_contain_text('Defend')
                page.click('.session-link')
                expect(page.locator('#answer')).to_have_value('Indexes cost storage and slow writes.')
                page.click('#submit')
                expect(page.locator('#stage-label')).to_contain_text('Learn')
                expect(page.locator('#lesson')).to_be_visible()
                expect(page.locator('.hint-label')).to_have_text(['Offline keyword hints'] * 2)
                expect(page.locator('.hint-label').first).to_be_visible()
                if width == 390:
                    self.assertLess(page.locator('#history').bounding_box()['y'],
                                    page.locator('#answer').bounding_box()['y'])
                self.check_layout(page)
                page.fill('#answer', 'I would compare scans with indexed lookups.')
                page.click('#submit')
                expect(page.locator('#stage-label')).to_contain_text('Transfer')
                page.fill('#answer', 'Compare read savings with extra work on writes.')
                page.click('#submit')
                expect(page.locator('#complete-note')).to_be_visible()
                expect(page.locator('.hint-label')).to_have_count(3)
                expect(page.locator('#history')).not_to_contain_text('/10')
                self.assertEqual(len(self.export(page)['history']), 4)
                self.check_layout(page)
                page.click('#sessions')
                expect(page.locator('.session-link')).to_contain_text('Completed')
                page.click('.session-link')
                expect(page.locator('#complete-note')).to_be_visible()
                page.click('#again')
                expect(page.locator('#stage-label')).to_contain_text('Explain')
                self.assertNotEqual(page.url, first_url)
                page.click('#sessions')
                expect(page.locator('.session-link')).to_have_count(2)
                self.check_layout(page)

    def test_navigate_during_submission(self):
        page = self.page(1280)
        page.click('#quick')
        page.fill('#answer', 'An index speeds up a lookup.')
        held = []
        page.route('**/advance', lambda route: held.append(route))
        with page.expect_request('**/advance'):
            page.click('#submit')
        page.click('#sessions')
        expect(page.locator('.session-link')).to_contain_text('Explain')
        held.pop().continue_()
        expect(page.locator('.session-link')).to_contain_text('Defend')
        page.click('.session-link')
        expect(page.locator('#stage-label')).to_contain_text('Defend')
        expect(page.locator('#history p')).to_have_count(0)
        self.check_layout(page)
