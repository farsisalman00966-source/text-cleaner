# Text Cleaner 2.0

A small Windows app that turns messy lists of names into clean ones. Paste an author list from a journal article, a web page or an email, and get back just the names: one per line, and as a single comma-separated line you can copy.

For example, this:

```text
1. John Smith¹*, Mary Jones, M.D.; Ali Khan (ali.khan@mail.com) and José García², et al.
```

becomes:

```text
John Smith
Mary Jones, M.D.
Ali Khan
José García
```

## Download

Download [Text Cleaner 2.0.exe](release/Text%20Cleaner%202.0.exe) and open it. You don't need to install anything else, not even Python.

The app is not code-signed, so Windows may show a SmartScreen warning the first time. If the window does not open, install Microsoft's [WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/), which most Windows PCs already have.

## Use

1. Paste your text into the box.
2. Click **Clean**.
3. Click **Copy one-line result**, or select the names you want from the list.

The cleaning is done on your computer. Your text is not sent anywhere.

## What it does

- **Separates names** joined by commas, semicolons, "and", "&", slashes, bullets, numbers or line breaks.
- **Removes clutter** such as footnote marks, list numbers, emails, links, emoji, HTML tags, "et al." and university or hospital addresses.
- **Keeps the parts of a name together**, including titles, initials, degrees and suffixes: `Dr. Jean-Luc Picard`, `Helen Huang, M.S.`, `Harry J. Long III`.
- **Understands surname-first lists**, such as `Smith, John; Jones, Mary`.
- **Rejoins names** that were split across two lines.
- **Works with many scripts**, including Arabic, Urdu, Hindi and Chinese.

## Limits

The app works from patterns, not from a dictionary of names, so check the result before you use it.

- A footnote letter stuck to a surname, as in `Rybaka` for "Rybak" with the mark "a", can't be told apart from a real spelling.
- Digits inside a name are removed, not corrected: `J0hn` becomes `Jhn`.
- Repeated names are kept.

## Run from source

You need Windows and Python 3.13 to 3.15. In the project folder, run:

```bat
py -3 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

To use the cleaner in your own Python code:

```python
from text_cleaner_main import clean_names

clean_names("John Smith1; Mary Jones2")  # ["John Smith", "Mary Jones"]
```

`text_cleaner_main.py` uses only the standard library.

## Test and build

Run the tests:

```bat
py -3 -m unittest
```

To build the app, double-click `build.bat`. It sets up the environment, runs the tests and creates `release\Text Cleaner 2.0.exe`.

## Project files

| File | Purpose |
| --- | --- |
| `text_cleaner_main.py` | The name-cleaning rules |
| `main.py` | Opens the app window |
| `index.html` | The app's interface |
| `test_text_cleaner.py` | Tests for the cleaning rules |
| `build.bat` | Builds the Windows app |
