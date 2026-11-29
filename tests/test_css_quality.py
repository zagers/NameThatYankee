from pathlib import Path

STYLE_CSS = Path(__file__).parent.parent / "style.css"

def test_universal_box_sizing_present():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert "*, *::before, *::after" in content
    assert "box-sizing: border-box;" in content

def test_redundant_component_box_sizing_removed():
    content = STYLE_CSS.read_text(encoding="utf-8")
    # Verify individual components no longer need redundant box-sizing
    assert "box-sizing: border-box;" not in content[content.find("#guess-input {"):content.find("#guess-input {") + 200]
