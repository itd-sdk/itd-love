from asyncio import run, CancelledError
from os import getenv

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from sqlalchemy.orm.session import Session
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from logger import get_logger
from db import create_db, DBMiddleware
from parser import parse_form
from cdn import save
from itd_post import init_client, post
import crud

l = get_logger()
load_dotenv()

ITD_TOKEN = getenv('ITD_TOKEN')
if ITD_TOKEN is None:
    l.critical('no itd token')
    quit()
init_client(ITD_TOKEN)

TOKEN = getenv('TOKEN')
if TOKEN is None:
    l.critical('no token')
    quit()

ADMIN_ID = getenv('ADMIN_ID', 0)
if ADMIN_ID == 0:
    l.critical('no admin id')
    quit()


bot = Bot(TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
l.info('bot init')

create_db()

dp.message.middleware(DBMiddleware())
dp.callback_query.middleware(DBMiddleware())


@dp.message(Command('start'))
async def start(message: Message):
    l.info('command /start')
    await message.answer(
'''
Привет. Это бот для анкет в ИТД. Скидывай информацию, а после проверки бота и одобрения заявки отслеживай комментарии под своей анкетой в аккаунте @loving. Если кто-то понравится — пиши ему, копируя ник или просто попросив юзернейм.

Одобрение или отклонение анкеты придёт тебе в сообщении в течение 24 часов.

Пожалуйста, указывай реальную информацию :)

Желаем найти свою любовь 🦎💚

Формат анкеты (просто отправь в чат):
1. Имя
2. Возраст
3. О себе
4. Город (необязательно)
И не забудь добавить свое фото (только одно)!

''')


@dp.message()
async def form(message: Message, db: Session):
    l.info('text form')
    assert message.from_user

    if not message.photo:
        await message.answer('❌ Добавь свое фото!')
        return

    if not message.caption:
        await message.answer('❌ Добавь подпись к фото с анкетой!')
        return

    parsed = parse_form(message.caption)
    if parsed is None:
        await message.answer('❌ Ошибка парсинга формы. Проверь, что твоя анкета соответствует шаблону.')
        return

    if crud.check_forms(db, message.from_user.id):
        await message.answer('❌ С этого аккаунта анкета уже была создана. Переотправить анкету можно только после отказа.')
        return

    photo_data = await bot.download(message.photo[-1])
    assert photo_data
    photo = save(photo_data)
    form = crud.create_form(db, message.from_user.id, *parsed, photo)

    await bot.send_photo(ADMIN_ID, message.photo[-1].file_id,
caption=f'''
<b>Новая анкета!</b>

<b>Имя:</b> {parsed[0]}
<b>Возраст:</b> {parsed[1]}
<b>О себе:</b> {parsed[2]}
<b>Город:</b> {parsed[3] or '-'}
''', reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
    InlineKeyboardButton(text='❌', callback_data=f'reject_{form.id}', style='danger'),
    InlineKeyboardButton(text='✅', callback_data=f'approve_{form.id}', style='success')
]]))
    await message.answer('✅ Ваша анкета отправлена на проверку.')


@dp.callback_query(F.data.regexp(r'^reject_\d+$'))
async def reject(callback: CallbackQuery, db: Session):
    assert callback.data
    assert callback.message
    id = int(callback.data.split('_')[1])
    l.info('callback reject %s', id)

    crud.reject_form(db, id)
    await callback.message.answer('✅ Форма отклонена!')
    await callback.answer()

@dp.callback_query(F.data.regexp(r'^approve_\d+$'))
async def approve(callback: CallbackQuery, db: Session):
    assert callback.data
    assert callback.message
    id = int(callback.data.split('_')[1])
    l.info('callback approve %s', id)

    crud.approve_form(db, id)
    form = crud.fetch_form(db, id)
    url = post(form.name, form.age, form.bio, form.town, form.photo)

    await callback.message.answer(f'✅ Форма одобрена!\n<b>Ссылка:</b> {url}')
    await callback.answer()


async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        run(main())
    except (KeyboardInterrupt, CancelledError):
        l.info('bot stop (cancelled by user)')