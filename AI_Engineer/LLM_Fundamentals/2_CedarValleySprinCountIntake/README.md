# VS Code Quick Reference

Welcome! This file is here to help you find your way around VS Code without needing to Google anything. Keep it open in a tab alongside your work.

---

## 📁 Files & Folders

### Create a new file

- Click the **New File** icon (📄) at the top of the Explorer panel on the left
- Or right-click any blank space in the Explorer panel → **New File**
- Give it a name including the extension (e.g. `analysis.py`, `notes.txt`)

### Open a file

- Click any filename in the Explorer panel on the left
- Single-click = preview (tab title will be in *italics*); double-click = open it properly

### Save a file

| Action | Mac | Windows |
| --- | --- | --- |
| Save | `Cmd + S` | `Ctrl + S` |
| Turn on Auto-Save | **File → Auto Save** | **File → Auto Save** |

> **Tip:** If you run your code and nothing seems to have changed, check that you've saved first.
> 

---

## 💻 The Terminal

The terminal is where you run your code and install packages. It appears as a panel at the bottom of the screen.

### Open a terminal

- **Terminal → New Terminal** from the top menu bar
- Or use the shortcut:

| Mac         | Windows     |
|-------------|-------------|
| `Ctrl + ` ` | `Ctrl + ` ` |

### Show/hide the terminal panel

| Mac         | Windows     |
|-------------|-------------|
| `Ctrl + ` ` | `Ctrl + ` ` |

### Open a second (or third) terminal

- Click the **+** icon in the top-right corner of the terminal panel
- Switch between terminals using the dropdown list that appears next to the **+**

> **Useful when:** you want one terminal running a process (like a server) while you use another to run other commands.
> 

### Stop something that's running

If your code is running and you want to cancel it:

| Mac | Windows |
| --- | --- |
| `Ctrl + C` | `Ctrl + C` |

### Clear the terminal output

| Mac | Windows |
| --- | --- |
| `Cmd + K` | `Ctrl + L` |

---

## ▶️ Running Your Code

There are three ways to run a Python file. Pick whichever feels natural.

### Option 1: Type it in the terminal (recommended)

Open a terminal and type:

```
python filename.py
```

Replace `filename.py` with your actual file name. This gives you the most control.

### Option 2: Right-click the file

Right-click anywhere in your code editor → **Run Python File in Terminal**

### Option 3: Click the Play button

Click the **▷** (triangle) button in the top-right corner of the editor window.

> **Note:** Options 2 and 3 open a new terminal automatically if one isn't open yet.
> 

---

## 🐍 Python Version / Environment

If you get an error like `ModuleNotFoundError` even though you installed a package, you might be using the wrong Python environment.

**To check or change it:**

1. Look at the bottom-left corner of the VSCode window — you'll see something like `Python 3.11.2`
2. Click on it
3. A menu will appear — select the environment that matches your project (usually the one that says `conda` or `venv` if you're using one, otherwise the default)

---

## 🖥️ Side-by-Side View (Split Editor)

Handy for viewing instructions or a data file while you write code.

**To split the editor:**

- Right-click a file tab → **Split Right**
- Or drag a tab to the right side of the screen

| Mac | Windows |
| --- | --- |
| `Cmd + \` | `Ctrl + \` |

---

## 🔍 Find & Replace in a File

| Action | Mac | Windows |
| --- | --- | --- |
| Find | `Cmd + F` | `Ctrl + F` |
| Find & Replace | `Cmd + H` | `Ctrl + H` |