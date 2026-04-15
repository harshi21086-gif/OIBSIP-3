# 🔐 Advanced Password Generator

A fully-featured password generator built with Python and Tkinter GUI.

## Features

- 🎛️ Adjustable password length (6–64 characters)
- 🔤 Customizable character sets — uppercase, lowercase, numbers, symbols
- 🚫 Exclude ambiguous characters (O, 0, l, 1, |…)
- ✅ Guarantee at least one character from each selected set
- ✏️ Exclude specific characters manually
- 📊 Live strength meter with entropy calculation (bits)
- 📋 One-click copy to clipboard
- 🗂️ Batch generate 5 passwords at once

## Requirements

- Python 3.x
- Tkinter (built-in with Python)
- pyperclip (optional, for better clipboard support)

## Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git

# Navigate into the folder
cd YOUR_REPO_NAME

# (Optional) Install pyperclip for clipboard support
pip install pyperclip
```

## Usage

```bash
python password_generator.py
```

## Password Strength Levels

| Entropy (bits) | Strength     |
|---------------|--------------|
| < 28          | Very Weak    |
| 28 – 36       | Weak         |
| 36 – 60       | Fair         |
| 60 – 80       | Strong       |
| 80 – 100      | Very Strong  |
| 100+          | Excellent    |

## Security

This project uses Python's `secrets` module for cryptographically secure random generation — **not** `random`, which is not suitable for passwords.

## License

MIT License — free to use and modify.
