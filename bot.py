import asyncio

from aiogram import Bot, Dispatcher, Router
from aiogram.enums import ChatMemberStatus
from aiogram.types import Message

TOKEN = "8828726171:AAENg2nJ7_HhIEixpa6MXltAul62Dwn5HCU"

# ВСТАВЬ СВОИ message_thread_id
GENERAL_TOPIC_ID = 0   # Общий чат
ROLEPLAY_TOPIC_ID = 0  # Ролевая
NEWS_TOPIC_ID = 0      # Новости

# Белый список для новостей
WHITELIST = {
    123456789,
}

router = Router()


async def temp_warning(message: Message, text: str):
    warn = await message.answer(text)

    await asyncio.sleep(10)

    try:
        await warn.delete()
    except Exception:
        pass


@router.message()
async def forum_guard(message: Message, bot: Bot):
    # Игнорируем сообщения вне тем
    if not message.message_thread_id:
        return

    user_id = message.from_user.id
    topic_id = message.message_thread_id

    member = await bot.get_chat_member(
        message.chat.id,
        user_id
    )

    is_admin = member.status in (
        ChatMemberStatus.ADMINISTRATOR,
        ChatMemberStatus.CREATOR
    )

    # Админам разрешено всё
    if is_admin:
        return

    # Общий чат доступен всем
    if topic_id == GENERAL_TOPIC_ID:
        return

    # Новости только по белому списку
    if topic_id == NEWS_TOPIC_ID:
        if user_id in WHITELIST:
            return

        try:
            await message.delete()
        except Exception:
            pass

        await temp_warning(
            message,
            "📰 В новостной центр могут писать только уполномоченные участники."
        )
        return

    # Ролевая только для админов
    if topic_id == ROLEPLAY_TOPIC_ID:
        try:
            await message.delete()
        except Exception:
            pass

        await temp_warning(
            message,
            "🎭 Ролевая тема доступна только администрации."
        )
        return

    # Все остальные темы запрещены
    try:
        await message.delete()
    except Exception:
        pass

    await temp_warning(
        message,
        "❌ Писать здесь нельзя.\n\nИспользуйте тему «Общий чат»."
    )


async def main():
    bot = Bot(TOKEN)
    dp = Dispatcher()

    dp.include_router(router)

    print("Бот запущен")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())