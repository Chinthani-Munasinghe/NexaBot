"""
ChatView component implementing scrollable chat bubble rendering.
Supports distinct visual styling for User, Bot, and System messages,
smooth mousewheel scrolling, responsive text wrapping, and typing indicators.
"""

from datetime import datetime
import tkinter as tk
from tkinter import ttk
from typing import List, Optional

from utils.helpers import get_time_string
from .styles import FONTS, THEME


class ChatView(tk.Frame):
    """
    Scrollable canvas-based message display for NexaBot.
    Renders card-like message bubbles with timestamps and responsive reflow.
    """

    def __init__(self, parent: tk.Widget, **kwargs):
        super().__init__(parent, bg=THEME["chat_bg"], **kwargs)

        self._labels_to_rewrap: List[tk.Label] = []
        self._typing_frame: Optional[tk.Frame] = None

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

    def _on_frame_configure(self, event=None):
        """Update scroll region when the inner frame changes size."""
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        """Resize the inner frame to match canvas width and reflow text labels."""
        canvas_width = event.width
        self.canvas.itemconfig(self.window_id, width=canvas_width)

        # Update wraplength for message labels (65% of current canvas width)
        new_wrap = max(240, int(canvas_width * 0.65))
        for lbl in self._labels_to_rewrap:
            try:
                lbl.configure(wraplength=new_wrap)
            except tk.TclError:
                pass

    def _bind_mousewheel(self, widget: tk.Widget):
        """Recursively bind mousewheel scrolling."""
        widget.bind("<MouseWheel>", self._on_mousewheel, add="+")
        # Linux bindings
        widget.bind("<Button-4>", self._on_mousewheel_up, add="+")
        widget.bind("<Button-5>", self._on_mousewheel_down, add="+")

    def _on_mousewheel(self, event):
        """Handle standard Windows mousewheel event."""
        # Scroll canvas by delta
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_mousewheel_up(self, event):
        self.canvas.yview_scroll(-1, "units")

    def _on_mousewheel_down(self, event):
        self.canvas.yview_scroll(1, "units")

    def add_user_message(self, text: str, timestamp: Optional[str] = None):
        """
        Renders a user message bubble aligned to the right.
        Vibrant accent color with user avatar.
        """
        time_str = timestamp or get_time_string()

        # Outer row frame
        row = tk.Frame(self.scrollable_frame, bg=THEME["chat_bg"])
        row.pack(fill="x", padx=16, pady=6, anchor="e")
        self._bind_mousewheel(row)

        # Bubble container aligned to the right
        bubble_container = tk.Frame(row, bg=THEME["chat_bg"])
        bubble_container.pack(side="right", anchor="e")
        self._bind_mousewheel(bubble_container)

        # Message Card
        bubble = tk.Frame(
            bubble_container,
            bg=THEME["user_bubble_bg"],
            padx=12,
            pady=8,
            relief="flat",
        )
        bubble.pack(side="top", anchor="e")
        self._bind_mousewheel(bubble)

        # Text label with wrap length
        current_width = self.canvas.winfo_width()
        wrap_width = max(240, int(current_width * 0.65)) if current_width > 100 else 360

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
            text=f"{time_str} 👤",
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
        Sleek dark card styling with bot icon.
        """
        time_str = timestamp or get_time_string()

        # Outer row frame
        row = tk.Frame(self.scrollable_frame, bg=THEME["chat_bg"])
        row.pack(fill="x", padx=16, pady=6, anchor="w")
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
            padx=12,
            pady=8,
            highlightbackground=THEME["bot_bubble_border"],
            highlightthickness=1,
            relief="flat",
        )
        bubble.pack(side="top", anchor="w")
        self._bind_mousewheel(bubble)

        # Text label with wrap length
        current_width = self.canvas.winfo_width()
        wrap_width = max(240, int(current_width * 0.65)) if current_width > 100 else 360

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
        self._typing_frame.pack(fill="x", padx=16, pady=4, anchor="w")
        self._bind_mousewheel(self._typing_frame)

        pill = tk.Frame(
            self._typing_frame,
            bg=THEME["surface_bg"],
            padx=10,
            pady=4,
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
            self._typing_frame.destroy()
            self._typing_frame = None
            self.canvas.update_idletasks()

    def add_system_message(self, text: str):
        """Renders a subtle centered system announcement."""
        row = tk.Frame(self.scrollable_frame, bg=THEME["chat_bg"])
        row.pack(fill="x", padx=16, pady=8)
        self._bind_mousewheel(row)

        pill = tk.Frame(
            row,
            bg=THEME["system_badge_bg"],
            padx=12,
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
        """Removes all messages from the chat area."""
        self.hide_typing_indicator()
        self._labels_to_rewrap.clear()
        for child in self.scrollable_frame.winfo_children():
            child.destroy()
        self.canvas.update_idletasks()
        self.canvas.configure(scrollregion=(0, 0, 0, 0))

    def scroll_to_bottom(self):
        """Ensures the view smoothly jumps to the most recent message."""
        self.canvas.update_idletasks()
        self.canvas.yview_moveto(1.0)
