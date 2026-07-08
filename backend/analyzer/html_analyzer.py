"""
Explains HTML tag-by-tag using Python's built-in html.parser.
"""
from html.parser import HTMLParser

TAG_MEANINGS = {
    "html": "The root element — wraps the entire HTML document.",
    "head": "Holds metadata about the page (title, linked stylesheets/scripts) that isn't directly shown on screen.",
    "body": "Holds everything actually visible on the page.",
    "title": "Sets the text shown in the browser tab.",
    "meta": "Provides metadata (like character encoding or mobile viewport settings) that browsers/search engines use but users don't see.",
    "link": "Links an external resource into the page — most commonly a CSS stylesheet.",
    "script": "Embeds or links JavaScript code that adds interactivity to the page.",
    "style": "Embeds CSS directly inside the HTML file.",
    "div": "A generic container used to group other elements together, usually for styling/layout purposes.",
    "span": "A generic inline container, used to style/target a small piece of text without breaking the line.",
    "p": "A paragraph of text.",
    "h1": "A top-level heading — the most important title on the page/section.",
    "h2": "A second-level heading.",
    "h3": "A third-level heading.",
    "a": "A hyperlink — clicking it navigates somewhere (another page, section, or file).",
    "img": "Displays an image.",
    "ul": "An unordered (bulleted) list.",
    "ol": "An ordered (numbered) list.",
    "li": "A single item inside a list.",
    "form": "A container for input fields that collects user input to be submitted (usually to a backend).",
    "input": "A field where the user types or selects a value (text, checkbox, radio, file, etc. depending on its 'type').",
    "button": "A clickable button, usually triggering a JavaScript action or form submission.",
    "label": "A caption tied to a form field, describing what it's for.",
    "table": "A table for displaying data in rows and columns.",
    "tr": "A single row inside a table.",
    "td": "A single cell of data inside a table row.",
    "th": "A header cell inside a table (bold/labelled by default).",
    "nav": "Marks a section of navigation links.",
    "header": "Marks the introductory/header section of a page or section.",
    "footer": "Marks the closing/footer section of a page or section.",
    "section": "Marks a distinct, thematically-grouped section of the page.",
    "main": "Marks the primary/unique content area of the page (there should be only one per page).",
    "select": "A dropdown menu the user can choose an option from.",
    "option": "A single choice inside a <select> dropdown.",
    "textarea": "A multi-line text input box.",
    "canvas": "A blank drawable area, usually drawn into via JavaScript (e.g. for graphics/games/charts).",
    "iframe": "Embeds another web page inside this one.",
    "svg": "An embedded vector graphic, drawn using shape instructions rather than pixels.",
}

ATTR_MEANINGS = {
    "class": "assigns one or more CSS classes, used to style this element or select it from JavaScript.",
    "id": "gives this element a unique identifier, used to style or target it specifically.",
    "src": "points to the file (image, script, etc.) this element should load.",
    "href": "points to the destination this link should navigate to.",
    "alt": "provides fallback/accessibility text describing the image, shown if it fails to load or read aloud by screen readers.",
    "type": "specifies the exact kind/behavior of this element (e.g. an input's type: text, password, checkbox).",
    "name": "labels this field so its value can be identified when the form is submitted.",
    "placeholder": "shows light grey hint text inside an empty input field.",
    "value": "sets the current value held by this field.",
    "onclick": "runs the given JavaScript directly when this element is clicked (inline event handler).",
    "style": "applies CSS directly to this one element, overriding external stylesheets.",
    "required": "tells the browser this field must be filled before the form can be submitted.",
    "disabled": "makes this element non-interactive/greyed out.",
    "checked": "marks a checkbox/radio button as pre-selected.",
    "for": "connects a <label> to the form field it describes, by matching that field's id.",
    "rel": "describes the relationship between this document and the linked resource (e.g. 'stylesheet').",
}


class _Explainer(HTMLParser):
    def __init__(self):
        super().__init__()
        self.results = []

    def handle_starttag(self, tag, attrs):
        line = self.getpos()[0]
        meaning = TAG_MEANINGS.get(tag, f"An HTML '<{tag}>' element.")
        attr_notes = []
        for k, v in attrs:
            if k in ATTR_MEANINGS:
                attr_notes.append(f"'{k}=\"{v}\"' {ATTR_MEANINGS[k]}")
        attr_txt = (" Also: " + "; ".join(attr_notes) + ".") if attr_notes else ""
        self.results.append({
            "line": line,
            "code": self.get_starttag_text() or f"<{tag}>",
            "explanation": meaning + attr_txt,
        })

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def explain_html(source: str):
    parser = _Explainer()
    try:
        parser.feed(source)
    except Exception:
        pass
    if not parser.results:
        return [{"line": 1, "code": "", "explanation": "Couldn't fully parse this HTML file — it may be a fragment or contain unusual syntax."}]
    return parser.results
