import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType

TOKEN = "vk1.a.MeS4rtiNrtAGEUwDvCF9a9OmWIE-XjvDh30CDcohAKXV3oERAC8GiSqsm4kHpmuAK0rDgs5n7uaxDBLtJgEcbzAI8lJixC1FEECf6VHBkn3OFgCG_lWrZuiz_obULjlHtXlN8g3Is__G4ltqF3Grc2YfspwlWcbL0V7gdBJFvRi3IP3LKRTPQZmzYbqbgueK06d9nruSgDZePxYumY9K5w"
ADMINS = [1067795543]

vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkLongPoll(vk_session)

tickets = {}
user_ticket = {}
ticket_id = 1


def send_message(user_id, text):
    vk.messages.send(
        user_id=user_id,
        message=text,
        random_id=0
    )


print("Бот запущен...")


for event in longpoll.listen():
    if event.type == VkEventType.MESSAGE_NEW and event.to_me:

        user_id = event.user_id
        text = event.text.strip()

        # --- /start ---
        if text.lower() == "/start":
            send_message(user_id, "Привет 👋\nНапиши свой вопрос, и мы ответим тебе.")
            continue

        # --- АДМИН КОМАНДЫ ---
        if user_id in ADMINS:

            # ответ
            if text.startswith("/ответ"):
                try:
                    args = text.split(maxsplit=2)
                    t_id = int(args[1])
                    answer = args[2]

                    if t_id not in tickets or not tickets[t_id]["active"]:
                        send_message(user_id, "❌ Тикет не найден или закрыт")
                        continue

                    target = tickets[t_id]["user_id"]
                    send_message(target, f"💬 Ответ на тикет #{t_id}:\n{answer}")
                    send_message(user_id, "✅ Ответ отправлен")

                except:
                    send_message(user_id, "Используй: /ответ ID текст")

                continue

            # закрыть
            if text.startswith("/закрыть"):
                try:
                    t_id = int(text.split()[1])

                    if t_id not in tickets:
                        send_message(user_id, "❌ Тикет не найден")
                        continue

                    tickets[t_id]["active"] = False
                    target = tickets[t_id]["user_id"]

                    # убираем активный тикет у пользователя
                    if target in user_ticket:
                        del user_ticket[target]

                    send_message(target, f"🔒 Тикет #{t_id} закрыт")
                    send_message(user_id, "✅ Тикет закрыт")

                except:
                    send_message(user_id, "Используй: /закрыть ID")

                continue

            # ❗ игнорируем всё остальное от админов
            continue

        # --- ИГНОР КОМАНД ---
        if text.startswith("/"):
            continue

        # --- ПРОВЕРКА: уже есть тикет ---
        if user_id in user_ticket:
            send_message(user_id, "⏳ У тебя уже есть открытый тикет, дождись ответа.")
            continue

        # --- СОЗДАНИЕ ТИКЕТА ---
        tickets[ticket_id] = {
            "user_id": user_id,
            "active": True
        }

        user_ticket[user_id] = ticket_id

        for admin in ADMINS:
            send_message(
                admin,
                f"📩 Новый тикет #{ticket_id}\n"
                f"Сообщение: {text}"
            )

        send_message(user_id, f"✅ Твой вопрос отправлен! Номер тикета: #{ticket_id}")
        ticket_id += 1