"""Smoke test: the Streamlit app runs end to end without exceptions."""

from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parents[1] / "app.py")


@pytest.fixture
def app():
    return AppTest.from_file(APP, default_timeout=120).run()


def test_app_renders_all_tabs(app):
    assert not app.exception
    assert len(app.tabs) == 3
    assert any("Primário" in m.label for m in app.metric)


def test_scenario_selector_moves_sliders(app):
    base_r = app.slider(key="sl_r").value
    app.selectbox(key="sim_scenario").set_value("stress").run()
    assert not app.exception
    assert app.slider(key="sl_r").value == pytest.approx(base_r + 2.0, abs=0.11)


def test_language_toggle(app):
    app.segmented_control(key="lang").set_value("en").run()
    assert not app.exception
    assert app.title[0].value == "Brazilian public debt dynamics"


def test_choices_survive_language_switch(app):
    app.radio(key="sim_concept__pt").set_value("gross").run()
    d0_gross = app.slider(key="sl_d0").value
    app.segmented_control(key="lang").set_value("en").run()
    assert not app.exception
    assert app.radio(key="sim_concept__en").value == "gross"
    assert app.radio(key="h_concept__en").value == "net"
    assert app.slider(key="sl_d0").value == d0_gross


def test_decomposition_split_toggle(app):
    app.radio(key="h_split__pt").set_value("split_nominal").run()
    assert not app.exception


def test_methodology_follows_language(app):
    texts = " ".join(m.value for m in app.markdown)
    assert "# Metodologia" in texts and "Ressalvas" in texts
    app.segmented_control(key="lang").set_value("en").run()
    texts = " ".join(m.value for m in app.markdown)
    assert "# Methodology" in texts and "Caveats" in texts
