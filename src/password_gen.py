"""Генератор надёжных паролей"""

from __future__ import annotations

import secrets
import string


def generate_password(
    length: int = 16,
    use_upper: bool = True,
    use_lower: bool = True,
    use_digits: bool = True,
    use_symbols: bool = True,
) -> str:
    length = max(8, min(64, int(length)))
    pools: list[str] = []
    if use_lower:
        pools.append(string.ascii_lowercase)
    if use_upper:
        pools.append(string.ascii_uppercase)
    if use_digits:
        pools.append(string.digits)
    if use_symbols:
        pools.append("!@#$%^&*()-_=+[]{}?,.")
    if not pools:
        pools = [string.ascii_letters, string.digits]

    # Гарантируем хотя бы по одному символу из каждой выбранной группы
    chars = [secrets.choice(p) for p in pools]
    alphabet = "".join(pools)
    while len(chars) < length:
        chars.append(secrets.choice(alphabet))
    # Перемешиваем
    for i in range(len(chars) - 1, 0, -1):
        j = secrets.randbelow(i + 1)
        chars[i], chars[j] = chars[j], chars[i]
    return "".join(chars)
