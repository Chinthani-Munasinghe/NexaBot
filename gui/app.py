"""
Main Tkinter application window for NexaBot.
Implements modern desktop sidebar navigation, responsive chat canvas,
modal dialogs (About, Settings, History, Teach), quick command chips,
and smooth local typing interaction.
"""

from pathlib import Path
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

from chatbot.engine import ChatbotEngine
from utils.helpers import get_time_string
from .chat_view import ChatView
from .styles import DARK_THEME, FONTS, LIGHT_THEME, THEME


class ChatApplication(tk.Tk):
    """
    Top-level modern desktop application window for NexaBot – Offline Python Assistant.
    """

    def __init__(self, data_dir: Path):
        super().__init__()

        self.data_dir = Path(data_dir)
        self.engine = ChatbotEngine(self.data_dir)

        # State tracking
        self.current_theme_name = "dark"
        self._placeholder_active = True
        self._placeholder_text = "Type a message or command (e.g., /help, 25 * 4)..."

        # Window Setup
        self.title("NexaBot – Offline Python Assistant")
        self.geometry("980x720")
        self.minsize(760, 540)
        self.configure(bg=THEME["window_bg"])

        # Configure root layout
        self._build_layout()

        # Keyboard shortcuts
        self.bind("<F1>", lambda e: self.trigger_command("/help"))
        self.bind("<Control-l>", lambda e: self._confirm_and_clear_chat())
        self.bind("<Control-n>", lambda e: self.start_new_chat())

    def _build_layout(self):
        """Constructs the complete application layout with header, sidebar, chat, and input."""
        # Root grid configuration:
        # Row 0: Top Header
        # Row 1: Main Body (Sidebar + Chat Area) [weight=1]
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        self._build_header()

        # Center split: Sidebar (col 0) + Chat Main Area (col 1)
        self.center_split = tk.Frame(self, bg=THEME["window_bg"])
        self.center_split.grid(row=1, column=0, sticky="nsew")
        self.center_split.rowconfigure(0, weight=1)
        self.center_split.columnconfigure(1, weight=1)

        self._build_sidebar()
        self._build_main_chat_area()

    def _build_header(self):
        """Header with logo, title, and emerald Offline status indicator."""
        self.header_frame = tk.Frame(
            self,
            bg=THEME["header_bg"],
            padx=20,
            pady=12,
            highlightbackground=THEME["surface_border"],
            highlightthickness=1,
        )
        self.header_frame.grid(row=0, column=0, sticky="ew")

        # Left branding block
        left_block = tk.Frame(self.header_frame, bg=THEME["header_bg"])
        left_block.pack(side="left", fill="y")

        self.title_lbl = tk.Label(
            left_block,
            text="🤖 NexaBot",
            bg=THEME["header_bg"],
            fg="#F8FAFC",
            font=FONTS["app_title"],
        )
        self.title_lbl.pack(anchor="w")

        self.subtitle_lbl = tk.Label(
            left_block,
            text="Offline Python Assistant • Rule-Based Engine",
            bg=THEME["header_bg"],
            fg=THEME["timestamp_fg"],
            font=FONTS["header_subtitle"],
        )
        self.subtitle_lbl.pack(anchor="w")

        # Right status indicator block
        right_block = tk.Frame(self.header_frame, bg=THEME["header_bg"])
        right_block.pack(side="right", fill="y")

        status_pill = tk.Frame(
            right_block,
            bg=THEME["offline_badge_bg"],
            padx=10,
            pady=4,
            highlightbackground=THEME["offline_badge_border"],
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
        mode_lbl.pack(side="top", anchor="e", pady=(2, 0))

    def _build_sidebar(self):
        """Modern navigation sidebar."""
        self.sidebar_frame = tk.Frame(
            self.center_split,
            bg=THEME["sidebar_bg"],
            width=210,
            padx=12,
            pady=16,
            highlightbackground=THEME["sidebar_border"],
            highlightthickness=1,
        )
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.pack_propagate(False)

        # Nav Title
        nav_title = tk.Label(
            self.sidebar_frame,
            text="NAVIGATION",
            bg=THEME["sidebar_bg"],
            fg=THEME["timestamp_fg"],
            font=FONTS["sidebar_header"],
        )
        nav_title.pack(anchor="w", padx=6, pady=(0, 10))

        # Nav Buttons
        self._create_sidebar_btn("💬 New Chat", self.start_new_chat, bold=True)
        self._create_sidebar_btn("📜 History", self.open_history_dialog)
        self._create_sidebar_btn("🧠 Teach Bot", self.open_teach_dialog)
        self._create_sidebar_btn("⚙ Settings", self.open_settings_dialog)
        self._create_sidebar_btn("ℹ About", self.open_about_dialog)

        # Spacer to push offline badge and exit button to bottom
        spacer = tk.Frame(self.sidebar_frame, bg=THEME["sidebar_bg"])
        spacer.pack(fill="both", expand=True)

        # Exit Button
        self._create_sidebar_btn(
            "🚪 Exit",
            self._handle_exit_click,
            custom_bg=THEME["btn_bg"],
            hover_bg=THEME["btn_hover"],
        )

        # Bottom Offline Card Badge in Sidebar
        offline_card = tk.Frame(
            self.sidebar_frame,
            bg=THEME["surface_bg"],
            padx=10,
            pady=8,
            highlightbackground=THEME["surface_border"],
            highlightthickness=1,
        )
        offline_card.pack(fill="x", pady=(10, 0))

        card_row = tk.Frame(offline_card, bg=THEME["surface_bg"])
        card_row.pack(anchor="w")

        dot = tk.Label(
            card_row,
            text="●",
            bg=THEME["surface_bg"],
            fg=THEME["offline_dot"],
            font=("Segoe UI", 8, "bold"),
        )
        dot.pack(side="left", padx=(0, 4))

        card_title = tk.Label(
            card_row,
            text="Offline Mode",
            bg=THEME["surface_bg"],
            fg=THEME["offline_text"],
            font=FONTS["sidebar_badge"],
        )
        card_title.pack(side="left")

        card_sub = tk.Label(
            offline_card,
            text="Zero API • 100% Local",
            bg=THEME["surface_bg"],
            fg=THEME["timestamp_fg"],
            font=("Segoe UI", 7),
        )
        card_sub.pack(anchor="w", pady=(2, 0))

    def _create_sidebar_btn(
        self,
        text: str,
        command,
        bold: bool = False,
        custom_bg: Optional[str] = None,
        hover_bg: Optional[str] = None,
    ):
        """Helper to create polished flat sidebar navigation buttons."""
        base_bg = custom_bg or THEME["sidebar_bg"]
        h_bg = hover_bg or THEME["sidebar_btn_hover"]

        btn = tk.Button(
            self.sidebar_frame,
            text=text,
            bg=base_bg,
            fg=THEME["btn_fg"],
            activebackground=h_bg,
            activeforeground="#FFFFFF",
            font=FONTS["sidebar_btn_bold"] if bold else FONTS["sidebar_btn"],
            bd=0,
            anchor="w",
            padx=12,
            pady=8,
            cursor="hand2",
            relief="flat",
            command=command,
        )
        btn.pack(fill="x", pady=2)

        # Hover effects
        btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=h_bg))
        btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=base_bg))
        return btn

    def _build_main_chat_area(self):
        """Builds the main container holding ChatView, quick chips, and composer."""
        self.main_container = tk.Frame(self.center_split, bg=THEME["window_bg"])
        self.main_container.grid(row=0, column=1, sticky="nsew")
        self.main_container.rowconfigure(0, weight=1)
        self.main_container.columnconfigure(0, weight=1)

        # 1. Chat Canvas Area
        chat_wrapper = tk.Frame(self.main_container, bg=THEME["chat_bg"])
        chat_wrapper.grid(row=0, column=0, sticky="nsew")

        self.chat_view = ChatView(chat_wrapper, on_prompt_click=self.handle_prompt_click)
        self.chat_view.pack(fill="both", expand=True)

        # 2. Quick Command Chips Toolbar
        self._build_quick_chips()

        # 3. Message Composer Input Bar
        self._build_input_bar()

    def _build_quick_chips(self):
        """Renders quick-action command chips bar."""
        self.chips_frame = tk.Frame(
            self.main_container,
            bg=THEME["window_bg"],
            padx=20,
            pady=4,
        )
        self.chips_frame.grid(row=1, column=0, sticky="ew")

        commands = [
            ("❓ /help", "/help"),
            ("🧹 /clear", "/clear"),
            ("⏰ /time", "/time"),
            ("📅 /date", "/date"),
            ("🧮 /calc", "/calc 25 * 4"),
            ("ℹ️ /about", "/about"),
        ]

        for label_text, cmd_val in commands:
            chip_btn = tk.Button(
                self.chips_frame,
                text=label_text,
                bg=THEME["chip_bg"],
                fg=THEME["chip_fg"],
                activebackground=THEME["chip_hover_bg"],
                activeforeground=THEME["chip_hover_fg"],
                font=FONTS["chip"],
                bd=0,
                padx=9,
                pady=3,
                cursor="hand2",
                relief="flat",
                command=lambda c=cmd_val: self.trigger_command(c),
            )
            chip_btn.pack(side="left", padx=(0, 6))

            # Hover
            chip_btn.bind(
                "<Enter>",
                lambda e, b=chip_btn: b.configure(bg=THEME["chip_hover_bg"], fg=THEME["chip_hover_fg"]),
            )
            chip_btn.bind(
                "<Leave>",
                lambda e, b=chip_btn: b.configure(bg=THEME["chip_bg"], fg=THEME["chip_fg"]),
            )

    def _build_input_bar(self):
        """Input field and send button with dynamic state."""
        self.input_container = tk.Frame(
            self.main_container,
            bg=THEME["window_bg"],
            padx=20,
            pady=10,
        )
        self.input_container.grid(row=2, column=0, sticky="ew")
        self.input_container.columnconfigure(0, weight=1)

        # Surface card holding Entry and Send button
        self.entry_card = tk.Frame(
            self.input_container,
            bg=THEME["input_bg"],
            padx=10,
            pady=6,
            highlightbackground=THEME["surface_border"],
            highlightthickness=1,
        )
        self.entry_card.pack(fill="x")
        self.entry_card.columnconfigure(0, weight=1)

        # Text input Entry
        self.entry_var = tk.StringVar()

        self.entry = tk.Entry(
            self.entry_card,
            textvariable=self.entry_var,
            bg=THEME["input_bg"],
            fg=THEME["placeholder_fg"],
            insertbackground=THEME["input_fg"],
            font=FONTS["input"],
            bd=0,
            relief="flat",
        )
        self.entry.grid(row=0, column=0, sticky="ew", padx=(6, 10), pady=4)

        # Bind events for placeholder
        self.entry.bind("<FocusIn>", self._on_entry_focus_in)
        self.entry.bind("<FocusOut>", self._on_entry_focus_out)

        # Send Button
        self.send_btn = tk.Button(
            self.entry_card,
            text="➤  Send",
            bg=THEME["send_btn_disabled_bg"],
            fg=THEME["send_btn_disabled_fg"],
            activebackground=THEME["send_btn_hover"],
            activeforeground="#FFFFFF",
            font=FONTS["button"],
            bd=0,
            padx=16,
            pady=6,
            cursor="hand2",
            relief="flat",
            state="disabled",
            command=self.send_message,
        )
        self.send_btn.grid(row=0, column=1, sticky="e")

        # Now attach variable trace and insert placeholder
        self.entry_var.trace_add("write", self._on_entry_changed)
        self.entry.insert(0, self._placeholder_text)

        # Bind Enter key
        self.entry.bind("<Return>", lambda event: self.send_message())

    def _on_entry_changed(self, *args):
        """Updates send button state based on current input text."""
        btn = self.__dict__.get("send_btn")
        if btn is None:
            return
        try:
            if not btn.winfo_exists():
                return
        except Exception:
            return

        if self._placeholder_active:
            try:
                btn.configure(
                    state="disabled",
                    bg=THEME["send_btn_disabled_bg"],
                    fg=THEME["send_btn_disabled_fg"],
                )
            except Exception:
                pass
            return

        text = self.entry_var.get().strip()
        try:
            if text:
                btn.configure(
                    state="normal",
                    bg=THEME["send_btn_bg"],
                    fg=THEME["send_btn_fg"],
                )
            else:
                btn.configure(
                    state="disabled",
                    bg=THEME["send_btn_disabled_bg"],
                    fg=THEME["send_btn_disabled_fg"],
                )
        except Exception:
            pass

    def _on_entry_focus_in(self, event):
        """Clears placeholder on focus."""
        if self._placeholder_active:
            self._placeholder_active = False
            self.entry.delete(0, tk.END)
            self.entry.configure(fg=THEME["input_fg"])
            self.entry_card.configure(highlightbackground=THEME["input_border"])

    def _on_entry_focus_out(self, event):
        """Restores placeholder if field is empty."""
        if not self.entry.get().strip():
            self._placeholder_active = True
            self.entry.delete(0, tk.END)
            self.entry.insert(0, self._placeholder_text)
            self.entry.configure(fg=THEME["placeholder_fg"])
            self.entry_card.configure(highlightbackground=THEME["surface_border"])
            self.send_btn.configure(
                state="disabled",
                bg=THEME["send_btn_disabled_bg"],
                fg=THEME["send_btn_disabled_fg"],
            )

    def handle_prompt_click(self, query: str):
        """Handles click from empty state suggestion chip."""
        self._placeholder_active = False
        self.entry.delete(0, tk.END)
        self.entry.configure(fg=THEME["input_fg"])
        self.entry.insert(0, query)
        self.send_message()

    def trigger_command(self, cmd: str):
        """Triggers a command immediately."""
        self._placeholder_active = False
        self.entry.delete(0, tk.END)
        self.entry.configure(fg=THEME["input_fg"])
        self.entry.insert(0, cmd)
        self.send_message()

    def start_new_chat(self):
        """Starts a fresh chat session with confirmation if messages exist."""
        if self.chat_view._message_count > 0:
            confirm = messagebox.askyesno(
                "New Chat",
                "Start a new chat session? This will clear the current chat view and reset session memory.",
                parent=self,
            )
            if not confirm:
                return

        self.chat_view.clear()
        self.engine.clear_session()
        self.entry_var.set("")
        self._on_entry_focus_out(None)
        self.entry.focus_set()

    def send_message(self):
        """Processes user input from entry and schedules bot response."""
        if self._placeholder_active:
            return

        user_text = self.entry.get().strip()
        if not user_text:
            return

        # Clear input field immediately
        self.entry.delete(0, tk.END)
        self.send_btn.configure(state="disabled")

        # Display user message bubble
        self.chat_view.add_user_message(user_text)

        # Display local typing indicator
        self.chat_view.show_typing_indicator()

        # Simulate natural local processing latency (350ms) without freezing UI
        self.after(350, lambda: self._process_bot_reply(user_text))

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
            self.entry.focus_set()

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
            self.chat_view.add_system_message("── Chat cleared successfully • Memory reset ──")

    def _handle_exit_click(self):
        """Confirms and exits application."""
        confirm = messagebox.askyesno("Exit NexaBot", "Do you really want to exit NexaBot?", parent=self)
        if confirm:
            self.destroy()

    def open_about_dialog(self):
        """Displays polished About Dialog matching Phase 14 requirements."""
        about_win = tk.Toplevel(self)
        about_win.title("About NexaBot")
        about_win.geometry("460x440")
        about_win.resizable(False, False)
        about_win.configure(bg=THEME["surface_bg"])
        about_win.transient(self)
        about_win.grab_set()

        self._center_modal(about_win, 460, 440)

        content = tk.Frame(about_win, bg=THEME["surface_bg"], padx=26, pady=22)
        content.pack(fill="both", expand=True)

        tk.Label(
            content,
            text="🤖 NexaBot",
            bg=THEME["surface_bg"],
            fg="#F8FAFC",
            font=FONTS["app_title"],
        ).pack(anchor="w", pady=(0, 2))

        tk.Label(
            content,
            text="Offline Python Assistant",
            bg=THEME["surface_bg"],
            fg=THEME["typing_fg"],
            font=FONTS["header_subtitle"],
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(
            content,
            text="Built by: Chinthani Munasinghe",
            bg=THEME["surface_bg"],
            fg="#38BDF8",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(0, 10))

        tk.Label(
            content,
            text="A rule-based chatbot built using:",
            bg=THEME["surface_bg"],
            fg=THEME["timestamp_fg"],
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        tech_text = (
            "🐍 Python 3 Standard Library\n"
            "🖥 Tkinter & ttk GUI Framework\n"
            "📄 JSON Local Knowledge Base\n"
            "🧠 Rule-Based NLP & Pattern Matching\n"
            "🧮 Safe AST Math Evaluator (No eval())"
        )
        tk.Label(
            content,
            text=tech_text,
            bg=THEME["surface_bg"],
            fg="#E2E8F0",
            font=("Segoe UI", 9),
            justify="left",
        ).pack(anchor="w", pady=(0, 12))

        divider = tk.Frame(content, bg=THEME["surface_border"], height=1)
        divider.pack(fill="x", pady=(0, 12))

        features_text = (
            "✓ Works 100% offline\n"
            "✓ No API required (No OpenAI, Gemini, or Cloud LLMs)\n"
            "✓ No internet connection required\n"
            "✓ Local conversation processing & memory"
        )
        tk.Label(
            content,
            text=features_text,
            bg=THEME["surface_bg"],
            fg=THEME["offline_text"],
            font=("Segoe UI", 9, "bold"),
            justify="left",
        ).pack(anchor="w", pady=(0, 18))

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
            relief="flat",
            command=about_win.destroy,
        )
        close_btn.pack(anchor="e")

    def open_settings_dialog(self):
        """Displays settings dialog for theme, font size, and history management."""
        set_win = tk.Toplevel(self)
        set_win.title("NexaBot Settings")
        set_win.geometry("450x380")
        set_win.resizable(False, False)
        set_win.configure(bg=THEME["surface_bg"])
        set_win.transient(self)
        set_win.grab_set()

        self._center_modal(set_win, 450, 380)

        content = tk.Frame(set_win, bg=THEME["surface_bg"], padx=24, pady=20)
        content.pack(fill="both", expand=True)

        tk.Label(
            content,
            text="⚙ NexaBot Settings",
            bg=THEME["surface_bg"],
            fg="#F8FAFC",
            font=FONTS["header_title"],
        ).pack(anchor="w", pady=(0, 4))

        tk.Label(
            content,
            text="Preferences and Local Storage Management",
            bg=THEME["surface_bg"],
            fg=THEME["timestamp_fg"],
            font=FONTS["header_subtitle"],
        ).pack(anchor="w", pady=(0, 16))

        # Option 1: Architecture Notice
        arch_card = tk.Frame(
            content,
            bg=THEME["chat_bg"],
            padx=12,
            pady=10,
            highlightbackground=THEME["surface_border"],
            highlightthickness=1,
        )
        arch_card.pack(fill="x", pady=(0, 14))

        tk.Label(
            arch_card,
            text="🔒 Offline Environment Status: Active",
            bg=THEME["chat_bg"],
            fg=THEME["offline_text"],
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w")

        tk.Label(
            arch_card,
            text="Zero external network requests or cloud telemetry.",
            bg=THEME["chat_bg"],
            fg=THEME["timestamp_fg"],
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(2, 0))

        # Option 2: Clear Saved History on Disk
        tk.Label(
            content,
            text="Chat History Storage:",
            bg=THEME["surface_bg"],
            fg="#CBD5E1",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        def clear_disk_history():
            confirm = messagebox.askyesno(
                "Clear History File",
                "Permanently delete all conversation logs from data/chat_history.json?",
                parent=set_win,
            )
            if confirm:
                success = self.engine.clear_history_on_disk()
                if success:
                    messagebox.showinfo(
                        "Success", "Chat history on disk cleared successfully!", parent=set_win
                    )
                else:
                    messagebox.showerror(
                        "Error", "Could not clear history file.", parent=set_win
                    )

        clear_hist_btn = tk.Button(
            content,
            text="🗑 Clear Saved History on Disk",
            bg=THEME["btn_clear_bg"],
            fg="#FFFFFF",
            font=FONTS["button"],
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2",
            relief="flat",
            command=clear_disk_history,
        )
        clear_hist_btn.pack(anchor="w", pady=(0, 16))

        # Option 3: Reset Session Memory
        def reset_memory():
            self.engine.clear_session()
            messagebox.showinfo(
                "Session Reset", "Active session memory (including user name) has been reset.", parent=set_win
            )

        reset_mem_btn = tk.Button(
            content,
            text="🧠 Reset Session Memory (Name & Turns)",
            bg=THEME["btn_bg"],
            fg="#FFFFFF",
            font=FONTS["button"],
            bd=0,
            padx=14,
            pady=6,
            cursor="hand2",
            relief="flat",
            command=reset_memory,
        )
        reset_mem_btn.pack(anchor="w", pady=(0, 20))

        # Close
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
            relief="flat",
            command=set_win.destroy,
        )
        close_btn.pack(anchor="e")

    def open_history_dialog(self):
        """Displays saved conversation logs with search filter and clear option."""
        hist_win = tk.Toplevel(self)
        hist_win.title("Conversation History")
        hist_win.geometry("580x520")
        hist_win.minsize(460, 380)
        hist_win.configure(bg=THEME["surface_bg"])
        hist_win.transient(self)
        hist_win.grab_set()

        self._center_modal(hist_win, 580, 520)

        content = tk.Frame(hist_win, bg=THEME["surface_bg"], padx=20, pady=16)
        content.pack(fill="both", expand=True)

        history_data = self.engine.load_history_from_disk()

        tk.Label(
            content,
            text="📜 Saved Chat History",
            bg=THEME["surface_bg"],
            fg="#F8FAFC",
            font=FONTS["header_title"],
        ).pack(anchor="w", pady=(0, 2))

        count_lbl = tk.Label(
            content,
            text=f"Total recorded messages: {len(history_data)} (data/chat_history.json)",
            bg=THEME["surface_bg"],
            fg=THEME["timestamp_fg"],
            font=FONTS["header_subtitle"],
        )
        count_lbl.pack(anchor="w", pady=(0, 10))

        # Search filter
        search_frame = tk.Frame(content, bg=THEME["surface_bg"])
        search_frame.pack(fill="x", pady=(0, 8))

        tk.Label(
            search_frame,
            text="Search:",
            bg=THEME["surface_bg"],
            fg="#CBD5E1",
            font=("Segoe UI", 9, "bold"),
        ).pack(side="left", padx=(0, 6))

        search_entry = tk.Entry(
            search_frame,
            bg=THEME["chat_bg"],
            fg="#F8FAFC",
            insertbackground="#FFFFFF",
            font=FONTS["input"],
            bd=1,
            relief="solid",
        )
        search_entry.pack(side="left", fill="x", expand=True)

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
            padx=10,
            pady=10,
        )
        scroll = ttk.Scrollbar(text_frame, command=hist_text.yview)
        hist_text.configure(yscrollcommand=scroll.set)

        scroll.pack(side="right", fill="y")
        hist_text.pack(side="left", fill="both", expand=True)

        def populate_history(query: str = ""):
            hist_text.configure(state="normal")
            hist_text.delete("1.0", tk.END)

            items = history_data
            if query:
                items = [it for it in items if query.lower() in it.get("message", "").lower()]

            if not items:
                hist_text.insert(tk.END, "No matching recorded messages.")
            else:
                for item in items[-80:]:
                    sender = item.get("sender", "unknown").upper()
                    msg = item.get("message", "")
                    ts = item.get("timestamp", "")
                    icon = "👤" if sender == "USER" else "🤖"
                    hist_text.insert(tk.END, f"[{ts}] {icon} {sender}:\n{msg}\n\n")

            hist_text.configure(state="disabled")

        populate_history()
        search_entry.bind("<KeyRelease>", lambda e: populate_history(search_entry.get().strip()))

        # Footer row
        footer = tk.Frame(content, bg=THEME["surface_bg"])
        footer.pack(fill="x")

        def clear_from_dialog():
            confirm = messagebox.askyesno(
                "Clear History", "Delete all chat logs permanently?", parent=hist_win
            )
            if confirm:
                self.engine.clear_history_on_disk()
                history_data.clear()
                count_lbl.configure(text="Total recorded messages: 0")
                populate_history()

        clear_btn = tk.Button(
            footer,
            text="🗑 Clear History",
            bg=THEME["btn_clear_bg"],
            fg="#FFFFFF",
            font=FONTS["button"],
            bd=0,
            padx=12,
            pady=6,
            cursor="hand2",
            relief="flat",
            command=clear_from_dialog,
        )
        clear_btn.pack(side="left")

        close_btn = tk.Button(
            footer,
            text="Close",
            bg=THEME["send_btn_bg"],
            fg="#FFFFFF",
            font=FONTS["button"],
            bd=0,
            padx=16,
            pady=6,
            cursor="hand2",
            relief="flat",
            command=hist_win.destroy,
        )
        close_btn.pack(side="right")

    def open_teach_dialog(self):
        """Allows users to teach the chatbot new patterns and responses dynamically."""
        teach_win = tk.Toplevel(self)
        teach_win.title("Teach NexaBot – Add Knowledge")
        teach_win.geometry("520x440")
        teach_win.resizable(False, False)
        teach_win.configure(bg=THEME["surface_bg"])
        teach_win.transient(self)
        teach_win.grab_set()

        self._center_modal(teach_win, 520, 440)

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
            relief="flat",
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
            relief="flat",
            command=teach_win.destroy,
        )
        cancel_btn.pack(side="right", padx=(0, 8))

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
