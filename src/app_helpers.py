"""Вспомогательные вещи для UI"""

from __future__ import annotations

import customtkinter as ctk


def set_theme(mode: str) -> None:
    """mode: 'dark' | 'light' | 'system'"""
    if mode not in ("dark", "light", "system"):
        mode = "dark"
    ctk.set_appearance_mode(mode)


def next_theme(current: str) -> str:
    order = ["dark", "light", "system"]
    try:
        i = order.index(current)
    except ValueError:
        i = 0
    return order[(i + 1) % len(order)]
