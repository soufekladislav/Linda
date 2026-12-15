"""Browser smoke test of the actual Linda base template and local CSS/JS, no live writes."""
from pathlib import Path
from urllib.parse import urlparse
import mimetypes
from jinja2 import Environment, FileSystemLoader
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True)
html = env.from_string('''{% extends "base.html" %}{% block content %}
<section class="card"><h2>Stav Lindy</h2><p>Pracovní plocha</p>
<div class="runtime-stat044"><strong>29</strong><span>Procesů</span></div>
<form><label>Klíč<input type="password" name="key"></label></form></section>
{% endblock %}''').render(title="Superadmin",app_version="0.4.8.9",current_page="admin",
user={"name":"Dlouhé jméno uživatele","role":"superadmin"},current_project={"name":"Projekt"},
current_project_id=1,project_options_global=[{"id":1,"name":"Projekt"}],project_nav=[("calendar","Kalendář")],
unread_count=1,notification_preview=[],linda_image="/image.png",csrf="test")
def intercept(route):
    u=urlparse(route.request.url)
    if u.hostname!="localhost":
        route.abort()
    elif u.path=="/" and route.request.resource_type=="document":
        route.fulfill(status=200,content_type="text/html; charset=utf-8",body=html)
    elif u.path.startswith("/assets/") and (ROOT/u.path.lstrip("/")).is_file():
        f=ROOT/u.path.lstrip("/")
        route.fulfill(status=200,content_type=mimetypes.guess_type(str(f))[0] or "application/octet-stream",body=f.read_bytes())
    else:
        route.fulfill(status=404,body="{}")
with sync_playwright() as p:
    browser=p.chromium.launch()
    page=browser.new_page(viewport={"width":1440,"height":900})
    page.route("**/*",intercept)
    page.goto("http://localhost:8765/",wait_until="domcontentloaded")
    page.locator(".fw-feedback-tab").wait_for()
    def style(selector, property):
        return page.locator(selector).evaluate("(e,p)=>getComputedStyle(e)[p]",property)
    assert style("#appSidebar","backgroundColor")=="rgb(16, 21, 17)"
    assert style(".runtime-stat044 span","fontSize")=="12px"
    assert style(".card h2","fontSize")=="16px"
    page.locator(".fw-feedback-tab").click()
    assert page.locator(".fw-feedback dialog").is_visible()
    page.locator(".fw-feedback-head button").click()
    page.locator(".fw-chat-launch").click()
    assert page.locator(".fw-chat-notice").is_visible()
    page.locator("#fresh-widget-chat-close").click()
    page.locator(".fresh-secret-toggle").click()
    assert page.locator('input[name="key"]').get_attribute("type")=="text"
    page.locator(".fresh-secret-toggle").click()
    page.set_viewport_size({"width":375,"height":812})
    page.locator("[data-menu-toggle]").click()
    assert page.locator("#appSidebar").is_visible()
    assert page.locator("[data-menu-toggle]").get_attribute("aria-expanded")=="true"
    page.keyboard.press("Escape")
    assert page.locator("[data-menu-toggle]").get_attribute("aria-expanded")=="false"
    assert page.evaluate("matchMedia('(max-width:900px)').matches"), page.evaluate("innerWidth")
    page.wait_for_function("""getComputedStyle(document.querySelector('input[name="key"]')).fontSize === '16px'""", timeout=5000)
    assert style('input[name="key"]',"fontSize")=="16px", style('input[name="key"]',"fontSize")
    env.filters["chat_markup"]=str
    html=env.get_template("dashboard.html").render(title="Linda",app_version="0.4.9.0",current_page="dashboard",
        user={"name":"Test","role":"editor"},current_project={"id":2,"name":"Projekt"},current_project_id=2,
        project_options_global=[{"id":2,"name":"Projekt"}],project_nav=[("dashboard","Linda")],
        unread_count=0,notification_preview=[],linda_image="/image.png",csrf="test",queue={"queued":0,"running":0},
        approval_count=0,chat_messages=[],proactive_brief={"message":"Mám 400 článků.","review":True,"actions":[]})
    page.set_viewport_size({"width":1440,"height":900})
    page.goto("http://localhost:8765/?page=dashboard&project_id=2",wait_until="domcontentloaded")
    page.locator("[data-knowledge-review]").click()
    message=page.locator('[data-linda-chat-form] textarea[name="message"]')
    assert "Zhodnoť načtený obsah" in message.input_value()
    message.fill("Moje vlastní otázka")
    page.locator("[data-knowledge-review]").click()
    assert message.input_value()=="Moje vlastní otázka"
    assert page.locator("form[data-linda-chat-form]").is_visible()
    browser.close()
