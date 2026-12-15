import unittest
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parents[1]
ENV = Environment(loader=FileSystemLoader(ROOT / 'templates'), autoescape=True)

class TypographyContract(unittest.TestCase):
    def render(self, role=None):
        user = {'name': 'Dlouhé jméno uživatele', 'role': role} if role else None
        return ENV.get_template('base.html').render(title='Kalendář', app_version='0.4.8.9',
            current_page='calendar', user=user, current_project={'name':'Projekt','website_url':''},
            current_project_id=1, project_options_global=[{'id':1,'name':'Projekt'}],
            project_nav=[('calendar','Kalendář')], unread_count=1, notification_preview=[], linda_image='/image.png', csrf='test')

    def test_assets_and_order(self):
        html = self.render('editor')
        paths = ('/assets/css/linda-domain.css', '/assets/library/fresh-typography/v1/typography.css',
                 '/assets/library/fresh-typography/v1/menu.css', '/assets/css/fresh-typography-linda.css')
        self.assertEqual(sorted(html.index(p) for p in paths), [html.index(p) for p in paths])
        for path in paths:
            self.assertTrue((ROOT / path.lstrip('/')).is_file(), path)
        self.assertIn('Poppins:wght@400;500;600;700;800', html)

    def test_navigation_and_roles(self):
        html = self.render('editor')
        self.assertIn('fresh-ux-sidebar-work', html)
        self.assertIn('fresh-ux-sidebar-management', html)
        self.assertIn('aria-controls="appSidebar"', html)
        for link in ('?page=calendar', '?page=account', '?page=logout', '?page=notifications', '/feedback/submit'):
            self.assertIn(link, html)
        self.assertNotIn('?page=admin', html)
        self.assertNotIn('?page=diagnostics', html)
        self.assertIn('?page=admin', self.render('superadmin'))
        self.assertIn('data-fw-chat', html)
        self.assertIn('data-enabled="0"', html)
        self.assertNotIn('href="/feedback"', html)
        self.assertIn('karel-navigation', html)
        self.assertNotIn('/assets/css/ux046.css', html)
        self.assertIn('?page=diagnostics', self.render('admin'))
        self.assertNotIn('id="appSidebar"', self.render())

    def test_feedback_loads_typography(self):
        html = ENV.get_template('fresh_feedback.html').render(rows=[], user={'name':'Admin','role':'superadmin'}, current_page='feedback', app_version='0.4.8.9', csrf='test', current_project_id=0, notification_preview=[])
        self.assertIn('/assets/library/fresh-typography/v1/typography.css', html)
        self.assertIn('/assets/css/fresh-typography-linda.css', html)

if __name__ == '__main__':
    unittest.main()
