# 🤖 Jarvis: Voice-Controlled AI Assistant for Windows

**Say "Jarvis", then tell your PC what to do.**

Jarvis is a voice assistant that turns spoken requests into real actions on your Windows desktop: opening apps, searching the web, sending WhatsApp messages, taking notes, doing calculations and writing Python code. It uses a **local LLM** through [Ollama](https://ollama.com) to decide what to do, and [LangChain](https://www.langchain.com) agents to do it.

---

## ✨ Features

| Capability | What it does | Example command |
|---|---|---|
| 🚀 Open apps and sites | Opens Gmail, LinkedIn, LeetCode, GitHub, or any app found in the Start menu | *"Open Notepad"* |
| ❌ Close apps | Closes WhatsApp, Notepad, VS Code, Chrome, Calculator or File Explorer | *"Close Chrome"* |
| 🔎 Google search | Searches in a new Chrome tab | *"Search Google for LangChain agents"* |
| ▶️ YouTube search | Searches within an open YouTube tab | *"Search YouTube for Python tutorials"* |
| 💬 WhatsApp messaging | Finds a contact or group, types the message and asks before sending | *"Message Ravi that I'll be late"* |
| 📝 Notepad dictation | Appends text to the open document | *"Write 'buy groceries' in Notepad"* |
| 🧮 Calculator | Performs calculations in Windows Calculator | *"What is 45 plus 20 in Calculator?"* |
| 💻 Code writing | Writes a Python program in VS Code and runs it after you approve | *"Write a palindrome program"* |

### Highlights

- **Wake word activation:** stays in standby until it hears "Jarvis".
- **Local reasoning:** the language model runs on your own machine, with no LLM API key.
- **Confirmation before risky actions:** asks before sending a message or running code.
- **Adaptive listening:** adjusts to background noise and waits longer during long sentences.
- **Conversation memory:** remembers context within a session and summarizes older messages.
- **Spoken replies:** uses the built-in Windows text-to-speech (Zira voice, if installed).

---

## 🧠 How It Works

1. `voice.py` records from the microphone, detects when you stop speaking and converts speech to text.
2. `main.py` passes the text to a LangChain agent.
3. The agent picks the right tool and carries out the action.
4. Jarvis speaks the result back to you.

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| LLM | `qwen3.5:4b` via Ollama |
| Agent framework | LangChain |
| Desktop automation | PyAutoGUI |
| Audio capture | sounddevice |
| Speech-to-text | SpeechRecognition (Google Web Speech API) |
| Text-to-speech | Windows SAPI (pywin32) |

---

## 📦 Installation

### Prerequisites

- Windows 10 or 11
- Python 3.10 or newer
- [Ollama](https://ollama.com/download)
- A working microphone and an internet connection
- Google Chrome, set as the default browser
- *Optional:* WhatsApp Desktop (signed in) for messaging
- *Optional:* VS Code with the Python extension, and the `code` command on your PATH

### Setup

```bash
# 1. Clone the repository
git clone https://github.com/<your-username>/jarvis.git
cd jarvis

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install langchain langchain-ollama pyautogui sounddevice SpeechRecognition pywin32

# 4. Download the model
ollama pull qwen3.5:4b

# 5. Start Jarvis
python main.py
```

---

## 🎙️ Usage

| Say | Result |
|---|---|
| **"Jarvis"** | Wakes the assistant |
| *Any command* | Jarvis carries it out and replies |
| **"Deactivate"** | Returns to standby |
| **"Goodbye Jarvis"** | Shuts the program down (while active) |

Speak after the beep.

---

## 📁 Project Structure

```
jarvis/
├── main.py      # Agent, tools and conversation loop
├── voice.py     # Speech recognition and text-to-speech
└── README.md
```

---

## ⚙️ Customization

- **Change the model:** edit the `ChatOllama(...)` line in `main.py`. Choose a model that supports tool calling.
- **Change the greetings:** edit the `wake_response` list in `main.py` to use your own name.
- **Add websites:** extend the `websites` dictionary in `open_application`.
- **Add a skill:** write a function with the `@tool` decorator and add it to the `tools` list.
- **Change the recognition language:** edit `language="en-IN"` in `voice.py`.

---

## 🔒 Privacy and Safety

- The LLM runs locally, but **recorded speech is sent to Google** for transcription.
- Jarvis controls your real keyboard. Avoid typing or switching windows while it is working.
- Read any generated code before you approve running it.
- Code files are saved in your user home folder. **A file with the same name is overwritten.**

---

## ⚠️ Known Limitations

- Works on Windows only.
- Actions rely on window titles and keyboard shortcuts, so app updates or a different display language can break them.
- Apps opened through Start menu search are not verified as launched.
- Text is typed with PyAutoGUI, which does not handle non-English characters or emoji.
- VS Code auto-indent and auto-complete can alter typed code.

---

## 🗺️ Roadmap

- [ ] Offline speech recognition
- [ ] Write code files directly instead of simulating typing
- [ ] Configuration file for name, voice and model
- [ ] More app integrations

---

## 🤝 Contributing

Contributions are welcome. Fork the repository, create a feature branch and open a pull request.

---

⭐ **If you find this project useful, consider giving it a star.**