"""
Style definitions, color palettes, and typography configurations for NexaBot.
Designed for a sleek, modern desktop user interface using standard Tkinter / ttk.
Supports dark mode by default with light theme capability.
"""

DARK_THEME = {
    # Main Window & Containers
    "window_bg": "#0B0F19",       # Deep Obsidian / Dark Slate
    "header_bg": "#111827",       # Charcoal Header
    "sidebar_bg": "#0E1526",      # Sleek Dark Sidebar
    "sidebar_border": "#1E293B",  # Subtle Border
    "sidebar_btn_hover": "#1E293B",
    "sidebar_btn_active": "#2563EB",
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
    "offline_badge_border": "#059669",

    # Inputs & Controls
    "input_bg": "#1E293B",        # Input field background
    "input_fg": "#F8FAFC",        # Input text color
    "input_border": "#3B82F6",    # Blue Accent on Focus
    "placeholder_fg": "#64748B",  # Muted Placeholder

    # Buttons
    "send_btn_bg": "#2563EB",     # Send Button Blue
    "send_btn_hover": "#1D4ED8",  # Hover Blue
    "send_btn_fg": "#FFFFFF",     # Send text
    "send_btn_disabled_bg": "#1E293B",
    "send_btn_disabled_fg": "#64748B",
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

    # Quick Command Chips
    "chip_bg": "#1E293B",
    "chip_fg": "#93C5FD",
    "chip_border": "#334155",
    "chip_hover_bg": "#2563EB",
    "chip_hover_fg": "#FFFFFF",

    # Empty State
    "empty_bg": "#131C31",
    "empty_border": "#1E293B",
    "empty_title_fg": "#F8FAFC",
    "empty_sub_fg": "#94A3B8",
}

LIGHT_THEME = {
    # Main Window & Containers
    "window_bg": "#F1F5F9",
    "header_bg": "#FFFFFF",
    "sidebar_bg": "#F8FAFC",
    "sidebar_border": "#CBD5E1",
    "sidebar_btn_hover": "#E2E8F0",
    "sidebar_btn_active": "#2563EB",
    "chat_bg": "#F8FAFC",
    "surface_bg": "#FFFFFF",
    "surface_border": "#E2E8F0",

    # Message Bubbles
    "user_bubble_bg": "#2563EB",
    "user_bubble_fg": "#FFFFFF",
    "bot_bubble_bg": "#FFFFFF",
    "bot_bubble_fg": "#0F172A",
    "bot_bubble_border": "#CBD5E1",
    "timestamp_fg": "#64748B",

    # Status Indicators
    "offline_dot": "#10B981",
    "offline_text": "#047857",
    "offline_badge_bg": "#D1FAE5",
    "offline_badge_border": "#10B981",

    # Inputs & Controls
    "input_bg": "#FFFFFF",
    "input_fg": "#0F172A",
    "input_border": "#2563EB",
    "placeholder_fg": "#94A3B8",

    # Buttons
    "send_btn_bg": "#2563EB",
    "send_btn_hover": "#1D4ED8",
    "send_btn_fg": "#FFFFFF",
    "send_btn_disabled_bg": "#E2E8F0",
    "send_btn_disabled_fg": "#94A3B8",
    "btn_bg": "#E2E8F0",
    "btn_hover": "#CBD5E1",
    "btn_fg": "#1E293B",
    "btn_clear_bg": "#EF4444",
    "btn_clear_hover": "#DC2626",

    # System & Badges
    "system_badge_bg": "#E2E8F0",
    "system_badge_fg": "#475569",
    "system_badge_border": "#CBD5E1",

    # Typing Indicator
    "typing_bg": "#EFF6FF",
    "typing_fg": "#0284C7",

    # Quick Command Chips
    "chip_bg": "#EFF6FF",
    "chip_fg": "#1D4ED8",
    "chip_border": "#BFDBFE",
    "chip_hover_bg": "#2563EB",
    "chip_hover_fg": "#FFFFFF",

    # Empty State
    "empty_bg": "#FFFFFF",
    "empty_border": "#E2E8F0",
    "empty_title_fg": "#0F172A",
    "empty_sub_fg": "#64748B",
}

# Active default theme
THEME = DARK_THEME.copy()

# Typography
FONTS = {
    "app_title": ("Segoe UI", 13, "bold"),
    "app_subtitle": ("Segoe UI", 8),
    "header_title": ("Segoe UI", 12, "bold"),
    "header_subtitle": ("Segoe UI", 9),
    "header_badge": ("Segoe UI", 8, "bold"),
    "sidebar_header": ("Segoe UI", 9, "bold"),
    "sidebar_btn": ("Segoe UI", 9),
    "sidebar_btn_bold": ("Segoe UI", 9, "bold"),
    "sidebar_badge": ("Segoe UI", 7, "bold"),
    "message_body": ("Segoe UI", 10),
    "message_time": ("Segoe UI", 8),
    "input": ("Segoe UI", 10),
    "button": ("Segoe UI", 9, "bold"),
    "chip": ("Segoe UI", 8, "bold"),
    "system": ("Segoe UI", 8, "italic"),
    "typing": ("Segoe UI", 9, "italic"),
    "empty_title": ("Segoe UI", 15, "bold"),
    "empty_desc": ("Segoe UI", 9),
    "empty_btn": ("Segoe UI", 8, "bold"),
}
