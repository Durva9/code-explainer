"""
Explains JavaScript/TypeScript line-by-line using pattern-based heuristics.
(No JS parser dependency needed — this covers the vast majority of real-world lines.)
"""
import re

PATTERNS = [
    (re.compile(r"^\s*import\s.*from\s+['\"]"), "Imports code (functions/components/values) from another file or package so it can be used here."),
    (re.compile(r"^\s*const\s+\{.*\}\s*=\s*require\("), "Imports code from another file/package using Node's CommonJS 'require' syntax."),
    (re.compile(r"^\s*export\s+default"), "Makes this the main/default thing other files get when they import from this file."),
    (re.compile(r"^\s*export\s+"), "Makes this value/function/class available for other files to import."),
    (re.compile(r"^\s*(async\s+)?function\s*\*?\s*\w*\s*\("), "Defines a function — a reusable block of code that runs only when called."),
    (re.compile(r"=>\s*\{?"), "Defines an arrow function — a shorthand way of writing a function, commonly used for callbacks."),
    (re.compile(r"^\s*(const|let|var)\s+\w+\s*="), "Declares a variable and assigns it a starting value."),
    (re.compile(r"^\s*(const|let|var)\s+\{"), "Declares variables by 'destructuring' (unpacking) fields out of an object."),
    (re.compile(r"^\s*(const|let|var)\s+\["), "Declares variables by 'destructuring' (unpacking) values out of an array."),
    (re.compile(r"^\s*class\s+\w+"), "Defines a class — a blueprint for creating objects with shared structure and behavior."),
    (re.compile(r"^\s*if\s*\("), "Checks a condition; the block that follows only runs if it's true."),
    (re.compile(r"^\s*}\s*else\s*if\s*\("), "Checks another condition, only evaluated if the earlier 'if' was false."),
    (re.compile(r"^\s*}\s*else\s*\{?"), "Runs as a fallback when none of the earlier 'if'/'else if' conditions were true."),
    (re.compile(r"^\s*for\s*\("), "A loop that repeats a block of code, typically a fixed number of times or once per item in a collection."),
    (re.compile(r"^\s*while\s*\("), "A loop that keeps repeating a block of code as long as its condition stays true."),
    (re.compile(r"^\s*switch\s*\("), "Checks a value against several possible cases and runs the matching one."),
    (re.compile(r"^\s*case\s+"), "One possible match inside a 'switch' statement."),
    (re.compile(r"^\s*try\s*\{"), "Attempts to run risky code; if it throws an error, control passes to the 'catch' block instead of crashing."),
    (re.compile(r"^\s*}\s*catch\s*\("), "Handles an error thrown in the preceding 'try' block."),
    (re.compile(r"^\s*}\s*finally\s*\{?"), "Runs regardless of whether the 'try' block succeeded or threw an error — used for cleanup."),
    (re.compile(r"^\s*return\b"), "Exits the current function, optionally sending a value back to whoever called it."),
    (re.compile(r"\.addEventListener\("), "Attaches an event listener — code that runs automatically whenever a specific user action (click, keypress, etc.) happens."),
    (re.compile(r"console\.log\("), "Prints a value to the browser/terminal console — used for debugging, not shown to end users."),
    (re.compile(r"\bfetch\("), "Sends an HTTP request (commonly to a backend API) and returns a Promise with the response."),
    (re.compile(r"\.then\("), "Runs this code once the Promise above it resolves successfully."),
    (re.compile(r"\bawait\b"), "Pauses this async function until the Promise on this line finishes, then continues with its result."),
    (re.compile(r"JSON\.parse\("), "Converts a JSON-formatted string into a real JavaScript object/array."),
    (re.compile(r"JSON\.stringify\("), "Converts a JavaScript object/array into a JSON-formatted string (e.g. to send over the network)."),
    (re.compile(r"document\.querySelector"), "Finds an HTML element on the page so it can be read or modified."),
    (re.compile(r"document\.getElementById"), "Finds an HTML element on the page by its 'id' attribute."),
    (re.compile(r"\.innerHTML\s*="), "Replaces the HTML content inside an element with new content."),
    (re.compile(r"^\s*import\s"), "Imports code from another module."),
]

GENERIC_FALLBACK = "Executes a JavaScript statement/expression."


def explain_js(source: str):
    results = []
    for i, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("//") or line.startswith("/*") or line.startswith("*"):
            results.append({"line": i, "code": line, "explanation": "A comment — plain-English notes for humans reading the code; the computer ignores it."})
            continue

        explanation = None
        for pattern, text in PATTERNS:
            if pattern.search(line):
                explanation = text
                break
        if explanation is None:
            if line in ("{", "}", "});", "})", ");"):
                explanation = "Closes off a block/function/call opened on an earlier line."
            elif "=" in line and not line.startswith("=="):
                explanation = "Assigns or updates a value."
            else:
                explanation = GENERIC_FALLBACK

        results.append({"line": i, "code": line, "explanation": explanation})
    return results
