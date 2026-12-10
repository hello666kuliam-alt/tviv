"""Оценка силы пароля (локально, без интернета)"""

from __future__ import annotations

import re


def score_password(password: str) -> tuple[int, str, str]:
    """
    Возвращает (0..4, метка, цвет).
    0 — очень слабый, 4 — отличный.
    """
    if not password:
        return 0, "пусто", "#888888"

    score = 0
    length = len(password)

    if length >= 8:
        score += 1
    if length >= 12:
        score += 1
    if length >= 16:
        score += 1

    classes = 0
    if re.search(r"[a-z]", password):
        classes += 1
    if re.search(r"[A-Z]", password):
        classes += 1
    if re.search(r"\d", password):
        classes += 1
    if re.search(r"[^a-zA-Z0-9]", password):
        classes += 1

    if classes >= 3:
        score += 1
    if classes >= 4 and length >= 12:
        score += 1

    # Штрафы за простоту
    lower = password.lower()
    weak = ("password", "qwerty", "123456", "admin", "letmein", "welcome", "йцукен")
    if any(w in lower for w in weak):
        score = min(score, 1)
    if re.fullmatch(r"\d+", password):
        score = min(score, 1)
    if re.fullmatch(r"[a-zA-Z]+", password) and length < 14:
        score = min(score, 2)

    score = max(0, min(4, score))
    labels = {
        0: "очень слабый",
        1: "слабый",
        2: "средний",
        3: "хороший",
        4: "отличный",
    }
    colors = {
        0: "#ff4d4d",
        1: "#ff8c42",
        2: "#f0c040",
        3: "#6bcb77",
        4: "#2ecc71",
    }
    return score, labels[score], colors[score]
