"""
Starts a local server for the Code Explainer frontend and automatically
opens it in your default browser. Run this instead of `python -m http.server`.

Usage:
    python serve.py
"""
import http.server
import socketserver
import webbrowser
import threading

PORT = 5500
URL = f"http://localhost:{PORT}"


def open_browser():
    webbrowser.open(URL)


if __name__ == "__main__":
    handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("", PORT), handler) as httpd:
        print(f"Serving Code Explainer frontend at {URL}")
        print("Opening your browser automatically...")
        print("Press Ctrl+C to stop.")
        threading.Timer(0.7, open_browser).start()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")