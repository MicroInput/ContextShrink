# 📉 ContextShrink

**The token-saving tool for your AI Coding Assistant.** 

`ContextShrink` is a high-density, local CLI tool that parses, compresses, and structures entire repositories into hyper-compact context sheets. It strips away implementation boilerplate using Abstract Syntax Tree (AST) parsing, giving tools like **Cursor, Bolt.new, and Lovable** a clean architectural map without wasting expensive LLM context windows.

---

## 💡 Why ContextShrink?

AI coding assistants don't generate apps from thin air; they require codebase context. However, standard tools face major bottlenecks:
1. **Token Waste:** Feeding raw implementations or full stylesheets into an LLM burns through thousands of expensive tokens.
2. **Context Blindness:** Naive chunking algorithms break down when dealing with complex multi-file structures and dependency graphs.

**ContextShrink solves this locally.** It processes your directory, strips out implementation details while preserving type definitions and signatures, and generates a unified `.llm-context.md` file you can instantly drag-and-drop into any AI chat panel.

---

## ✨ Features

- 🌿 **Visual Directory Mapping:** Automatically generates a clean, token-efficient repository layout map at the top of the file.
- 🧠 **AST-Driven Compression:** Uses `tree-sitter` syntax trees to extract Python, TypeScript, React (TSX), and JavaScript signatures while discarding heavy implementation blocks.
- 🛑 **Smart `.gitignore` Extraction:** Honors local `.gitignore` rules out-of-the-box, ensuring dependencies like `node_modules` or `__pycache__` never leak into your tokens.
- ⚙️ **Intelligent Fallbacks:** Transparently routes critical configurations (`vite.config.ts`, `package.json`) and documentations intact, while safely truncating overly dense assets like raw CSS stylesheets.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or higher
- An active virtual environment (recommended)

### Installation

Clone the repository and install it locally in editable mode:

```bash
git clone https://github.com/MicroInput/ContextShrink.git
cd context-shrink
pip install --editable .
```

### Usage

Navigate to **any** target application or project directory in your terminal and run:

```bash
shrink .
```

This commands scans the directory, processes the files, and outputs a highly optimized `.llm-context.md` file in the root folder. Simply drag this file straight into **Cursor, Bolt, or Lovable** to provide a flawless context injection.

---

## 🛠️ How It Works (The Engine)

Instead of interpreting codebases as flat text streams, `ContextShrink` evaluates them as structural data:

