import unittest
from pathlib import Path
from jinja2 import Environment,FileSystemLoader

ROOT=Path(__file__).resolve().parents[1]
env=Environment(loader=FileSystemLoader(ROOT/"templates"),autoescape=True)
env.filters["chat_markup"]=str
CTX=dict(title="Linda",app_version="0.4.9.0",user={"name":"Test","role":"editor"},current_page="dashboard",current_project={"id":2,"name":"Projekt"},
         current_project_id=2,project_options_global=[{"id":2,"name":"Projekt"}],project_nav=[("dashboard","Linda")],unread_count=0,notification_preview=[],linda_image="/image.png",csrf="test",queue={"queued":0,"running":0},approval_count=0,chat_messages=[])

class GuideTest(unittest.TestCase):
    def test_guide_stays_in_chat(self):
        html=env.get_template("dashboard.html").render(**CTX,proactive_brief={"message":"Web načten jen částečně","review":True,"actions":[{"label":"Aktualizovat znalosti webu","action":"sync_web"}]})
        self.assertIn("data-knowledge-review",html);self.assertIn("data-linda-chat-form",html)
        self.assertIn('data-chat-action="sync_web"',html);self.assertIn("Web načten jen částečně",html)
    def test_knowledge_reader_and_pagination(self):
        html=env.get_template("knowledge.html").render(**CTX,selected_project=2,projects=[{"id":2,"name":"Projekt"}],
            knowledge_info={"counts":{"page":2,"post":400,"product":5},"state":"partial","last":"2026-12-12","reason":"Limit exportu"},
            can_edit_knowledge=False,search_q="lyžování",source_type="post",catalogue={"count":400,"page":2,"has_more":True},rows=[])
        self.assertIn("Částečné",html);self.assertIn("400",html);self.assertIn("result_page=3",html)
        self.assertNotIn('name="action" value="sync"',html)

if __name__=="__main__":
    unittest.main()
