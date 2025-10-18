import telebot
from datetime import datetime
import time
import threading

TOKEN = "8061295870:AAHAiR0KIusERplbmyThdkBt8hkyTkqH3n0"
bot = telebot.TeleBot(TOKEN)

# Стикеры для разных функций (замените на реальные ID)
STICKERS = {
    "welcome": "CAACAgIAAxkBAAIF5GjzZfzr8IN23EFG0xDzAfir5R11AAIMTAACIUp4S5nmmmX0nruBNgQ",
    "new_member": "CAACAgIAAxkBAAIF5mjzZisy4DYr2fIphnainD0qpf_AAAJITwACTR14SznDquo2aPkKNgQК", 
    "poll": "CAACAgIAAxkBAAIF4mjzZct63xM1lbJzCNnkRPuUqFoxAAKLTgACVwR5S7ff2U9RXrdBNgQ",
    "added": "CAACAgIAAxkBAAIF4GjzYCJgiRWVIjxDZURqn5MJL9bYAAKYSwACviR4S-BWia3TmCVQNgQ"
}

# Для хранения ID закрепленных опросов
pinned_polls = {}

# Функция отправки стикера
def send_sticker(chat_id, sticker_type):
    try:
        if sticker_type in STICKERS and STICKERS[sticker_type].startswith("CAAC"):
            bot.send_sticker(chat_id, STICKERS[sticker_type])
    except:
        pass

# Команда /poll - создает опрос про гуляние и закрепляет его
@bot.message_handler(commands=['poll'])
def create_poll(message):
    if message.chat.type not in ['group', 'supergroup']:
        bot.reply_to(message, "Эту команду можно использовать только в группах")
        return
    
    try:
        # Создаем опрос
        poll_message = bot.send_poll(
            chat_id=message.chat.id,
            question="Мы будем гулять в выходные? Если да, то когда?",
            options=["Воскресенье", "Суббота", "Я не смогу", "Не знаю"],
            is_anonymous=False,
            allows_multiple_answers=False
        )
        
        # Закрепляем опрос
        bot.pin_chat_message(
            chat_id=message.chat.id,
            message_id=poll_message.message_id,
            disable_notification=True
        )
        
        # Сохраняем ID закрепленного опроса
        pinned_polls[message.chat.id] = poll_message.message_id
        
        send_sticker(message.chat.id, "poll")
        
    except Exception as e:
        bot.reply_to(message, f"Ошибка при создании опроса: {e}")

# Функция для автоматического опроса по пятницам
def friday_poll():
    while True:
        now = datetime.now()
        # Если пятница и время между 9:00 и 10:00
        if now.weekday() == 4 and 9 <= now.hour < 10:
            # Здесь нужно будет добавить логику для всех чатов где есть бот
            # Пока просто заглушка
            pass
        
        time.sleep(3600)  # Проверяем каждый час

# Приветствие новеньких участников
@bot.message_handler(content_types=['new_chat_members'])
def welcome_new_member(message):
    for new_member in message.new_chat_members:
        # Если добавили самого бота
        if new_member.id == bot.get_me().id:
            bot.send_message(
                message.chat.id,
                "Здравствуйте, меня зовут Рене. Я надеюсь, что мы с вами найдём общий язык"
            )
            send_sticker(message.chat.id, "added")
            # Инициализируем базу для этого чата
            if message.chat.id not in group_members:
                group_members[message.chat.id] = set()
            break
        else:
            # Если добавили обычного пользователя
            welcome_new_user(message, new_member)

# База для хранения участников групп
group_members = {}

# Функция приветствия нового пользователя
def welcome_new_user(message, new_member):
    try:
        # Получаем всех участников группы
        administrators = bot.get_chat_administrators(message.chat.id)
        
        # Собираем упоминания всех участников
        mentions = []
        for admin in administrators:
            user = admin.user
            if not user.is_bot and user.id != new_member.id:
                mention = f"@{user.username}" if user.username else f"[{user.first_name}](tg://user?id={user.id})"
                mentions.append(mention)
        
        # Объединяем упоминания
        all_mentions = " ".join(mentions)
        
        # Отправляем приветствие
        welcome_text = (
            f"Приветствую вас в группе @{new_member.username if new_member.username else new_member.first_name}. "
            f"Поздоровайтесь с нью {all_mentions}"
        )
        
        bot.send_message(
            chat_id=message.chat.id,
            text=welcome_text,
            parse_mode='Markdown'
        )
        
        send_sticker(message.chat.id, "new_member")
        
        # Обновляем базу участников
        if message.chat.id not in group_members:
            group_members[message.chat.id] = set()
        group_members[message.chat.id].add(new_member.id)
        
    except Exception as e:
        # Упрощенное приветствие если не удалось получить участников
        simple_welcome = (
            f"Приветствую вас в группе @{new_member.username if new_member.username else new_member.first_name}. "
            f"Поздоровайтесь с нью"
        )
        bot.send_message(message.chat.id, simple_welcome)
        send_sticker(message.chat.id, "new_member")

# Команда для открепления опроса
@bot.message_handler(commands=['unpin_poll'])
def unpin_poll(message):
    if message.chat.type not in ['group', 'supergroup']:
        return
    
    try:
        if message.chat.id in pinned_polls:
            bot.unpin_chat_message(
                chat_id=message.chat.id,
                message_id=pinned_polls[message.chat.id]
            )
            del pinned_polls[message.chat.id]
            bot.reply_to(message, "Опрос откреплен")
        else:
            bot.reply_to(message, "В этом чате нет закрепленного опроса")
    except Exception as e:
        bot.reply_to(message, f"Ошибка при откреплении: {e}")

# Команда для обновления списка участников
@bot.message_handler(commands=['update_members'])
def update_members(message):
    if message.chat.type not in ['group', 'supergroup']:
        return
    
    try:
        administrators = bot.get_chat_administrators(message.chat.id)
        group_members[message.chat.id] = set()
        
        for admin in administrators:
            user = admin.user
            if not user.is_bot:
                group_members[message.chat.id].add(user.id)
        
        bot.reply_to(message, f"Список участников обновлен: {len(group_members[message.chat.id])} человек")
        
    except Exception as e:
        bot.reply_to(message, f"Ошибка обновления: {e}")

# Команда для тестирования приветствия
@bot.message_handler(commands=['test_welcome'])
def test_welcome(message):
    if message.chat.type not in ['group', 'supergroup']:
        bot.reply_to(message, "Только для групп")
        return
    
    class TestUser:
        def init(self):
            self.id = 123456789
            self.first_name = "ТестовыйПользователь"
            self.username = "testuser"
            self.is_bot = False
    
    test_user = TestUser()
    welcome_new_user(message, test_user)

# Запуск фоновых задач
def start_background_tasks():
    poll_thread = threading.Thread(target=friday_poll, daemon=True)
    poll_thread.start()

# Запуск бота
if __name__ == "__main__":
    print("Бот Рене запущен")
    start_background_tasks()
    bot.infinity_polling()