import re

from src.main import STATIC_DIR
from src.obstacles import ObstacleType
from src.routing.profiles import PROFILES

PAGE = (STATIC_DIR / "index.html").read_text(encoding="utf-8")


def test_page_offers_every_profile():
    assert set(re.findall(r'name="profile" value="(\w+)"', PAGE)) == set(PROFILES)


def test_map_names_every_obstacle_type():
    source = (STATIC_DIR / "map.js").read_text(encoding="utf-8")
    block = source.split("OBSTACLE_TYPES = {")[1].split("\n};")[0]
    assert set(re.findall(r"^  (\w+):", block, re.M)) == set(ObstacleType)


def test_page_files_are_served(client):
    paths = re.findall(r'"(/static/[^"]+)"', PAGE)
    assert paths
    for path in [*paths, "/static/api.js", "/static/map.js"]:
        assert client.get(path).status_code == 200, path
