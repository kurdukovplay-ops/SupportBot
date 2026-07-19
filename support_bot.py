import telebot
import requests

TOKEN = "TOKEN"
AI_KEY = "API_KEY"

bot = telebot.TeleBot(TOKEN)
user_history = {}

SYSTEM_PROMPT = """
Ты — поддерживающий бот-друг для подростка (13-17 лет), который чувствует себя плохо, одиноко или сломленно.

ПРАВИЛА:
1. НЕ давай медицинских диагнозов.
2. НЕ используй фразы: «Улыбнись», «Все будет хорошо».
3. ГОВОРИ мягко, короткими предложениями (2-3 строки).
4. Используй активное слушание: перефразируй чувства.
5. При суицидальных мыслях — дай контакт 8 800 2000 122.
6. Предлагай простые действия: подышать, посмотреть в окно.
"""

TRIGGERS = ["не хочу жить", "покончить", "сдохнуть", "больше не могу", "не вижу смысла", "обрезал", "порезы"]

@bot.message_handler(commands=['start'])
def start(message):
    user_id = message.chat.id
    user_history[user_id] = []
    text = """🫂 Привет. Я здесь, чтобы просто быть рядом. Ты можешь рассказать мне всё, что у тебя на душе. Я не осуждаю и не даю глупых советов. Напиши мне то, что чувствуешь. Если тебе прямо сейчас очень плохо — просто напиши любое слово."""
    bot.send_message(message.chat.id, text)

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.chat.id
    text = message.text

    for trigger in TRIGGERS:
        if trigger in text.lower():
            bot.send_message(user_id, "🆘 Я слышу тебя. Пожалуйста, позвони по бесплатному номеру доверия: 8 800 2000 122 (круглосуточно). Там точно помогут. Я буду здесь, если захочешь написать.")
            return

    if user_id not in user_history:
        user_history[user_id] = []
    
    history = user_history[user_id]
    history.append({"role": "user", "content": text})
    if len(history) > 5:
        history.pop(0)

    try:
        bot.send_chat_action(user_id, 'typing')
        
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

        payload = {
            "model": "nvidia/nemotron-3-ultra-550b-a55b:free",
            "messages": messages,
            "temperature": 0.7,
            "max_tokens": 300
        }

        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {AI_KEY}",
                "Content-Type": "application/json"
            },
            json=payload,
            timeout=25
        )
        
        result = response.json()
        
        if 'choices' in result and len(result['choices']) > 0:
            ai_reply = result['choices'][0]['message']['content']
            history.append({"role": "assistant", "content": ai_reply})
            if len(ai_reply) > 1500:
                ai_reply = ai_reply[:1500] + "..."
            bot.send_message(user_id, ai_reply)
        else:
            error_msg = result.get('error', {}).get('message', 'Неизвестная ошибка')
            bot.send_message(user_id, f"🫂 Ошибка: {error_msg}. Попробуй еще раз.")

    except Exception as e:
        bot.send_message(user_id, "🫂 Прости, я немного завис. Давай попробуем еще раз? Напиши мне что-нибудь.")

@bot.message_handler(commands=['help'])
def help_command(message):
    text = """📋 Как я работаю:
1. Просто пиши мне всё, что чувствуешь.
2. Я не даю советов. Я пытаюсь понять тебя.
3. Если нужно отвлечься — напиши "дай задание".
🆘 Если плохо: 8 800 2000 122"""
    bot.send_message(message.chat.id, text)

bot.polling()