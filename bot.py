import asyncio
import logging

from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.types import WebAppInfo, InlineKeyboardButton

from decouple import config

# ─────────────────────────────────────────────
#  Вставь свой токен сюда
# ─────────────────────────────────────────────
TOKEN = config('BOT_TOKEN')

bot = Bot(token=TOKEN)
dp = Dispatcher()

# ══════════════════════════════════════════════
#  Клавиатуры
# ══════════════════════════════════════════════

def kb_main_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Заказать справку",  callback_data="sec_spravka")],
        [InlineKeyboardButton(text="📅 Расписание",        callback_data="sec_rasp")],
        [InlineKeyboardButton(text="📊 Ведомости",         callback_data="sec_ved")],
        [InlineKeyboardButton(text="📰 Новости",           callback_data="sec_news")],
        [InlineKeyboardButton(text="❓ FAQ",               callback_data="faq_menu")],
    ])


def kb_url_section(btn_text: str, url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=btn_text, web_app=WebAppInfo(url=url))],
        [InlineKeyboardButton(text="🏠 Вернуться в меню", callback_data="main_menu")],
    ])


def kb_faq_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📚 Учёба и экзамены",  callback_data="faq_study")],
        [InlineKeyboardButton(text="🧠 Стресс и мотивация", callback_data="faq_stress")],
        [InlineKeyboardButton(text="🏫 Учебный процесс",   callback_data="faq_process")],
        [InlineKeyboardButton(text="🏠 Вернуться в меню",  callback_data="main_menu")],
    ])


def kb_back_to_faq() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Вернуться назад", callback_data="faq_menu")],
    ])


# ══════════════════════════════════════════════
#  Тексты для разделов
# ══════════════════════════════════════════════

TEXT_MAIN = (
    "👋 Привет\! Я — *Помощник студента*\.\n\n"
    "Выбери, что тебя интересует:"
)

# URL-разделы: callback_data → (заголовок сообщения, текст кнопки, url)
URL_SECTIONS: dict[str, tuple[str, str, str]] = {
    "sec_spravka": (
        "📋 *Заказать справку*\n\nНажми кнопку ниже, чтобы перейти на страницу заказа справки:",
        "📋 Открыть страницу заказа",
        "https://max.ru/sibadilk_bot",
    ),
    "sec_rasp": (
        "📅 *Расписание*\n\nНажми кнопку ниже, чтобы открыть расписание:",
        "📅 Открыть расписание",
        "https://umu.sibadi.org/webapp/#/Rasp/List",
    ),
    "sec_ved": (
        "📊 *Ведомости*\n\nНажми кнопку ниже, чтобы открыть ведомости:",
        "📊 Открыть ведомости",
        "https://umu.sibadi.org/Ved/",
    ),
    "sec_news": (
        "📰 *Новости*\n\nНажми кнопку ниже, чтобы перейти на страницу новостей:",
        "📰 Открыть новости",
        "https://sibadi.org/news/",
    ),
}

TEXT_FAQ_MENU = (
    "❓ *FAQ — Часто задаваемые вопросы*\n\n"
    "Выбери раздел, который тебя интересует:"
)

TEXT_FAQ_STUDY = """\
📚 *Учёба и экзамены*

*1\. Как подготовиться к экзамену за короткое время?*
Сконцентрируйся на ключевых темах, используй конспекты и прошлые билеты, делай краткие шпаргалки \(для себя, не на экзамен\)\. Повторяй активно — пересказывай материал\.

*2\. Что делать, если не понимаешь предмет?*
Обратись к преподавателю, одногруппникам или посмотри объяснения онлайн\. Иногда другой формат подачи сильно помогает\.

*3\. Как не завалить сессию?*
Не откладывай всё на последний момент, распределяй нагрузку и начинай готовиться заранее хотя бы по чуть\-чуть\.

*4\. Можно ли пересдать экзамен?*
Да, в большинстве вузов есть пересдачи, но их количество ограничено\."""

TEXT_FAQ_STRESS = """\
🧠 *Стресс и мотивация*

*1\. Что делать, если нет мотивации учиться?*
Разбей задачи на маленькие шаги и начни с самого простого\. Часто мотивация появляется в процессе\.

*2\. Как справляться со стрессом?*
Делай перерывы, занимайся спортом, высыпайся и не забывай про общение\."""

TEXT_FAQ_PROCESS = """\
🏫 *Учебный процесс*

*1\. Обязательно ли ходить на пары?*
Зависит от вуза и преподавателя, но регулярное посещение сильно облегчает сдачу экзаменов\.

*2\. Что делать, если пропустил занятия?*
Попроси конспекты у одногруппников и уточни задания у преподавателя\."""


# ══════════════════════════════════════════════
#  Хэндлеры
# ══════════════════════════════════════════════

@dp.message(CommandStart())
async def cmd_start(message: types.Message) -> None:
    """Первое сообщение после /start — оно же будет редактироваться дальше."""
    await message.answer(
        TEXT_MAIN,
        reply_markup=kb_main_menu(),
        parse_mode="MarkdownV2",
    )


@dp.callback_query(F.data == "main_menu")
async def cb_main_menu(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        TEXT_MAIN,
        reply_markup=kb_main_menu(),
        parse_mode="MarkdownV2",
    )
    await callback.answer()


@dp.callback_query(F.data.in_(URL_SECTIONS.keys()))
async def cb_url_section(callback: CallbackQuery) -> None:
    text, btn_label, url = URL_SECTIONS[callback.data]
    await callback.message.edit_text(
        text,
        reply_markup=kb_url_section(btn_label, url),
        parse_mode="MarkdownV2",
    )
    await callback.answer()


@dp.callback_query(F.data == "faq_menu")
async def cb_faq_menu(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        TEXT_FAQ_MENU,
        reply_markup=kb_faq_menu(),
        parse_mode="MarkdownV2",
    )
    await callback.answer()


@dp.callback_query(F.data == "faq_study")
async def cb_faq_study(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        TEXT_FAQ_STUDY,
        reply_markup=kb_back_to_faq(),
        parse_mode="MarkdownV2",
    )
    await callback.answer()


@dp.callback_query(F.data == "faq_stress")
async def cb_faq_stress(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        TEXT_FAQ_STRESS,
        reply_markup=kb_back_to_faq(),
        parse_mode="MarkdownV2",
    )
    await callback.answer()


@dp.callback_query(F.data == "faq_process")
async def cb_faq_process(callback: CallbackQuery) -> None:
    await callback.message.edit_text(
        TEXT_FAQ_PROCESS,
        reply_markup=kb_back_to_faq(),
        parse_mode="MarkdownV2",
    )
    await callback.answer()


# ══════════════════════════════════════════════
#  Запуск
# ══════════════════════════════════════════════

async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    await bot.delete_webhook()
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
