import os
from datetime import datetime

import telebot
from telebot import types

TOKEN = os.getenv('TELEGRAM_TOKEN', 'YOUR_TELEGRAM_TOKEN_HERE')
bot = telebot.TeleBot(TOKEN)

SCHEDULE = {
    'Понедельник': [
        '09:00 — Математика',
        '10:30 — Физика',
        '12:00 — Английский язык',
    ],
    'Вторник': [
        '09:00 — Литература',
        '10:30 — Информатика',
        '12:00 — Биология',
    ],
    'Среда': [
        '09:00 — История',
        '10:30 — Химия',
        '12:00 — Русский язык',
    ],
    'Четверг': [
        '09:00 — География',
        '10:30 — Музыка',
        '12:00 — Физкультура',
    ],
    'Пятница': [
        '09:00 — Математика',
        '10:30 — Экономика',
        '12:00 — Технологии',
    ],
}

MOTIVATIONS = [
    'Учись с удовольствием — знания легче усваиваются, когда они вызывают интерес.',
    'Каждый урок — это шаг к вашей цели. Делайте шаги уверенно!',
    'Небольшой прогресс сегодня — большая победа завтра.',
    'Учение — это приключение. Вы уже на правильном пути!',
]

MENU_TEXT = (
    'Привет! 👋\n'
    'Я учебный бот онлайн-школы. Нажмите кнопку ниже, чтобы получить расписание уроков, посмотреть полезный совет или сыграть в мини-игру.'
)


def build_main_keyboard() -> types.ReplyKeyboardMarkup:
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton('Получить расписание'))
    markup.add(types.KeyboardButton('Весь график занятий'))
    markup.add(types.KeyboardButton('Полезный совет'))
    markup.add(types.KeyboardButton('Мини-игра'))
    return markup


def get_day_name() -> str:
    weekday = datetime.now().weekday()
    names = ['Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница']
    return names[weekday] if weekday < len(names) else 'Выходной'


def format_schedule(schedule_data: dict) -> str:
    lines = []
    for day, lessons in schedule_data.items():
        lines.append(f'*{day}:*')
        for lesson in lessons:
            lines.append(f'  • {lesson}')
        lines.append('')
    return '\n'.join(lines).strip()


def get_today_schedule_text() -> str:
    day_name = get_day_name()
    if day_name == 'Выходной':
        return 'Сегодня выходной! Отдыхайте и готовьтесь к новым знаниям.'

    lessons = SCHEDULE.get(day_name, [])
    if not lessons:
        return f'На {day_name} ещё нет уроков в расписании.'

    return f'📅 *Расписание на {day_name}:*\n' + '\n'.join([f'• {lesson}' for lesson in lessons])


def get_all_schedule_text() -> str:
    return '📚 *Полное расписание школы:*\n' + format_schedule(SCHEDULE)


def get_motivation_text() -> str:
    from random import choice
    return '💡 ' + choice(MOTIVATIONS)


def build_game_keyboard() -> types.InlineKeyboardMarkup:
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton('✊ Камень', callback_data='game_rock'))
    keyboard.add(types.InlineKeyboardButton('✋ Бумага', callback_data='game_paper'))
    keyboard.add(types.InlineKeyboardButton('✌️ Ножницы', callback_data='game_scissors'))
    return keyboard


def play_rock_paper_scissors(user_choice: str) -> str:
    from random import choice

    options = {
        'rock': '✊ Камень',
        'paper': '✋ Бумага',
        'scissors': '✌️ Ножницы',
    }
    bot_choice = choice(list(options.keys()))

    if user_choice == bot_choice:
        result = 'Ничья! Попробуйте ещё раз.'
    elif (user_choice == 'rock' and bot_choice == 'scissors') or \
         (user_choice == 'paper' and bot_choice == 'rock') or \
         (user_choice == 'scissors' and bot_choice == 'paper'):
        result = 'Поздравляем, вы выиграли! 🎉'
    else:
        result = 'Увы, я выиграл. Попробуйте ещё раз!'

    return (
        f'Ваш выбор: {options[user_choice]}\n'
        f'Мой выбор: {options[bot_choice]}\n\n'
        f'{result}'
    )


@bot.message_handler(func=lambda message: message.text == 'Мини-игра')
def handle_game_start(message):
    bot.send_message(
        message.chat.id,
        'Давай сыграем в Камень, Ножницы, Бумага! Выберите ваш ход:',
        reply_markup=build_game_keyboard(),
    )


@bot.callback_query_handler(func=lambda call: call.data and call.data.startswith('game_'))
def handle_game_choice(call):
    user_move = call.data.replace('game_', '')
    result_text = play_rock_paper_scissors(user_move)
    bot.answer_callback_query(call.id)
    bot.send_message(
        call.message.chat.id,
        result_text,
        reply_markup=build_main_keyboard(),
    )


@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.send_message(
        message.chat.id,
        MENU_TEXT,
        reply_markup=build_main_keyboard(),
    )


@bot.message_handler(func=lambda message: message.text == 'Получить расписание')
def handle_today_schedule(message):
    bot.send_message(
        message.chat.id,
        get_today_schedule_text(),
        parse_mode='Markdown',
        reply_markup=build_main_keyboard(),
    )


@bot.message_handler(func=lambda message: message.text == 'Весь график занятий')
def handle_full_schedule(message):
    bot.send_message(
        message.chat.id,
        get_all_schedule_text(),
        parse_mode='Markdown',
        reply_markup=build_main_keyboard(),
    )


@bot.message_handler(func=lambda message: message.text == 'Полезный совет')
def handle_motivation(message):
    bot.send_message(
        message.chat.id,
        get_motivation_text(),
        reply_markup=build_main_keyboard(),
    )


@bot.message_handler(func=lambda message: True)
def handle_unknown(message):
    bot.send_message(
        message.chat.id,
        'Я вас понял! Нажмите одну из кнопок ниже, чтобы получить расписание или совет.',
        reply_markup=build_main_keyboard(),
    )


if __name__ == '__main__':
    print('Запуск бота...')
    bot.polling(non_stop=True)
