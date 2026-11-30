from pathlib import Path

STYLE_CSS = Path(__file__).parent.parent / "style.css"


def _rule_block(content: str, selector: str) -> str:
    start = content.find(f"{selector} {{")
    assert start != -1, f"Missing rule: {selector}"
    open_brace = content.find("{", start)
    depth = 0
    for index in range(open_brace, len(content)):
        if content[index] == "{":
            depth += 1
        elif content[index] == "}":
            depth -= 1
            if depth == 0:
                return content[start:index + 1]
    raise AssertionError(f"Unclosed rule: {selector}")


def test_universal_box_sizing_present():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert "*, *::before, *::after" in content
    assert "box-sizing: border-box;" in content


def test_redundant_component_box_sizing_removed():
    block = _rule_block(STYLE_CSS.read_text(encoding="utf-8"), "#guess-input")
    assert "box-sizing: border-box;" not in block


def test_disabled_action_link_keeps_cursor_feedback():
    block = _rule_block(STYLE_CSS.read_text(encoding="utf-8"), ".action-link.disabled")
    assert "cursor: not-allowed;" in block
    assert "pointer-events: none;" not in block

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

def test_analytics_chart_grid_specificity():
    content = STYLE_CSS.read_text(encoding="utf-8")
    # Verify !important removed from chart-grid
    assert "display: grid !important;" not in content
    assert "gap: 1.5rem !important;" not in content
    # Verify dead margin-top line removed
    assert "margin-top: 2rem;\n    width: 100%;\n    max-width: 1200px;\n    margin: 2rem auto !important;" not in content

def test_header_border_redundancy_removed():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert "border-bottom: 4px solid var(--primary-color);" not in content

def test_duplicate_autocomplete_comments_removed():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert "/* Autocomplete Styles */\n/* --- Autocomplete Styles --- */" not in content

def test_fluid_gallery_grid_definition():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert "grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr));" in content

def test_tribute_layout_uses_desktop_first_media_query():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert "@media (min-width: 768px)" not in content
    assert "@media (max-width: 767px)" in content

def test_disabled_button_token_preserves_original_hex():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert "--disabled-color: #9ca3af;" in content
    assert "--button-disabled-color: #adb5bd;" in content
    assert "#submit-guess:disabled,\n#request-hint:disabled {\n    background-color: var(--button-disabled-color);" in content

def test_header_focus_ring_contrasts_with_navy_background():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert "header a:focus-visible," in content
    assert "header [tabindex]:focus-visible {" in content
    assert "outline-color: #fff;" in content

def test_gallery_focus_ring_not_clipped():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert ".gallery-container:focus-within {" in content
    assert ".gallery-item:focus-visible {\n    outline: none;\n}" in content
