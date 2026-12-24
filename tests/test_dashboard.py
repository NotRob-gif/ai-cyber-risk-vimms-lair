"""Every dashboard page has to open without an error and react to its controls."""

import pytest
from streamlit.testing.v1 import AppTest

PAGES = ["overview", "incident", "register", "matrix", "controls", "tracker", "alerts", "scores", "oversight", "reports"]


def open_page(name):
    app = AppTest.from_string(f"from dashboard import views\nviews.{name}()", default_timeout=60)
    app.run()
    assert not app.exception, app.exception
    return app


@pytest.mark.parametrize("name", PAGES)
def test_page_opens(name):
    app = open_page(name)
    assert app.title[0].value


def test_whole_app_opens():
    app = AppTest.from_file("../app.py", default_timeout=60).run()
    assert not app.exception
    assert app.title[0].value == "Cyber risk overview"


@pytest.mark.parametrize("name", ["tracker", "alerts", "scores"])
def test_simulated_pages_say_so(name):
    assert any("simulated" in box.value.lower() for box in open_page(name).info)


def test_what_if_uses_the_nist_tables():
    app = open_page("register")
    for slider in app.select_slider:
        slider.set_value("Very Low")
    app.run()
    assert any("Risk is **Very Low**" in text.value for text in app.markdown)


def test_practice_keeps_score():
    app = open_page("alerts")
    app.radio[0].set_value("Real attack").run()
    assert not app.exception
    assert any("Your score so far" in text.value for text in app.caption)


def test_more_alerts_catch_more_attacks():
    app = open_page("scores")

    def caught():
        return next(m.value for m in app.metric if m.label == "Attack records caught")

    app.slider[0].set_value(5).run()
    few = int(caught().rstrip("%"))
    app.slider[0].set_value(100).run()
    assert int(caught().rstrip("%")) > few
