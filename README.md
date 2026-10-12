# NexaBot – Offline Python Assistant 🤖

NexaBot is a desktop chatbot application built using **Python 3**, **Tkinter / ttk**, and **Object-Oriented Programming (OOP)**. It operates **100% offline** without calling any external APIs, cloud services, or Large Language Models (LLMs). All intelligence is powered by deterministic, local rule-based Natural Language Processing (NLP), token overlap algorithms, Abstract Syntax Tree (AST) mathematics evaluation, and local JSON knowledge files.

---

## 🔒 Strict "No API" & Privacy Policy

> **Important**: This project **does not use any external APIs or cloud AI services** (no OpenAI, no Gemini, no ChatGPT, no Claude, no Azure, no AWS).
>
> All processing happens locally on your computer.
> - **Zero API keys required**
> - **Zero internet connection required**
> - **100% Private**: Your messages never leave your machine
> - **Zero 3rd-Party Python Dependencies**: Runs entirely on the Python Standard Library

---

## ✨ Features

- **🎨 Modern Dark-Mode GUI**:
  - Built with native Python Tkinter / ttk.
  - Card-like, color-differentiated chat bubbles (distinct styling for user, bot, and system alerts).
  - Responsive layout (supports 800×600, 1024×768, 1280×720, 1920×1080) with dynamic text re-wrapping.
  - Smooth mousewheel scrolling and auto-scroll to the latest message.
  - Live **"● Offline"** emerald badge confirming local execution.
  - Natural local typing indicator (`🤖 NexaBot is thinking...`).
  - Clear Chat button with confirmation dialog.
  - About dialog and Conversation History viewer.

- **💬 Natural Conversation & Intent Detection**:
  - Deterministic text normalization: lowercasing, contraction expansion (e.g. *"what's"* → *"what is"*), punctuation stripping, and tokenization.
  - Intent scoring combining exact pattern matching, substring containment, Jaccard token overlap similarity, and keyword density.
  - Randomized response selection for natural variation.
  - Polite, helpful fallback responses when input confidence falls below threshold.

- **⏰ Smart Live System Features**:
  - **Live Time**: Fetches current machine clock via `datetime` (e.g., *"What time is it?"*, `/time`).
  - **Current Date**: Fetches current machine calendar (e.g., *"What is today's date?"*, `/date`).

- **🧮 Safe AST Calculator (Zero Unrestricted `eval()` Risk)**:
  - Parses arithmetic using Python's `ast` (Abstract Syntax Tree) module.
  - Whitelists only safe mathematical nodes (`+`, `-`, `*`, `/`, `//`, `%`, `**`, `^`, parentheses).
  - Protects against division by zero, exponentiation denial-of-service, and code execution injections.

- **🧠 Session Memory**:
  - Remembers the user's name during the active session (e.g., *"My name is Chinthani."* → *"Nice to meet you, Chinthani!"*).
  - Recalls user identity on inquiry (e.g., *"What is my name?"* → *"Your name is Chinthani! 👤"*).

- **📚 Dynamic Knowledge Expansion (Local Learning)**:
  - Teach the chatbot new question patterns and answers directly via the **"🧠 Teach Bot"** GUI dialog or the `/teach` command.
  - Updates are saved directly to `data/intents.json` without requiring application restart.

- **💾 Local Conversation History**:
  - Persists all interactions with sender, message text, and timestamps to `data/chat_history.json`.
  - Accessible via the **"📜 History"** button or `/history` command.

- **⚡ Slash Commands Support**:
  - `/help`: Detailed capabilities and command cheat sheet.
  - `/time`: Current system time.
  - `/date`: Current system date.
  - `/calc <expr>`: Safe arithmetic evaluation.
  - `/teach <intent> | <pattern> | <response>`: Add new knowledge.
  - `/clear`: Clear chat window and reset session memory.
  - `/about`: Architecture details.
  - `/history`: Message count and statistics.
  - `/exit`: Cleanly quit application.

---

## 🛠️ Technologies

| Component | Technology | Description |
|---|---|---|
| **Language** | Python 3 (3.8+) | Core application runtime |
| **GUI Framework** | Tkinter & ttk | Modern desktop interface with Canvas & Frame cards |
| **Knowledge Base** | JSON (`intents.json`) | Hierarchical intent rules, patterns, responses |
| **Persistence** | JSON (`chat_history.json`) | Local file storage for message history |
| **Mathematical Engine** | `ast` module | Safe Abstract Syntax Tree traversal without `eval()` |
| **Text Processing** | `re` (Regular Expressions) | Tokenization, contraction expansion, regex matching |
| **Time Services** | `datetime` | Local machine time and date retrieval |

---

## 🏛️ OOP Architecture

```
NexaBot/
│
├── main.py                     # Entry point (launches GUI or CLI terminal mode)
│
├── chatbot/                    # Chatbot Core Engine Package
│   ├── __init__.py             # Package exports
│   ├── engine.py               # ChatbotEngine orchestrator & message pipeline
│   ├── intents.py              # IntentMatcher, scoring algorithm, and JSON learning
│   ├── memory.py               # ConversationMemory (user identity & session turns)
│   └── calculator.py           # SafeCalculator (AST-based safe math evaluator)
│
├── gui/                        # Desktop Interface Package
│   ├── __init__.py             # Package exports
│   ├── app.py                  # ChatApplication (main window, layout, modals, events)
│   ├── chat_view.py            # ChatView (scrollable canvas, message bubble cards)
│   └── styles.py               # Design tokens, color palette, typography definitions
│
├── data/                       # Local JSON Storage
│   ├── intents.json            # Knowledge base (patterns, responses, keywords)
│   └── chat_history.json       # Persisted conversation logs
│
├── utils/                      # Utilities Package
│   ├── __init__.py             # Package exports
│   └── helpers.py              # Text normalization, contractions, timestamps, safe JSON I/O
│
├── tests/                      # Automated Test Suite
│   ├── __init__.py
│   ├── test_pychat.py          # Unit tests for NLP, calculator, memory, engine
│   └── test_gui.py             # GUI smoke tests for widgets, layout, resolution resizing
│
├── scripts/
│   └── verify_interactive_flow.py # Verification script running all required test queries
│
├── README.md                   # Comprehensive project documentation
└── requirements.txt            # Zero-dependency standard library manifest
```

### Class Hierarchy and Responsibilities

```text
ChatApplication (Tkinter GUI Window)
   │
   ├── ChatView (Scrollable Canvas Message Bubble Display)
   │
   └── ChatbotEngine (Pipeline Orchestrator)
         ├── SafeCalculator (AST Expression Evaluator)
         ├── ConversationMemory (Session Identity & History)
         ├── IntentMatcher (Token Overlap & Pattern Scoring)
         └── Data Files:
               ├── data/intents.json
               └── data/chat_history.json
```

---

## 🚀 Installation & Running

### Prerequisites
- Python 3.8 or higher installed on your computer (tested on Python 3.12).
- Standard library only. **No third-party pip packages needed!**

### Running the Desktop GUI Application
Open a terminal in the project directory and run:

```bash
python main.py
```

### Running in Headless / Terminal CLI Mode
If you prefer running in the terminal without a GUI (e.g., for automated testing or headless servers):

```bash
python main.py --cli
```

### Running Automated Unit Tests
To verify all components:

```bash
python -m unittest discover tests
```

### Running the Interactive Verification Script
To test all requested demonstration scenarios:

```bash
python scripts/verify_interactive_flow.py
```

---

## 💡 Example Questions & Interactions

### 1. Greetings
- *"Hello"*
- *"Hi"*
- *"Hey"*
- *"Good morning"*

### 2. General Conversation & Identity
- *"How are you?"*
- *"Who are you?"*
- *"What is your name?"*
- *"What can you do?"*
- *"Tell me a joke"*
- *"Tell me a fact"*

### 3. Live System Time and Date
- *"What time is it?"*
- *"What is today's date?"*
- *`/time`* or *`/date`*

### 4. Mathematical Expressions
- *"5 + 10"*
- *"20 * 4"*
- *"100 / 5"*
- *"25 - 7"*
- *"2 ** 3"*
- *"(15 + 5) * 3"*
- *"/calc 12 * 12"*

### 5. Session Memory
- User: *"My name is Chinthani."*
  - Bot: *"Nice to meet you, Chinthani! I have saved your name in local session memory. 😊"*
- User: *"What is my name?"*
  - Bot: *"Your name is Chinthani! 👤"*

### 6. Unknown Question Fallback
- *"xyz random question 123"*
  - Bot provides a helpful fallback message suggesting valid commands and offering to learn the new phrase.

### 7. Teaching the Bot New Knowledge
- In the GUI: Click the **"🧠 Teach Bot"** button in the bottom toolbar.
- Via Command: `/teach general_knowledge | what is python | Python is a versatile, high-level language!`
- Then ask: *"what is python"* → Bot instantly responds with the newly taught answer.

---

## 🎓 University Assignment Explanation Guide

When explaining this project to an academic lecturer or examiner:

1. **Rule-Based vs. Generative LLM**:
   - This chatbot is **rule-based and pattern-matching**. It is deterministic, predictable, and does not hallucinate.
   - It does not use deep neural network transformers or generative models; instead, it uses structured knowledge representation (`intents.json`) and string/token algorithms.

2. **Text Normalization Algorithm**:
   - Raw user input is preprocessed: converted to lowercase, contractions expanded (`what's` → `what is`), conversational punctuation removed, and whitespace normalized.

3. **Intent Matching & Scoring**:
   - A multi-tier scoring function is calculated:
     - Exact match score: `1.0`
     - Substring containment score: proportional to matched character length
     - Token overlap: **Jaccard Similarity** ($J = \frac{|A \cap B|}{|A \cup B|}$) between user input tokens and pattern tokens
     - Keyword density bonus for domain keywords
   - The intent with the highest score above a confidence threshold ($0.35$) is selected. Below this threshold, it triggers the fallback response.

4. **AST Calculator Security**:
   - Unrestricted `eval()` is a critical security vulnerability that allows remote code execution (e.g. `eval("__import__('os').system('...')")`).
   - NexaBot parses mathematical expressions into an Abstract Syntax Tree using Python's `ast` library and recursively evaluates only whitelisted `ast.BinOp`, `ast.UnaryOp`, and `ast.Constant` nodes. Any function call or variable identifier is immediately rejected.

5. **Separation of Concerns (OOP)**:
   - GUI (`gui/`) does not contain NLP logic or file I/O.
   - NLP Engine (`chatbot/`) has no dependence on Tkinter, allowing it to run in both GUI and CLI modes.
   - Persistence and helpers (`utils/`) handle serialization cleanly with robust error handling.

---

## 🔮 Future Improvements

While this project is intentionally designed as an offline, rule-based system for academic requirements, potential extensions could include:
- **Local Machine Learning**: Integrating scikit-learn for offline Naive Bayes or SVM intent classification.
- **Offline Embeddings**: Utilizing quantized local sentence transformers running locally on CPU.
- **Offline Voice Recognition & Synthesis**: Integrating offline speech libraries (such as `vosk` and `pyttsx3`).
- **Multilingual Support**: Adding localized Sinhala, Tamil, or French rule sets to `intents.json`.
- **Advanced Contextual Dialogue Trees**: Multi-turn slot filling for complex local workflows.
