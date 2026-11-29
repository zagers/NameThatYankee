# CSS Improvements Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implement CSS architecture, accessibility, maintainability, and responsiveness improvements to `style.css` based on the code review findings.

**Architecture:** 
1. **Reset & Box Model:** Introduce a modern, universal box-sizing reset (`*, *::before, *::after`) and remove redundant component-level declarations.
2. **Tokens / Variables:** Expand `:root` custom properties to unify hover states, action colors, and status indicators across all pages.
3. **Accessibility:** Provide visible, high-contrast `:focus-visible` indicators for interactive controls (buttons, links, inputs, search bar, and interactive badges).
4. **Specificity & Cleanup:** Eliminate unnecessary `!important` tags, dead property declarations (e.g., duplicated margins), and duplicate comment headers.
5. **Responsive Simplification:** Streamline gallery grid definitions using modern fluid sizing functions (`minmax(min(100%, 280px), 1fr)`) while keeping layout behavior intact.

**Tech Stack:** CSS3, HTML5, Python 3 / Pytest (for stylesheet linting and regression verification).

**Spec:** The CSS code review documented in the current session.

## Global Constraints
- Preserve all existing visual styling, brand colors (#0C2340 Yankees Navy, #C4CED3 Gray), animations, and card layouts.
- Do not alter the functional behavior of DOM classes targeted by JavaScript (`js/quiz.js`, `js/search.js`, `js/analytics.js`, `js/admin.js`).
- Verify regressions using pytest test runner (`./venv_new.nosync/bin/pytest`).

## Review Focus
- Input overflowing container due to `content-box` default: ensure universal reset prevents border/padding width blowouts without distorting existing layouts.
- Interactive keyboard navigation: ensure `:focus-visible` triggers on tab/keyboard events but does not cause undesirable outlines on pointer mouse clicks where default behavior is expected.
- Selector specificity: removing `!important` from `#analytics-content .chart-grid` must not cause external or parent style inheritance to break the 2-column grid.
- CSS variable fallbacks: ensure custom property replacements match previous hex values precisely.
- Responsive breakpoints: gallery card grid must continue to render correctly on mobile (<480px), tablet (768px-992px), and desktop (>992px).

---

### Task 1: Universal Box-Sizing & Reset

**Files:**
- Modify: `style.css:1-20`
- Modify: `style.css:566-574` (`#guess-input`)
- Modify: `style.css:960-970` (`.chart-card`)
- Modify: `style.css:1063-1079` (`.view-details-link`)
- Test: `tests/test_css_quality.py`

**Interfaces:**
- Consumes: Existing base styles in `style.css`
- Produces: Universal `box-sizing: border-box` rule at stylesheet root; clean component rules without duplicate `box-sizing` overrides.

- [ ] **Step 1: Write failing test in `tests/test_css_quality.py` checking for universal box-sizing**

```python
from pathlib import Path

STYLE_CSS = Path(__file__).parent.parent / "style.css"

def test_universal_box_sizing_present():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert "*, *::before, *::after" in content
    assert "box-sizing: border-box;" in content

def test_redundant_component_box_sizing_removed():
    content = STYLE_CSS.read_text(encoding="utf-8")
    # Verify individual components no longer need redundant box-sizing
    assert "#guess-input {\n    box-sizing: border-box;" not in content
```

- [ ] **Step 2: Run test to verify it fails**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py`
Expected: FAIL (AssertionError: `*, *::before, *::after` not found)

- [ ] **Step 3: Implement universal box-sizing in `style.css`**

Add at the top of `style.css`:
```css
*, *::before, *::after {
    box-sizing: border-box;
}
```
Remove redundant `box-sizing: border-box;` in `#guess-input`, `.chart-card`, and `.view-details-link`.

- [ ] **Step 4: Run test to verify it passes**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add style.css tests/test_css_quality.py
git commit -m "style: add universal box-sizing reset and remove redundant component declarations"
```

---

### Task 2: Design Tokens Expansion (CSS Custom Properties)

**Files:**
- Modify: `style.css:3-12` (`:root` definitions)
- Modify: `style.css:260-280` (`.reveal-link`, `.quiz-link`)
- Modify: `style.css:300-312` (`.back-link:hover`)
- Modify: `style.css:426-444` (`.followup-btn`)
- Modify: `style.css:590-628` (`#submit-guess`, `#request-hint`, `#give-up-btn`, disabled states)
- Modify: `style.css:634-641` (`.correct`, `.incorrect`)
- Modify: `style.css:1057-1062` (`.share-button.copied`)
- Modify: `style.css:1080-1084` (`.view-details-link:hover`)
- Test: `tests/test_css_quality.py`

**Interfaces:**
- Consumes: `:root` selector in `style.css`
- Produces: Centralized CSS variables for theme hovers (`--primary-hover`), actions (`--reveal-blue`, `--reveal-hover`), and status colors (`--success-color`, `--danger-color`, `--warning-color`, `--disabled-color`, `--copied-color`).

- [ ] **Step 1: Write test for new design tokens and replacement of hardcoded values**

Add to `tests/test_css_quality.py`:
```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py`
Expected: FAIL with missing tokens

- [ ] **Step 3: Define tokens in `:root` and replace hardcoded colors in `style.css`**

In `:root`:
```css
:root {
    --primary-color: #0C2340;
    --primary-hover: #1a3a63;
    --secondary-color: #C4CED3;
    --background-color: #f4f4f4;
    --text-color: #333;
    --card-bg: #ffffff;
    --reveal-color: #1d4ed8;
    --reveal-hover: #1e40af;
    --success-color: #16a34a;
    --danger-color: #dc2626;
    --warning-color: #ffc107;
    --warning-hover: #e0a800;
    --disabled-color: #9ca3af;
    --copied-color: #28a745;
}
```
Replace the hardcoded colors across rules (`.reveal-link`, `.quiz-link`, `.back-link:hover`, `.followup-btn`, `#submit-guess:hover`, `#request-hint:hover`, `#give-up-btn`, `.correct`, `.incorrect`, `.share-button.copied`, `.view-details-link:hover`, `.disabled`).

- [ ] **Step 4: Run test to verify it passes**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add style.css tests/test_css_quality.py
git commit -m "style: define and use CSS custom properties for hover and status colors"
```

---

### Task 3: Accessibility & Focus Indicators

**Files:**
- Modify: `style.css`
- Test: `tests/test_css_quality.py`

**Interfaces:**
- Consumes: Interactive elements in the DOM (`a`, `button`, `input`, `[tabindex]`, `#score-display`)
- Produces: High-contrast `:focus-visible` styling with 2px primary offset ring.

- [ ] **Step 1: Write test for focus-visible styles**

Add to `tests/test_css_quality.py`:
```python
def test_focus_visible_styles_present():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert ":focus-visible" in content
    assert "outline: 2px solid var(--primary-color);" in content
    assert "outline-offset: 2px;" in content
```

- [ ] **Step 2: Run test to verify it fails**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py`
Expected: FAIL

- [ ] **Step 3: Add focus-visible rules in `style.css`**

Add focused rules:
```css
button:focus-visible,
a:focus-visible,
input:focus-visible,
[tabindex]:focus-visible {
    outline: 2px solid var(--primary-color);
    outline-offset: 2px;
}

#search-bar:focus-visible,
#guess-input:focus-visible {
    outline: 2px solid var(--primary-color);
    border-color: var(--primary-color);
}
```

- [ ] **Step 4: Run test to verify it passes**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add style.css tests/test_css_quality.py
git commit -m "style: add high-contrast focus-visible styles for keyboard accessibility"
```

---

### Task 4: Specificity Cleanups & Dead Rule Elimination

**Files:**
- Modify: `style.css:21-30` (`header`)
- Modify: `style.css:280-296` (`.action-link.disabled`)
- Modify: `style.css:838-872` (`.whats-new-section`)
- Modify: `style.css:910-912` (duplicate comment header)
- Modify: `style.css:948-960` (`#analytics-content .chart-grid`)
- Test: `tests/test_css_quality.py`

**Interfaces:**
- Consumes: Specificity and layout rules for analytics and instruction pages
- Produces: Clean, standard CSS without redundant comments or `!important` declarations.

- [ ] **Step 1: Write test for clean specificity and removal of dead declarations**

Add to `tests/test_css_quality.py`:
```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py`
Expected: FAIL

- [ ] **Step 3: Refactor rules in `style.css`**

1. On `header`: remove `border-bottom: 4px solid var(--primary-color);` (matches background).
2. On `.action-link.disabled`: consolidate styles, removing duplicated `.quiz-link.disabled:hover` block.
3. In `.whats-new-section`: replace `!important` with proper scoped descendant selectors (`.instructions-container .whats-new-section h2`, etc.).
4. Remove duplicate `/* Autocomplete Styles */` comment.
5. In `#analytics-content .chart-grid`: clean up `!important` flags and remove the redundant `margin-top: 2rem` line.

- [ ] **Step 4: Run test to verify it passes**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add style.css tests/test_css_quality.py
git commit -m "style: remove dead rules, redundant comments, and unwarranted !important flags"
```

---

### Task 5: Fluid Responsive Grid & Query Alignment

**Files:**
- Modify: `style.css:159-165` (`.gallery`)
- Modify: `style.css:796-825` (gallery media queries)
- Modify: `style.css:1092-1111` (`.tribute-layout`)
- Test: `tests/test_css_quality.py`

**Interfaces:**
- Consumes: Gallery layout and tribute layout media queries
- Produces: Fluid `grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr))` and cohesive responsive rules.

- [ ] **Step 1: Write test for fluid gallery grid**

Add to `tests/test_css_quality.py`:
```python
def test_fluid_gallery_grid_definition():
    content = STYLE_CSS.read_text(encoding="utf-8")
    assert "grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr));" in content
```

- [ ] **Step 2: Run test to verify it fails**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py`
Expected: FAIL

- [ ] **Step 3: Update `.gallery` and clean redundant breakpoint overrides in `style.css`**

Set:
```css
.gallery {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(min(100%, 280px), 1fr));
    gap: 1.25rem;
    padding-top: 0.5rem;
}
```
Remove the cascading step-downs (`300px`, `280px`, `250px`) in 992px, 768px, and 480px queries, retaining only necessary layout gap adjustments.

- [ ] **Step 4: Run test to verify it passes**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add style.css tests/test_css_quality.py
git commit -m "style: modernize gallery grid using fluid minmax and clean redundant breakpoints"
```

---

### Task 6: Full Regression Verification

**Files:**
- Test: `tests/test_css_quality.py`
- Test: `tests/unit/page_generator/test_html_performance.py`

- [ ] **Step 1: Run all unit and CSS quality tests**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py tests/unit/page_generator/test_html_performance.py`
Expected: All tests PASS

- [ ] **Step 2: Final commit and cleanup**

```bash
git status
```
