# Disabled Action Links Accessibility Fix Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Restore `cursor: not-allowed` on disabled action links while keeping completed quizzes non-navigable and semantically disabled.

**Architecture:** CSS keeps the visual disabled state; JavaScript adds ARIA/tab-order attributes and a delegated click guard on the gallery grid. A CSS-source test parses rule blocks instead of fixed character windows.

**Tech Stack:** CSS, vanilla JavaScript (ES modules), Vitest + jsdom, pytest, Firebase emulator via `npm test`.

**Spec:** `docs/superpowers/specs/2026-11-29-disabled-action-links-design.md`

## Global Constraints

- Work on branch `feature/css-improvements`, PR #185, base `master`; do not merge or close the PR.
- Push follow-up commits only; do not force-push.
- Preserve brand colors, animations, card layouts, and JS-targeted DOM classes.
- Use `./venv_new.nosync/bin/pytest` for Python tests; bare `pytest` is not the verified runner.
- Use `node_modules/.bin/vitest run` for focused JS tests and official `npm test` for emulator-backed JS verification.
- Full verification is `./run_tests.sh`; expected total is 467 passing tests across all four layers.
- `run_tests.sh` regenerates `admin_data.json`; restore it with `git restore -- admin_data.json` if it becomes dirty.
- Only modify tracked source/tests plus the design and plan docs; leave pre-existing untracked files alone.

## Review Focus

- Nested targets inside a disabled link must be blocked → Task 2 dispatches the click from a nested `<span>`.
- Disabled links must keep their `href` so the existing gallery semantics stay intact → Task 2 asserts the `href` is unchanged.
- Non-completed quiz links must remain enabled and focusable → Task 2 asserts they have neither `aria-disabled` nor `tabindex`.
- `cursor: not-allowed` must actually be reachable → Task 1 asserts the disabled rule has the cursor and no `pointer-events: none`.
- The box-sizing regression test must not depend on character offsets → Task 1 parses the full `#guess-input` rule block.
- Middle-click, context menu, and drag must not bypass the guard → Final review adds `auxclick`, `contextmenu`, and `dragstart` jsdom tests plus a Playwright primary/middle-click test.
- The browser must actually prevent navigation, not just cancel a synthetic event → Final review adds a Chromium E2E case that seeds completion state and checks URL and tab count.

---

### Task 1: CSS and CSS test hardening

**Files:**
- Modify: `style.css:321-328`
- Modify: `tests/test_css_quality.py:1-14`
- Create: `docs/superpowers/specs/2026-11-29-disabled-action-links-design.md`
- Create: `docs/superpowers/plans/2026-11-29-disabled-action-links.md`

**Interfaces:**
- Produces: `_rule_block(content: str, selector: str) -> str` in `tests/test_css_quality.py`; returns the complete CSS rule text for an exact selector.

- [ ] **Step 1: Write the failing test and replace the brittle assertion**

Add `_rule_block` and `test_disabled_action_link_keeps_cursor_feedback`, and rewrite `test_redundant_component_box_sizing_removed` to use `_rule_block`:

```python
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

def test_redundant_component_box_sizing_removed():
    block = _rule_block(STYLE_CSS.read_text(encoding="utf-8"), "#guess-input")
    assert "box-sizing: border-box;" not in block

def test_disabled_action_link_keeps_cursor_feedback():
    block = _rule_block(STYLE_CSS.read_text(encoding="utf-8"), ".action-link.disabled")
    assert "cursor: not-allowed;" in block
    assert "pointer-events: none;" not in block
```

- [ ] **Step 2: Run the focused test to verify it fails**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py -v`

Expected: `test_disabled_action_link_keeps_cursor_feedback` FAILS on `pointer-events: none;`; all other tests pass, including the rewritten box-sizing test.

- [ ] **Step 3: Implement the minimal CSS change**

Remove only the `pointer-events: none;` declaration from the `.action-link.disabled` rule in `style.css`. Keep `cursor: not-allowed;`, `background-color`, `color`, `transform`, and `box-shadow` unchanged.

- [ ] **Step 4: Run the focused test to verify it passes**

Run: `./venv_new.nosync/bin/pytest tests/test_css_quality.py -v`

Expected: 14 tests pass.

- [ ] **Step 5: Commit**

```bash
git add docs/superpowers/specs/2026-11-29-disabled-action-links-design.md docs/superpowers/plans/2026-11-29-disabled-action-links.md style.css tests/test_css_quality.py
git commit -m "fix: restore disabled action link cursor feedback"
```

### Task 2: Disabled quiz link semantics and click guard

**Files:**
- Modify: `js/index.js:54-62`
- Modify: `js/index.js:75-82`
- Test: `tests/js/index.test.js:75-86`

**Interfaces:**
- Consumes: `galleryGrid` element and the `.action-link.disabled` class from `style.css`.
- Produces: no exported API change; completed `.quiz-link` elements gain `aria-disabled="true"` and `tabindex="-1"`, and clicks on `.action-link.disabled` inside `galleryGrid` are canceled.

- [ ] **Step 1: Write the failing tests**

Add these two tests after `should mark completed puzzles visually` in `tests/js/index.test.js`:

```js
it('should expose completed quiz links as disabled without removing href', async () => {
    global.localStorage.setItem('nameThatYankeeCompletedPuzzles', JSON.stringify(['2025-05-15']));

    await initIndex();

    const containers = document.querySelectorAll('.gallery-container');
    const completedQuiz = containers[0].querySelector('.quiz-link');
    const openQuiz = containers[1].querySelector('.quiz-link');

    expect(completedQuiz.getAttribute('href')).toBe('quiz.html?date=2025-05-15');
    expect(completedQuiz.getAttribute('aria-disabled')).toBe('true');
    expect(completedQuiz.getAttribute('tabindex')).toBe('-1');
    expect(openQuiz.hasAttribute('aria-disabled')).toBe(false);
    expect(openQuiz.hasAttribute('tabindex')).toBe(false);
});

it('should prevent navigation when a nested element in a disabled quiz link is clicked', async () => {
    global.localStorage.setItem('nameThatYankeeCompletedPuzzles', JSON.stringify(['2025-05-15']));
    await initIndex();

    const quizLink = document.querySelector('.gallery-container .quiz-link');
    const label = document.createElement('span');
    label.textContent = 'Quiz';
    quizLink.appendChild(label);

    const event = new MouseEvent('click', { bubbles: true, cancelable: true });
    label.dispatchEvent(event);

    expect(event.defaultPrevented).toBe(true);
});
```

- [ ] **Step 2: Run the focused test to verify it fails**

Run: `node_modules/.bin/vitest run tests/js/index.test.js`

Expected: two FAILURES — `aria-disabled` is `null` instead of `"true"`, and `event.defaultPrevented` is `false`.

- [ ] **Step 3: Implement the minimal JS change**

In `js/index.js`, inside `updateCompletedUI()`, after `quizLink.classList.add('disabled')`, set `aria-disabled="true"` and `tabindex="-1"` on `quizLink`.

After the existing `.reveal-link` click listeners in `initIndex()`, create a named delegated handler on `galleryGrid` that calls `event.preventDefault()` when `event.target.closest?.('.action-link.disabled')` matches, and register it for `click`, `auxclick`, `contextmenu`, and `dragstart`.

- [ ] **Step 4: Run the focused test to verify it passes**

Run: `node_modules/.bin/vitest run tests/js/index.test.js`

Expected: 11 tests pass (including the final-review `auxclick`, `contextmenu`, and `dragstart` cases).

- [ ] **Step 5: Run full verification**

Run: `./run_tests.sh`

Expected: 278 Python unit, 5 automation, 62 E2E/accessibility, and 128 JavaScript/Firebase tests pass; script prints `SUCCESS! ALL TESTS PASSED ACROSS ALL LAYERS!`.

Then run `git status --short`; if `admin_data.json` is modified, run `git restore -- admin_data.json`.

- [ ] **Step 6: Commit and push**

```bash
git add js/index.js tests/js/index.test.js
git commit -m "fix: make disabled quiz links non-navigable and accessible"
git push origin feature/css-improvements
```

- [ ] **Step 7: Report back**

Reply to the two actionable PR review comments with the fix summary and the new full-suite result. Do not merge or close PR #185.

## Final Review Follow-up

Whole-branch review found that a `click`-only guard still allowed middle-click navigation via `auxclick`, plus context-menu and drag routes. The guard is now a named handler registered for `click`, `auxclick`, `contextmenu`, and `dragstart`. Added jsdom regression tests for all three additional events and a Playwright test that seeds completion state and verifies both primary and middle clicks leave the user on the index page.
