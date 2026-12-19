from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def tasks_keyboard(tasks: list[tuple[int, str, int]]) -> InlineKeyboardMarkup | None:
    """Кнопка «✅ №» для каждой невыполненной задачи. callback_data = done:<id задачи>."""
    buttons = [
        InlineKeyboardButton(text=f"✅ {number}", callback_data=f"done:{task_id}")
        for number, (task_id, _title, is_done) in enumerate(tasks, start=1)
        if not is_done
    ]
    if not buttons:
        return None

    rows = [buttons[i:i + 4] for i in range(0, len(buttons), 4)]
    return InlineKeyboardMarkup(inline_keyboard=rows)
