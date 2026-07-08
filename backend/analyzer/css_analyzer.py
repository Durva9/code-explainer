"""
Explains CSS rule-by-rule: what the selector targets, and what each property does.
"""
import re

PROPERTY_MEANINGS = {
    "display": "controls how this element is laid out (e.g. block, flex, grid, none/hidden).",
    "position": "controls how this element is positioned relative to the normal page flow (static, relative, absolute, fixed, sticky).",
    "top": "sets the distance from the top edge (used with position).",
    "left": "sets the distance from the left edge (used with position).",
    "right": "sets the distance from the right edge (used with position).",
    "bottom": "sets the distance from the bottom edge (used with position).",
    "flex": "controls how this element grows/shrinks inside a flex container.",
    "flex-direction": "sets whether flex children are laid out in a row or column.",
    "justify-content": "controls horizontal alignment/spacing of children inside a flex container.",
    "align-items": "controls vertical alignment of children inside a flex container.",
    "grid-template-columns": "defines the number and size of columns in a CSS grid layout.",
    "gap": "sets the spacing between flex/grid children.",
    "color": "sets the text color.",
    "background": "sets the background (color/image/gradient) of the element.",
    "background-color": "sets the solid background color of the element.",
    "margin": "sets space outside the element's border, pushing away neighboring elements.",
    "padding": "sets space inside the element's border, between the border and its content.",
    "border": "draws a line around the element's edge.",
    "border-radius": "rounds the corners of the element.",
    "width": "sets the element's width.",
    "height": "sets the element's height.",
    "font-size": "sets the size of the text.",
    "font-family": "sets which typeface(s) the text is displayed in.",
    "font-weight": "sets how bold the text is.",
    "text-align": "sets horizontal alignment of text (left, center, right).",
    "line-height": "sets the vertical spacing between lines of text.",
    "opacity": "sets how transparent the element is (0 = invisible, 1 = fully solid).",
    "transition": "smoothly animates a property change over time instead of it happening instantly.",
    "animation": "applies a named @keyframes animation to this element.",
    "transform": "applies a visual transformation (rotate, scale, move, skew) without affecting layout flow.",
    "box-shadow": "adds a drop shadow around the element.",
    "overflow": "controls what happens to content that doesn't fit in the element's box (scroll, hide, or show anyway).",
    "cursor": "sets the mouse cursor icon shown when hovering this element.",
    "z-index": "controls stacking order — higher values appear in front of lower ones.",
}


def _explain_selector(selector: str) -> str:
    selector = selector.strip()
    parts = []
    if selector.startswith("@media"):
        return f"A media query — applies the rules inside it only when the condition '{selector}' matches (e.g. a certain screen width)."
    if selector.startswith("@keyframes"):
        return f"Defines a named animation sequence ('{selector}') that can be applied to elements via the 'animation' property."
    if "," in selector:
        return "Applies the same styles to every selector listed (comma-separated), " + " and ".join(_explain_selector(s) for s in selector.split(","))
    if selector.startswith("."):
        parts.append(f"every element with class '{selector[1:].split(':')[0].split(' ')[0]}'")
    elif selector.startswith("#"):
        parts.append(f"the single element with id '{selector[1:].split(':')[0]}'")
    elif selector == "*":
        parts.append("every element on the page")
    elif ":" in selector:
        base, _, pseudo = selector.partition(":")
        base_txt = f"'{base}'" if base else "the element"
        parts.append(f"{base_txt} elements, but only in their ':{pseudo}' state (e.g. hover, focus, first-child)")
    else:
        parts.append(f"every '{selector}' element")
    return "targets " + parts[0] + "."


def explain_css(source: str):
    # strip comments
    source = re.sub(r"/\*.*?\*/", "", source, flags=re.S)
    results = []
    rule_pattern = re.compile(r"([^{}]+)\{([^{}]*)\}", re.S)
    for match in rule_pattern.finditer(source):
        selector = match.group(1).strip()
        body = match.group(2).strip()
        line = source[: match.start()].count("\n") + 1
        if not selector:
            continue
        selector_expl = _explain_selector(selector)
        results.append({"line": line, "code": selector + " { ... }", "explanation": f"This rule {selector_expl}"})

        for decl in body.split(";"):
            decl = decl.strip()
            if not decl or ":" not in decl:
                continue
            prop, _, val = decl.partition(":")
            prop = prop.strip()
            val = val.strip()
            meaning = PROPERTY_MEANINGS.get(prop, "sets a visual/layout property.")
            results.append({
                "line": line,
                "code": f"{prop}: {val};",
                "explanation": f"'{prop}' {meaning} Here it's set to '{val}'.",
            })
    if not results:
        return [{"line": 1, "code": "", "explanation": "No CSS rules could be parsed from this file."}]
    return results
