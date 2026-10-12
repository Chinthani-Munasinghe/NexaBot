"""
Style definitions, color palettes, and typography configurations for NexaBot.
Designed for a sleek, modern dark-themed user interface using standard Tkinter / ttk.
"""

# Visual Theme Colors
THEME = {
    # Main Window & Containers
    "window_bg": "#0B0F19",       # Deep Obsidian / Dark Slate
    "header_bg": "#111827",       # Charcoal Header
    "chat_bg": "#0F172A",         # Slate 900 Chat canvas
    "surface_bg": "#1E293B",      # Slate 800 Surface
    "surface_border": "#334155",  # Slate 700 Border

    # Message Bubbles
    "user_bubble_bg": "#2563EB",  # Vibrant Royal Blue
    "user_bubble_fg": "#FFFFFF",  # Pure White Text
    "bot_bubble_bg": "#1E293B",   # Sleek Slate 800
    "bot_bubble_fg": "#F8FAFC",   # Slate 50 Text
    "bot_bubble_border": "#334155",
    "timestamp_fg": "#94A3B8",    # Slate 400 Muted Time

    # Status Indicators
    "offline_dot": "#10B981",     # Emerald Green Dot
    "offline_text": "#34D399",    # Light Emerald Text
    "offline_badge_bg": "#064E3B",# Dark Forest Green Pill

    # Inputs & Controls
    "input_bg": "#1E293B",        # Input field background
    "input_fg": "#F8FAFC",        # Input text color
    "input_border": "#3B82F6",    # Blue Accent on Focus
    "placeholder_fg": "#64748B",  # Muted Placeholder

    # Buttons
    "send_btn_bg": "#2563EB",     # Send Button Blue
    "send_btn_hover": "#1D4ED8",  # Hover Blue
    "send_btn_fg": "#FFFFFF",     # Send text
    "btn_bg": "#334155",          # Action Button Slate
    "btn_hover": "#475569",       # Hover Slate
    "btn_fg": "#F1F5F9",          # Action Button Text
    "btn_clear_bg": "#DC2626",    # Clear Button Red
    "btn_clear_hover": "#B91C1C", # Hover Red

    # System & Badges
    "system_badge_bg": "#1E293B",
    "system_badge_fg": "#94A3B8",
    "system_badge_border": "#475569",

    # Typing Indicator
    "typing_bg": "#1E293B",
    "typing_fg": "#38BDF8",       # Sky Blue Accent
}

# Typography
FONTS = {
    "header_title": ("Segoe UI", 12, "bold"),
    "header_subtitle": ("Segoe UI", 9),
    "header_badge": ("Segoe UI", 8, "bold"),
    "message_body": ("Segoe UI", 10),
    "message_time": ("Segoe UI", 8),
    "input": ("Segoe UI", 10),
    "button": ("Segoe UI", 9, "bold"),
    "system": ("Segoe UI", 8, "italic"),
    "typing": ("Segoe UI", 9, "italic"),
}
