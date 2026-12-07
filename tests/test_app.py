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
    assert len(app.tabs) == 4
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


# --- v1.2: paths, share link, composition, peers ------------------------------ #


def test_paths_and_premium_render(app):
    app.radio(key="sim_rmode__pt").set_value("r_conv").run()
    app.radio(key="sim_pbmode__pt").set_value("pb_ldo").run()
    app.slider(key="sl_prem").set_value(4.0).run()
    assert not app.exception
    texts = " ".join(m.value for m in app.markdown)
    assert "Com o juro no neutro" in texts
    app.radio(key="sim_pbmode__pt").set_value("pb_ramp").run()
    assert not app.exception
    assert app.slider(key="sl_pe").value == 2.0


def test_share_link_carries_the_scenario(app):
    app.radio(key="sim_rmode__pt").set_value("r_conv").run()
    app.slider(key="sl_rn").set_value(4.5).run()
    link = app.code[0].value
    assert link.startswith("https://br-debt-dynamics.streamlit.app/?tab=sim")
    assert "rm=conv" in link and "rn=4.5" in link


def test_query_params_set_the_simulator():
    at = AppTest.from_file(APP, default_timeout=120)
    at.query_params.update({"tab": "sim", "r": "5", "g": "2.5", "pb": "1.5", "d0": "70",
                            "rm": "conv", "rn": "4", "ry": "3", "pm": "ldo", "pr": "3", "lang": "en"})
    at.run()
    assert not at.exception
    assert at.slider(key="sl_r").value == 5.0
    assert at.slider(key="sl_d0").value == 70.0
    assert at.slider(key="sl_rn").value == 4.0
    assert at.radio(key="sim_pbmode__en").value == "pb_ldo"
    assert at.title[0].value == "Brazilian public debt dynamics"


def test_bad_query_params_are_ignored_or_clamped():
    at = AppTest.from_file(APP, default_timeout=120)
    at.query_params.update({"r": "abc", "d0": "999", "rm": "nope"})
    at.run()
    assert not at.exception
    assert at.slider(key="sl_d0").value == 150.0
    assert at.radio(key="sim_rmode__pt").value == "r_const"


def test_composition_and_peers_render(app):
    labels = [m.label for m in app.metric]
    assert "Atrelada à Selic" in labels
    texts = " ".join(m.value for m in app.markdown)
    assert "Comparação" in [t.label for t in app.tabs]
    assert not app.exception and texts


def test_text_keys_are_unique():
    # A repeated key in the T dict literal silently overrides the first one.
    import ast

    tree = ast.parse(Path(APP).read_text(encoding="utf-8"))
    t = next(n.value for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "T")
    keys = [k.value for k in t.keys]
    dupes = {k for k in keys if keys.count(k) > 1}
    assert not dupes, dupes

