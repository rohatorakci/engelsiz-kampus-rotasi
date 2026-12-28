import re

from src.main import STATIC_DIR

HELP_URL = "/static/yardim.html"
HOME_PAGE = (STATIC_DIR / "index.html").read_text(encoding="utf-8")


def test_help_page_explains_every_profile(client):
    response = client.get(HELP_URL)
    names = re.findall(r'name="profile"[^>]*/> ([^<]+)</label>', HOME_PAGE)
    assert response.status_code == 200
    assert len(names) == 3
    for name in names:
        assert f"<strong>{name}:</strong>" in response.text, name


def test_help_and_home_pages_link_to_each_other(client):
    assert f'href="{HELP_URL}"' in client.get("/").text
    assert 'href="/"' in client.get(HELP_URL).text


def test_headings_do_not_skip_levels(client):
    levels = [int(level) for level in re.findall(r"<h([1-6])", client.get(HELP_URL).text)]
    assert levels[0] == 1
    assert levels.count(1) == 1
    assert all(after - before <= 1 for before, after in zip(levels, levels[1:], strict=False))


def test_unknown_static_page_returns_404(client):
    assert client.get("/static/olmayan-sayfa.html").status_code == 404
