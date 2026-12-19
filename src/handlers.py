from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from db import tasks, users
from src.keyboards import tasks_keyboard

router = Router()


class AddTask(StatesGroup):
    title = State()


class DoneTask(StatesGroup):
    number = State()


class DeleteTask(StatesGroup):
    number = State()


def format_tasks(task_list: list[tuple[int, str, int]]) -> str:
    if not task_list:
        return "У вас пока нет задач. Добавьте первую командой /add"
    lines = ["📋 Ваши задачи:\n"]
    for number, (_task_id, title, is_done) in enumerate(task_list, start=1):
        mark = "✅" if is_done else "⬜"
        lines.append(f"{number}. {mark} {title}")
    return "\n".join(lines)


# ---------- /start ----------
@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user = message.from_user
    users.register_user(user.id, user.first_name)
    await message.answer(
        f"Привет, {user.first_name}! 👋\n"
        "Я — твой личный трекер задач.\n\n"
        "/add — добавить задачу\n"
        "/tasks — список задач\n"
        "/done — отметить выполненной\n"
        "/delete — удалить задачу\n"
        "/stats — статистика\n"
        "/cancel — отменить текущее действие"
    )


# ---------- /cancel ----------
@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    if await state.get_state() is None:
        await message.answer("Нечего отменять.")
        return
    await state.clear()
    await message.answer("Действие отменено.")


# ---------- /add ----------
@router.message(Command("add"))
async def cmd_add(message: Message, state: FSMContext):
    await state.set_state(AddTask.title)
    await message.answer("Введите название задачи (или /cancel для отмены):")


@router.message(AddTask.title, F.text & ~F.text.startswith("/"))
async def process_add_title(message: Message, state: FSMContext):
    title = message.text.strip()
    if not title:
        await message.answer("Название не может быть пустым. Попробуйте ещё раз:")
        return
    tasks.add_task(message.from_user.id, title)
    await state.clear()
    await message.answer(f"Задача «{title}» добавлена ✅")


#tasks
@router.message(Command("tasks"))
async def cmd_tasks(message: Message, state: FSMContext):
    await state.clear()
    task_list = tasks.get_tasks(message.from_user.id)
    await message.answer(format_tasks(task_list), reply_markup=tasks_keyboard(task_list))


#done
@router.message(Command("done"))
async def cmd_done(message: Message, state: FSMContext):
    if not tasks.get_tasks(message.from_user.id):
        await message.answer("У вас пока нет задач. Добавьте первую командой /add")
        return
    await state.set_state(DoneTask.number)
    await message.answer("Введите номер задачи, которую нужно отметить выполненной (или /cancel):")


@router.message(DoneTask.number, F.text & ~F.text.startswith("/"))
async def process_done_number(message: Message, state: FSMContext):
    text = message.text.strip()
    if not text.isdigit():
        await message.answer("Номер должен быть числом. Попробуйте ещё раз:")
        return

    user_id = message.from_user.id
    task_id = tasks.get_task_id_by_number(user_id, int(text))
    if task_id is None or not tasks.mark_done(user_id, task_id):
        await message.answer(f"❌ Задача №{text} не найдена. Проверьте номер в /tasks:")
        return

    await state.clear()
    await message.answer(f"Задача №{text} отмечена выполненной ✅")


#delete
@router.message(Command("delete"))
async def cmd_delete(message: Message, state: FSMContext):
    if not tasks.get_tasks(message.from_user.id):
        await message.answer("У вас пока нет задач. Добавьте первую командой /add")
        return
    await state.set_state(DeleteTask.number)
    await message.answer("Введите номер задачи, которую нужно удалить (или /cancel):")


@router.message(DeleteTask.number, F.text & ~F.text.startswith("/"))
async def process_delete_number(message: Message, state: FSMContext):
    text = message.text.strip()
    if not text.isdigit():
        await message.answer("Номер должен быть числом. Попробуйте ещё раз:")
        return

    user_id = message.from_user.id
    task_id = tasks.get_task_id_by_number(user_id, int(text))
    if task_id is None or not tasks.delete_task(user_id, task_id):
        await message.answer(f"❌ Задача №{text} не найдена. Проверьте номер в /tasks:")
        return

    await state.clear()
    await message.answer(f"Задача №{text} удалена 🗑\nНумерация в /tasks обновилась.")


#stats
@router.message(Command("stats"))
async def cmd_stats(message: Message, state: FSMContext):
    await state.clear()
    stats = tasks.get_stats(message.from_user.id)
    await message.answer(
        "📊 Статистика:\n\n"
        f"Всего задач: {stats['total']}\n"
        f"✅ Выполнено: {stats['done']}\n"
        f"⬜ Не выполнено: {stats['not_done']}"
    )


# Inline-кнопка «✅ N» из /tasks 
@router.callback_query(F.data.startswith("done:"))
async def callback_done(callback: CallbackQuery):
    user_id = callback.from_user.id
    task_id = int(callback.data.split(":")[1])

    if not tasks.mark_done(user_id, task_id):
        await callback.answer("❌ Задача не найдена", show_alert=True)
        return

    task_list = tasks.get_tasks(user_id)
    try:
        await callback.message.edit_text(
            format_tasks(task_list), reply_markup=tasks_keyboard(task_list)
        )
    except TelegramBadRequest:
        pass  # текст не изменился — игнорируем
    await callback.answer("Готово ✅")
