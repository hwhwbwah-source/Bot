import telebot
import re
import time

TOKEN = "8950554171:AAHA-t-HFnxBik9NCp4vRaWBZ_Q0zCUkhwM"
ADMIN_ID = 7377776553  # твой ID

# ТОВАРЫ (цена в рублях)
products = {
    "1": {"price": 500, "file": "https://canva.link/h2qinjlvvqfhmqf"},
   
bot = telebot.TeleBot(TOKEN)

# Храним ожидающие платежи
pending_payments = {}

@bot.message_handler(commands=['start'])
def start(message):
    parts = message.text.split()
    product_key = parts[1] if len(parts) > 1 else None
    
    if product_key and product_key in products:
        p = products[product_key]
        pending_payments[message.chat.id] = {"product": product_key, "price": p["price"]}
        bot.send_message(message.chat.id,
            f"🛒 Товар: Шаблон {product_key}\n"
            f"💰 Цена: {p['price']} ₽\n"
            f"💳 Карта: 2202 2080 7756 6628\n\n"
            f"После оплаты товар придёт автоматически.",
            parse_mode='Markdown')
    else:
        bot.send_message(message.chat.id, "❌ Товар не найден. Используйте /start 1 или /start 2")

@bot.message_handler(commands=['check'])
def check(message):
    bot.send_message(message.chat.id, "🔍 Жду оплату... Если вы оплатили, товар придёт автоматически.")

# Этот метод будет вызываться через SMS-шлюз
@bot.message_handler(func=lambda m: True, content_types=['text'])
def handle_sms(message):
    # Проверяем, что сообщение пришло от админа (SMS-шлюз)
    if message.chat.id == ADMIN_ID:
        sms_text = message.text
        
        # Ищем сумму в SMS (например, 500 ₽)
        match = re.search(r'(\d+)\s*[₽]', sms_text)
        if match:
            amount = int(match.group(1))
            
            # Ищем клиента, который ждёт оплату на эту сумму
            for user_id, data in list(pending_payments.items()):
                if data["price"] == amount:
                    product_key = data["product"]
                    file_url = products[product_key]["file"]
                    
                    bot.send_message(user_id, f"✅ Оплата {amount} ₽ получена!\n📥 Ваш товар: {file_url}")
                    bot.send_message(ADMIN_ID, f"💰 Продажа! {amount} ₽ от {user_id}")
                    
                    del pending_payments[user_id]  # удаляем ожидание
                    return
        
        # Если сумма не найдена, но SMS пришло
        bot.send_message(ADMIN_ID, f"📨 Получено SMS: {sms_text}")

print("Бот запущен!")
bot.infinity_polling()
