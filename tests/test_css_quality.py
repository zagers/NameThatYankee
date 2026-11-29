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

def test_design_tokens_defined():
    content = STYLE_CSS.read_text(encoding="utf-8")
    tokens = [
        "--primary-hover:",
        "--reveal-color:",
        "--reveal-hover:",
        "--success-color:",
        "--danger-color:",
        "--warning-color:",
        "--warning-hover:",
        "--disabled-color:",
        "--copied-color:",
    ]
    for token in tokens:
        assert token in content, f"Missing token: {token}"

def test_hardcoded_hover_color_replaced():
    content = STYLE_CSS.read_text(encoding="utf-8")
    # Verify the repeated hover color #1a3a63 is using var(--primary-hover)
    assert "background-color: var(--primary-hover);" in content

def test_focus_visible_styles_present():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert ":focus-visible" in content
    assert "outline: 2px solid var(--primary-color);" in content
    assert "outline-offset: 2px;" in content
