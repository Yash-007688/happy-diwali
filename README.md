# Happy Diwali Greeting

This is a small Python Tkinter program that draws a rangoli, displays "Happy Diwali" in the center, and shows animated fireworks against a black sky.

Requirements

- Python 3.x (Tkinter included in standard library; on Windows, the standard installer includes it)

Run

Open PowerShell and run:

```powershell
python "c:\Users\YASH\Downloads\happy diwali\diwali_greeting.py"
```

Notes

- The animation is simple and uses Tkinter canvas drawing and after() loops.
- Resize the `WIDTH` and `HEIGHT` constants in `diwali_greeting.py` if you want a different window size.

Web version

- A browser-friendly version is included: open `index.html` in your browser to see the rangoli and fireworks animation implemented in HTML/CSS/JavaScript.

Flask server

You can serve the web version using Flask (this repo includes a minimal `app.py`):

1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv ; .\.venv\Scripts\Activate.ps1 ; pip install -r requirements.txt
```

2. Run the Flask app:

```powershell
python app.py
```

Then open http://127.0.0.1:5000 in your browser.

