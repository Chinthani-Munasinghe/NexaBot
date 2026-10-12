"""
Main Tkinter application window for PyChat.
Implements modern dark aesthetics, responsive layout, modal dialogs,
custom command buttons, and smooth local typing interaction.
"""

from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

from chatbot.engine import ChatbotEngine
from utils.helpers import get_time_string
from .chat_view import ChatView
from .styles import FONTS, THEME


class ChatApplication(tk.Tk):
    """
    Top-level application window for NexaBot – Offline Python Assistant.
    """

    def __init__(self, data_dir: Path):
        super().__init__()

        self.data_dir = Path(data_dir)
        self.engine = ChatbotEngine(self.data_dir)

        # Window Setup
        self.title("NexaBot – Offline Python Assistant")
        self.geometry("900x700")
        self.minsize(680, 520)
        self.configure(bg=THEME["window_bg"])

        # Configure root grid layout
        self.rowconfigure(1, weight=1)  # Chat area expands
        self.columnconfigure(0, weight=1)

        # Build UI Components
        self._build_header()
        self._build_chat_area()
        self._build_input_bar()
        self._build_action_bar()

        # Keyboard shortcuts
        self.bind("<F1>", lambda e: self._handle_help_click())
        self.bind("<Control-l>", lambda e: self._handle_clear_click())

        # Welcome message on startup
        self._show_welcome_message()

    def _build_header(self):
        """Header with logo, title, and emerald Offline status indicator."""
        header_frame = tk.Frame(
            self,
            bg=THEME["header_bg"],
            padx=20,
            pady=14,
            highlightbackground=THEME["surface_border"],
            highlightthickness=1,
        )
        header_frame.grid(row=0, column=0, sticky="ew")
        header_frame.columnconfigure(0, weight=1)

        # Left branding block
        left_block = tk.Frame(header_frame, bg=THEME["header_bg"])
        left_block.pack(side="left", fill="y")

        title_lbl = tk.Label(
            left_block,
            text="🤖 NexaBot",
            bg=THEME["header_bg"],
            fg="#F8FAFC",
            font=FONTS["header_title"],
        )
        title_lbl.pack(anchor="w")

        subtitle_lbl = tk.Label(
            left_block,
            text="Offline Python Assistant • Rule-Based Engine",
            bg=THEME["header_bg"],
            fg=THEME["timestamp_fg"],
            font=FONTS["header_subtitle"],
        )
        subtitle_lbl.pack(anchor="w")

        # Right status indicator block
        right_block = tk.Frame(header_frame, bg=THEME["header_bg"])
        right_block.pack(side="right", fill="y")

        status_pill = tk.Frame(
            right_block,
            bg=THEME["offline_badge_bg"],
            padx=10,
            pady=4,
            highlightbackground=THEME["offline_dot"],
            highlightthickness=1,
        )
        status_pill.pack(side="top", anchor="e")

        dot_lbl = tk.Label(
            status_pill,
            text="●",
            bg=THEME["offline_badge_bg"],
            fg=THEME["offline_dot"],
            font=("Segoe UI", 9, "bold"),
        )
        dot_lbl.pack(side="left", padx=(0, 4))

        status_lbl = tk.Label(
            status_pill,
            text="Offline",
            bg=THEME["offline_badge_bg"],
            fg=THEME["offline_text"],
            font=FONTS["header_badge"],
        )
        status_lbl.pack(side="left")

        mode_lbl = tk.Label(
            right_block,
            text="Local Mode • No Cloud APIs",
            bg=THEME["header_bg"],
            fg=THEME["timestamp_fg"],
            font=("Segoe UI", 8),
        )
        mode_lbl.pack(side="top", anchor="e", pady=(3, 0))

    def _build_chat_area(self):
        """Main scrollable message display area."""
        chat_container = tk.Frame(self, bg=THEME["chat_bg"])
        chat_container.grid(row=1, column=0, sticky="nsew")

        self.chat_view = ChatView(chat_container)
        self.chat_view.pack(fill="both", expand=True)

    def _build_input_bar(self):
        """Input field and send button."""
        input_container = tk.Frame(
            self,
            bg=THEME["window_bg"],
            padx=20,
            pady=10,
        )
        input_container.grid(row=2, column=0, sticky="ew")
        input_container.columnconfigure(0, weight=1)

        # Surface card holding Entry and Send button
        entry_card = tk.Frame(
            input_container,
            bg=THEME["input_bg"],
            padx=10,
            pady=6,
            highlightbackground=THEME["surface_border"],
            highlightthickness=1,
        )
        entry_card.pack(fill="x")
        entry_card.columnconfigure(0, weight=1)

        # Text input Entry
        self.entry = tk.Entry(
            entry_card,
            bg=THEME["input_bg"],
            fg=THEME["input_fg"],
            insertbackground=THEME["input_fg"],
            font=FONTS["input"],
            bd=0,
            relief="flat",
        )
        self.entry.grid(row=0, column=0, sticky="ew", padx=(4, 10), pady=4)
        self.entry.focus_set()

        # Send Button
        self.send_btn = tk.Button(
            entry_card,
            text="➤  Send",
            bg=THEME["send_btn_bg"],
            fg=THEME["send_btn_fg"],
            activebackground=THEME["send_btn_hover"],
            activeforeground="#FFFFFF",
            font=FONTS["button"],
            bd=0,
            padx=16,
            pady=6,
            cursor="hand2",
            relief="flat",
            command=self.send_message,
        )
        self.send_btn.grid(row=0, column=1, sticky="e")

        # Bind Enter key
        self.entry.bind("<Return>", lambda event: self.send_message())

    def _build_action_bar(self):
        """Bottom toolbar with action buttons."""
        action_bar = tk.Frame(
            self,
            bg=THEME["header_bg"],
            padx=20,
            pady=8,
            highlightbackground=THEME["surface_border"],
            highlightthickness=1,
        )
        action_bar.grid(row=3, column=0, sticky="ew")

        # Left buttons
        left_actions = tk.Frame(action_bar, bg=THEME["header_bg"])
        left_actions.pack(side="left")

        self._create_tool_button(
            left_actions,
            text="🧹 Clear Chat",
            command=self._handle_clear_click,
            bg=THEME["btn_clear_bg"],
            hover_bg=THEME["btn_clear_hover"],
        )

        self._create_tool_button(
            left_actions,
            text="❓ Help",
            command=self._handle_help_click,
        )

        self._create_tool_button(
            left_actions,
            text="🧠 Teach Bot",
            command=self.open_teach_dialog,
        )

        self._create_tool_button(
            left_actions,
            text="📜 History",
            command=self.open_history_dialog,
        )

        self._create_tool_button(
            left_actions,
            text="ℹ️ About",
            command=self.open_about_dialog,
        )

        # Right button
        right_actions = tk.Frame(action_bar, bg=THEME["header_bg"])
        right_actions.pack(side="right")

        self._create_tool_button(
            right_actions,
            text="🚪 Exit",
            command=self._handle_exit_click,
            bg="#374151",
            hover_bg="#4B5563",
        )

    def _create_tool_button(
        self,
        parent: tk.Widget,
        text: str,
        command,
        bg: Optional[str] = None,
        hover_bg: Optional[str] = None,
    ):
        """Helper to create polished flat tool buttons."""
        base_bg = bg or THEME["btn_bg"]
        h_bg = hover_bg or THEME["btn_hover"]

        btn = tk.Button(
            parent,
            text=text,
            bg=base_bg,
            fg=THEME["btn_fg"],
            activebackground=h_bg,
            activeforeground="#FFFFFF",
            font=("Segoe UI", 8, "bold"),
            bd=0,
            padx=10,
            pady=4,
            cursor="hand2",
            relief="flat",
            command=command,
        )
        btn.pack(side="left", padx=3)

        # Hover effects
        btn.bind("<Enter>", lambda e: btn.configure(bg=h_bg))
        btn.bind("<Leave>", lambda e: btn.configure(bg=base_bg))
        return btn

    def _show_welcome_message(self):
        """Initial welcome greeting displayed in the chat view."""
        self.chat_view.add_system_message("── NexaBot Local Session Started • 100% Offline ──")
        self.chat_view.add_bot_message(
            "Hello! I'm NexaBot, your offline desktop assistant! 🤖\n\n"
            "I operate completely without internet or external APIs. "
            "You can ask me questions, check time/date, calculate math expressions, "
            "or type /help to see what I can do. How can I help you today?"
        )

    def send_message(self):
        """Processes user input from entry and schedules bot response."""
        user_text = self.entry.get().strip()
        if not user_text:
            return

        # Clear input field immediately and focus
        self.entry.delete(0, tk.END)

        # Display user message bubble
        self.chat_view.add_user_message(user_text)

        # Display local typing indicator
        self.chat_view.show_typing_indicator()

        # Temporarily disable send button to prevent spamming
        self.send_btn.configure(state="disabled")

        # Simulate natural local processing latency (400ms) without freezing UI
        self.after(400, lambda: self._process_bot_reply(user_text))

    def _process_bot_reply(self, user_text: str):
        """Dispatches text to engine and renders response."""
        try:
            result = self.engine.process_message(user_text)
            self.chat_view.hide_typing_indicator()

            action = result.get("action")

            if action == "clear":
                self._confirm_and_clear_chat()
            elif action == "about":
                self.chat_view.add_bot_message(result["response"])
                self.open_about_dialog()
            elif action == "exit":
                self.chat_view.add_bot_message(result["response"])
                self.after(500, self.destroy)
            else:
                self.chat_view.add_bot_message(result["response"])

        except Exception as e:
            self.chat_view.hide_typing_indicator()
            self.chat_view.add_bot_message(
                f"An unexpected error occurred while processing: {str(e)}"
            )
        finally:
            self.send_btn.configure(state="normal")
            self.entry.focus_set()

    def _handle_help_click(self):
        """Quick trigger for /help."""
        self.entry.delete(0, tk.END)
        self.entry.insert(0, "/help")
        self.send_message()

    def _handle_clear_click(self):
        """Handles Clear Chat action button."""
        self._confirm_and_clear_chat()

    def _confirm_and_clear_chat(self):
        """Asks confirmation before clearing conversation."""
        confirm = messagebox.askyesno(
            "Clear Chat",
            "Are you sure you want to clear the conversation display and reset session memory?",
            parent=self,
        )
        if confirm:
            self.chat_view.clear()
            self.engine.clear_session()
            self.chat_view.add_system_message("── Chat cleared successfully ──")
            self.chat_view.add_bot_message(
                "Memory reset! What would you like to talk about now? 🤖"
            )

    def _handle_exit_click(self):
        """Confirms and exits application."""
        confirm = messagebox.askyesno("Exit NexaBot", "Do you really want to exit NexaBot?", parent=self)
        if confirm:
            self.destroy()

    def open_about_dialog(self):
        """Displays About Dialog explaining offline rule-based architecture."""
        about_win = tk.Toplevel(self)
        about_win.title("About NexaBot")
        about_win.geometry("440x360")
        about_win.resizable(False, False)
        about_win.configure(bg=THEME["surface_bg"])
        about_win.transient(self)
        about_win.grab_set()

        # Center modal relative to main window
        self._center_modal(about_win, 440, 360)

        # Content Card
        content = tk.Frame(about_win, bg=THEME["surface_bg"], padx=24, pady=20)
        content.pack(fill="both", expand=True)

        tk.Label(
            content,
            text="🤖 NexaBot – Offline Python Assistant",
            bg=THEME["surface_bg"],
            fg="#F8FAFC",
            font=FONTS["header_title"],
        ).pack(anchor="w", pady=(0, 6))

        tk.Label(
            content,
            text="Desktop Chatbot Application",
            bg=THEME["surface_bg"],
            fg=THEME["timestamp_fg"],
            font=FONTS["header_subtitle"],
        ).pack(anchor="w", pady=(0, 14))

        tech_text = (
            "Built using:\n"
            "• Python 3 Standard Library\n"
            "• Tkinter & ttk GUI Framework\n"
            "• Local JSON Rule-Based Knowledge Base\n"
            "• Abstract Syntax Tree (AST) Math Evaluator\n"
            "• Token Overlap & Keyword NLP Engine\n\n"
            "🔒 Strict Offline Architecture:\n"
            "No external APIs or cloud AI services are used.\n"
            "No internet connection is required.\n"
            "All conversations remain 100% on this computer."
        )

        tk.Label(
            content,
            text=tech_text,
            bg=THEME["surface_bg"],
            fg="#E2E8F0",
            font=("Segoe UI", 9),
            justify="left",
        ).pack(anchor="w", pady=(0, 16))

        close_btn = tk.Button(
            content,
            text="Close",
            bg=THEME["send_btn_bg"],
            fg="#FFFFFF",
            font=FONTS["button"],
            bd=0,
            padx=18,
            pady=6,
            cursor="hand2",
            command=about_win.destroy,
        )
        close_btn.pack(anchor="e")

    def open_teach_dialog(self):
        """Allows users to teach the chatbot new patterns and responses dynamically."""
        teach_win = tk.Toplevel(self)
        teach_win.title("Teach NexaBot – Add Knowledge")
        teach_win.geometry("500x420")
        teach_win.resizable(False, False)
        teach_win.configure(bg=THEME["surface_bg"])
        teach_win.transient(self)
        teach_win.grab_set()

        self._center_modal(teach_win, 500, 420)

        content = tk.Frame(teach_win, bg=THEME["surface_bg"], padx=24, pady=20)
        content.pack(fill="both", expand=True)

        tk.Label(
            content,
            text="🧠 Expand Chatbot Knowledge",
            bg=THEME["surface_bg"],
            fg="#F8FAFC",
            font=FONTS["header_title"],
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(
            content,
            text="Add a custom trigger question and response to data/intents.json",
            bg=THEME["surface_bg"],
            fg=THEME["timestamp_fg"],
            font=FONTS["header_subtitle"],
        ).pack(anchor="w", pady=(0, 14))

        # Field 1: Category / Intent
        tk.Label(
            content,
            text="Intent Category (e.g., custom_topic):",
            bg=THEME["surface_bg"],
            fg="#CBD5E1",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        intent_entry = tk.Entry(
            content,
            bg=THEME["chat_bg"],
            fg="#F8FAFC",
            insertbackground="#FFFFFF",
            font=FONTS["input"],
            bd=1,
            relief="solid",
        )
        intent_entry.pack(fill="x", pady=(3, 10))
        intent_entry.insert(0, "general_knowledge")

        # Field 2: Pattern / Question
        tk.Label(
            content,
            text="User Question / Trigger Pattern:",
            bg=THEME["surface_bg"],
            fg="#CBD5E1",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        pattern_entry = tk.Entry(
            content,
            bg=THEME["chat_bg"],
            fg="#F8FAFC",
            insertbackground="#FFFFFF",
            font=FONTS["input"],
            bd=1,
            relief="solid",
        )
        pattern_entry.pack(fill="x", pady=(3, 10))

        # Field 3: Bot Response
        tk.Label(
            content,
            text="Chatbot Response:",
            bg=THEME["surface_bg"],
            fg="#CBD5E1",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        response_entry = tk.Entry(
            content,
            bg=THEME["chat_bg"],
            fg="#F8FAFC",
            insertbackground="#FFFFFF",
            font=FONTS["input"],
            bd=1,
            relief="solid",
        )
        response_entry.pack(fill="x", pady=(3, 18))

        def save_rule():
            cat = intent_entry.get().strip()
            pat = pattern_entry.get().strip()
            resp = response_entry.get().strip()

            if not cat or not pat or not resp:
                messagebox.showerror(
                    "Validation Error", "All fields are required!", parent=teach_win
                )
                return

            success = self.engine.teach_pattern(cat, pat, resp)
            if success:
                messagebox.showinfo(
                    "Success",
                    f"Successfully learned!\n\nTrigger: '{pat}'\nResponse: '{resp}'",
                    parent=teach_win,
                )
                self.chat_view.add_system_message(f"Knowledge expanded: '{pat}'")
                teach_win.destroy()
            else:
                messagebox.showerror(
                    "Error", "Failed to save rule to local JSON.", parent=teach_win
                )

        btn_row = tk.Frame(content, bg=THEME["surface_bg"])
        btn_row.pack(fill="x")

        save_btn = tk.Button(
            btn_row,
            text="💾 Save Rule",
            bg=THEME["send_btn_bg"],
            fg="#FFFFFF",
            font=FONTS["button"],
            bd=0,
            padx=16,
            pady=6,
            cursor="hand2",
            command=save_rule,
        )
        save_btn.pack(side="right")

        cancel_btn = tk.Button(
            btn_row,
            text="Cancel",
            bg=THEME["btn_bg"],
            fg="#FFFFFF",
            font=FONTS["button"],
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2",
            command=teach_win.destroy,
        )
        cancel_btn.pack(side="right", padx=(0, 8))

    def open_history_dialog(self):
        """Displays saved conversation logs from data/chat_history.json."""
        hist_win = tk.Toplevel(self)
        hist_win.title("Conversation History")
        hist_win.geometry("560x480")
        hist_win.minsize(450, 350)
        hist_win.configure(bg=THEME["surface_bg"])
        hist_win.transient(self)
        hist_win.grab_set()

        self._center_modal(hist_win, 560, 480)

        content = tk.Frame(hist_win, bg=THEME["surface_bg"], padx=20, pady=16)
        content.pack(fill="both", expand=True)

        history_data = self.engine.load_history_from_disk()

        tk.Label(
            content,
            text="📜 Saved Chat History",
            bg=THEME["surface_bg"],
            fg="#F8FAFC",
            font=FONTS["header_title"],
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(
            content,
            text=f"Total recorded messages: {len(history_data)} (stored in data/chat_history.json)",
            bg=THEME["surface_bg"],
            fg=THEME["timestamp_fg"],
            font=FONTS["header_subtitle"],
        ).pack(anchor="w", pady=(0, 10))

        # Text display with scrollbar
        text_frame = tk.Frame(content, bg=THEME["chat_bg"])
        text_frame.pack(fill="both", expand=True, pady=(0, 12))

        hist_text = tk.Text(
            text_frame,
            bg=THEME["chat_bg"],
            fg="#F8FAFC",
            font=("Consolas", 9),
            wrap="word",
            bd=0,
            padx=8,
            pady=8,
        )
        scroll = ttk.Scrollbar(text_frame, command=hist_text.yview)
        hist_text.configure(yscrollcommand=scroll.set)

        scroll.pack(side="right", fill="y")
        hist_text.pack(side="left", fill="both", expand=True)

        if not history_data:
            hist_text.insert(tk.END, "No recorded messages in chat history yet.")
        else:
            for item in history_data[-50:]:  # Show recent 50
                sender = item.get("sender", "unknown").upper()
                msg = item.get("message", "")
                ts = item.get("timestamp", "")
                hist_text.insert(tk.END, f"[{ts}] {sender}:\n{msg}\n\n")

        hist_text.configure(state="disabled")

        close_btn = tk.Button(
            content,
            text="Close",
            bg=THEME["send_btn_bg"],
            fg="#FFFFFF",
            font=FONTS["button"],
            bd=0,
            padx=16,
            pady=6,
            cursor="hand2",
            command=hist_win.destroy,
        )
        close_btn.pack(anchor="e")

    def _center_modal(self, modal: tk.Toplevel, width: int, height: int):
        """Centers a modal window relative to the main application window."""
        self.update_idletasks()
        main_x = self.winfo_x()
        main_y = self.winfo_y()
        main_w = self.winfo_width()
        main_h = self.winfo_height()

        x = max(0, main_x + (main_w - width) // 2)
        y = max(0, main_y + (main_h - height) // 2)
        modal.geometry(f"{width}x{height}+{x}+{y}")
