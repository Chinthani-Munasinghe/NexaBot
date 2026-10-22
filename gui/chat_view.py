"""
ChatView component implementing scrollable chat bubble rendering for NexaBot.
Supports distinct visual styling for User, Bot, and System messages,
smooth mousewheel scrolling, responsive text wrapping, empty state display,
and local typing indicators.
"""

from datetime import datetime
import tkinter as tk
from tkinter import ttk
from typing import Callable, List, Optional

from utils.helpers import get_time_string
from .styles import FONTS, THEME


class ChatView(tk.Frame):
    """
    Scrollable canvas-based message display for NexaBot.
    Renders card-like message bubbles with timestamps, avatars,
    responsive reflow, and an attractive empty state.
    """

    def __init__(self, parent: tk.Widget, on_prompt_click: Optional[Callable[[str], None]] = None, **kwargs):
        super().__init__(parent, bg=THEME["chat_bg"], **kwargs)

        self._on_prompt_click = on_prompt_click
        self._labels_to_rewrap: List[tk.Label] = []
        self._typing_frame: Optional[tk.Frame] = None
        self._empty_state_frame: Optional[tk.Frame] = None
        self._message_count: int = 0

        # Create Canvas and custom Scrollbar
        self.canvas = tk.Canvas(
            self,
            bg=THEME["chat_bg"],
            bd=0,
            highlightthickness=0,
            relief="flat",
        )
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        # Inner container frame inside the canvas
        self.scrollable_frame = tk.Frame(self.canvas, bg=THEME["chat_bg"])
        self.window_id = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")

        # Dynamic resizing and scroll configuration
        self.scrollable_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        # Mouse wheel support across platforms
        self._bind_mousewheel(self)
        self._bind_mousewheel(self.canvas)
        self._bind_mousewheel(self.scrollable_frame)

        # Initially show empty state
        self.show_empty_state()

    def _on_frame_configure(self, event=None):
        """Update scroll region when the inner frame changes size."""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        """Resize the inner frame to match canvas width and reflow text labels."""
        canvas_width = event.width
        self.canvas.itemconfig(self.window_id, width=canvas_width)

        # Update wraplength for message labels (68% of current canvas width, min 250)
        new_wrap = max(260, int(canvas_width * 0.68))
        for lbl in self._labels_to_rewrap:
            try:
                if lbl.winfo_exists():
                    lbl.configure(wraplength=new_wrap)
            except tk.TclError:
                pass

    def _bind_mousewheel(self, widget: tk.Widget):
        """Recursively bind mousewheel scrolling."""
        widget.bind("<MouseWheel>", self._on_mousewheel, add="+")
        widget.bind("<Button-4>", self._on_mousewheel_up, add="+")
        widget.bind("<Button-5>", self._on_mousewheel_down, add="+")

    def _on_mousewheel(self, event):
        """Handle standard Windows mousewheel event."""
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_mousewheel_up(self, event):
        self.canvas.yview_scroll(-1, "units")

    def _on_mousewheel_down(self, event):
        self.canvas.yview_scroll(1, "units")

    def show_empty_state(self):
        """Renders the modern welcome empty-state screen."""
        self.hide_empty_state()
        if self._message_count > 0:
            return

        self._empty_state_frame = tk.Frame(self.scrollable_frame, bg=THEME["chat_bg"], pady=40)
        self._empty_state_frame.pack(fill="both", expand=True)
        self._bind_mousewheel(self._empty_state_frame)

        # Card container
        card = tk.Frame(
            self._empty_state_frame,
            bg=THEME["empty_bg"],
            padx=28,
            pady=24,
            highlightbackground=THEME["empty_border"],
            highlightthickness=1,
        )
        card.pack(anchor="center", padx=20)
        self._bind_mousewheel(card)

        # Big Bot Icon
        icon_lbl = tk.Label(
            card,
            text="🤖",
            bg=THEME["empty_bg"],
            font=("Segoe UI", 36),
        )
        icon_lbl.pack(pady=(0, 6))
        self._bind_mousewheel(icon_lbl)

        # Welcome Title
        title_lbl = tk.Label(
            card,
            text="Welcome to NexaBot",
            bg=THEME["empty_bg"],
            fg=THEME["empty_title_fg"],
            font=FONTS["empty_title"],
        )
        title_lbl.pack(pady=(0, 4))
        self._bind_mousewheel(title_lbl)

        # Subtitle
        sub_lbl = tk.Label(
            card,
            text="Your offline Python assistant",
            bg=THEME["empty_bg"],
            fg=THEME["typing_fg"],
            font=FONTS["message_body"],
        )
        sub_lbl.pack(pady=(0, 10))
        self._bind_mousewheel(sub_lbl)

        # Explanatory text
        desc_text = (
            "Ask me anything from the available offline knowledge base,\n"
            "test safe mathematical calculations, or check live system time."
        )
        desc_lbl = tk.Label(
            card,
            text=desc_text,
            bg=THEME["empty_bg"],
            fg=THEME["empty_sub_fg"],
            font=FONTS["empty_desc"],
            justify="center",
        )
        desc_lbl.pack(pady=(0, 18))
        self._bind_mousewheel(desc_lbl)

        # Interactive quick prompts
        prompt_label = tk.Label(
            card,
            text="Try asking:",
            bg=THEME["empty_bg"],
            fg=THEME["timestamp_fg"],
            font=("Segoe UI", 8, "bold"),
        )
        prompt_label.pack(anchor="w", pady=(0, 6))
        self._bind_mousewheel(prompt_label)

        suggestions = [
            ("⏰ What time is it?", "What time is it?"),
            ("📅 What is today's date?", "What is today's date?"),
            ("🧮 Calculate 25 + 30", "calculate 25 + 30"),
            ("👤 My name is Chinthani", "My name is Chinthani."),
            ("❓ What can you do?", "What can you do?"),
        ]

        chip_container = tk.Frame(card, bg=THEME["empty_bg"])
        chip_container.pack(fill="x", pady=(0, 6))
        self._bind_mousewheel(chip_container)

        for label_text, query_text in suggestions:
            btn = tk.Button(
                chip_container,
                text=label_text,
                bg=THEME["chip_bg"],
                fg=THEME["chip_fg"],
                activebackground=THEME["chip_hover_bg"],
                activeforeground=THEME["chip_hover_fg"],
                font=FONTS["chip"],
                bd=0,
                padx=10,
                pady=4,
                cursor="hand2",
                relief="flat",
                command=lambda q=query_text: self._handle_suggestion_click(q),
            )
            btn.pack(side="top", fill="x", pady=2)
            self._bind_mousewheel(btn)

            # Hover effect
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg=THEME["chip_hover_bg"], fg=THEME["chip_hover_fg"]))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=THEME["chip_bg"], fg=THEME["chip_fg"]))

        self.scroll_to_bottom()

    def hide_empty_state(self):
        """Destroys the empty state card if visible."""
        if self._empty_state_frame is not None:
            self._empty_state_frame.destroy()
            self._empty_state_frame = None

    def _handle_suggestion_click(self, query: str):
        """Dispatches suggestion click to parent app handler."""
        if self._on_prompt_click:
            self._on_prompt_click(query)

    def add_user_message(self, text: str, timestamp: Optional[str] = None):
        """
        Renders a user message bubble aligned to the right.
        Vibrant accent color with user avatar.
        """
        self.hide_empty_state()
        self._message_count += 1
        time_str = timestamp or get_time_string()

        # Outer row frame
        row = tk.Frame(self.scrollable_frame, bg=THEME["chat_bg"])
        row.pack(fill="x", padx=18, pady=6, anchor="e")
        self._bind_mousewheel(row)

        # Bubble container aligned to the right
        bubble_container = tk.Frame(row, bg=THEME["chat_bg"])
        bubble_container.pack(side="right", anchor="e")
        self._bind_mousewheel(bubble_container)

        # Message Card
        bubble = tk.Frame(
            bubble_container,
            bg=THEME["user_bubble_bg"],
            padx=14,
            pady=9,
            relief="flat",
        )
        bubble.pack(side="top", anchor="e")
        self._bind_mousewheel(bubble)

        # Text label with wrap length
        current_width = self.canvas.winfo_width()
        wrap_width = max(260, int(current_width * 0.68)) if current_width > 100 else 380

        msg_label = tk.Label(
            bubble,
            text=text,
            bg=THEME["user_bubble_bg"],
            fg=THEME["user_bubble_fg"],
            font=FONTS["message_body"],
            justify="left",
            wraplength=wrap_width,
            anchor="w",
        )
        msg_label.pack(side="top", anchor="w")
        self._labels_to_rewrap.append(msg_label)
        self._bind_mousewheel(msg_label)

        # Timestamp & Avatar footer
        footer = tk.Frame(bubble_container, bg=THEME["chat_bg"])
        footer.pack(side="top", anchor="e", pady=(2, 0))
        self._bind_mousewheel(footer)

        time_lbl = tk.Label(
            footer,
            text=f"{time_str} 👤 You",
            bg=THEME["chat_bg"],
            fg=THEME["timestamp_fg"],
            font=FONTS["message_time"],
        )
        time_lbl.pack(side="right")
        self._bind_mousewheel(time_lbl)

        self.scroll_to_bottom()

    def add_bot_message(self, text: str, timestamp: Optional[str] = None):
        """
        Renders a bot message bubble aligned to the left.
        Sleek card styling with bot icon and clean header.
        """
        self.hide_empty_state()
        self._message_count += 1
        time_str = timestamp or get_time_string()

        # Outer row frame
        row = tk.Frame(self.scrollable_frame, bg=THEME["chat_bg"])
        row.pack(fill="x", padx=18, pady=6, anchor="w")
        self._bind_mousewheel(row)

        # Bubble container aligned to the left
        bubble_container = tk.Frame(row, bg=THEME["chat_bg"])
        bubble_container.pack(side="left", anchor="w")
        self._bind_mousewheel(bubble_container)

        # Bot Avatar Header Badge
        header = tk.Frame(bubble_container, bg=THEME["chat_bg"])
        header.pack(side="top", anchor="w", pady=(0, 2))
        self._bind_mousewheel(header)

        avatar_lbl = tk.Label(
            header,
            text="🤖 NexaBot",
            bg=THEME["chat_bg"],
            fg=THEME["typing_fg"],
            font=FONTS["header_badge"],
        )
        avatar_lbl.pack(side="left")
        self._bind_mousewheel(avatar_lbl)

        # Message Card
        bubble = tk.Frame(
            bubble_container,
            bg=THEME["bot_bubble_bg"],
            padx=14,
            pady=9,
            highlightbackground=THEME["bot_bubble_border"],
            highlightthickness=1,
            relief="flat",
        )
        bubble.pack(side="top", anchor="w")
        self._bind_mousewheel(bubble)

        # Text label with wrap length
        current_width = self.canvas.winfo_width()
        wrap_width = max(260, int(current_width * 0.68)) if current_width > 100 else 380

        msg_label = tk.Label(
            bubble,
            text=text,
            bg=THEME["bot_bubble_bg"],
            fg=THEME["bot_bubble_fg"],
            font=FONTS["message_body"],
            justify="left",
            wraplength=wrap_width,
            anchor="w",
        )
        msg_label.pack(side="top", anchor="w")
        self._labels_to_rewrap.append(msg_label)
        self._bind_mousewheel(msg_label)

        # Timestamp footer
        footer = tk.Frame(bubble_container, bg=THEME["chat_bg"])
        footer.pack(side="top", anchor="w", pady=(2, 0))
        self._bind_mousewheel(footer)

        time_lbl = tk.Label(
            footer,
            text=time_str,
            bg=THEME["chat_bg"],
            fg=THEME["timestamp_fg"],
            font=FONTS["message_time"],
        )
        time_lbl.pack(side="left")
        self._bind_mousewheel(time_lbl)

        self.scroll_to_bottom()

    def show_typing_indicator(self):
        """Displays a clean '🤖 NexaBot is thinking...' indicator."""
        if self._typing_frame is not None:
            return

        self._typing_frame = tk.Frame(self.scrollable_frame, bg=THEME["chat_bg"])
        self._typing_frame.pack(fill="x", padx=18, pady=4, anchor="w")
        self._bind_mousewheel(self._typing_frame)

        pill = tk.Frame(
            self._typing_frame,
            bg=THEME["surface_bg"],
            padx=12,
            pady=5,
            highlightbackground=THEME["surface_border"],
            highlightthickness=1,
        )
        pill.pack(side="left")
        self._bind_mousewheel(pill)

        lbl = tk.Label(
            pill,
            text="🤖 NexaBot is thinking...",
            bg=THEME["surface_bg"],
            fg=THEME["typing_fg"],
            font=FONTS["typing"],
        )
        lbl.pack()
        self._bind_mousewheel(lbl)

        self.scroll_to_bottom()

    def hide_typing_indicator(self):
        """Removes the typing indicator widget."""
        if self._typing_frame is not None:
            try:
                self._typing_frame.destroy()
            except Exception:
                pass
            self._typing_frame = None
            self.canvas.update_idletasks()

    def add_system_message(self, text: str):
        """Renders a subtle centered system announcement."""
        self.hide_empty_state()
        row = tk.Frame(self.scrollable_frame, bg=THEME["chat_bg"])
        row.pack(fill="x", padx=18, pady=8)
        self._bind_mousewheel(row)

        pill = tk.Frame(
            row,
            bg=THEME["system_badge_bg"],
            padx=14,
            pady=4,
            highlightbackground=THEME["system_badge_border"],
            highlightthickness=1,
        )
        pill.pack(anchor="center")
        self._bind_mousewheel(pill)

        lbl = tk.Label(
            pill,
            text=text,
            bg=THEME["system_badge_bg"],
            fg=THEME["system_badge_fg"],
            font=FONTS["system"],
        )
        lbl.pack()
        self._bind_mousewheel(lbl)

        self.scroll_to_bottom()

    def clear(self):
        """Removes all messages from the chat area and resets empty state."""
        self.hide_typing_indicator()
        self._labels_to_rewrap.clear()
        self._message_count = 0
        for child in self.scrollable_frame.winfo_children():
            child.destroy()
        self.canvas.update_idletasks()
        self.canvas.configure(scrollregion=(0, 0, 0, 0))
        self.show_empty_state()

    def scroll_to_bottom(self):
        """Ensures the view smoothly jumps to the most recent message."""
        self.canvas.update_idletasks()
        self.canvas.yview_moveto(1.0)
