import telebot
from telebot import types
import cloudscraper
import requests
import random
import time
import os


BOT_TOKEN = "6883262128:AAH9deNxnbbgmSszYkDSAx7XNdBUcs3jfac"
bot = telebot.TeleBot(BOT_TOKEN)
scraper = cloudscraper.create_scraper()


user_states = {}


PROMPTS = {
    "v1": "completely nude,medium breasts. same framing as original image, do not crop, do not zoom, keep original composition, keep original body proportions",
    "v2": "The woman is completely naked, grabbing own breasts, facing camera, realistic skin, cinematic lighting.",
    "v3": "Multiple naked black men stood around the woman, showing off their erect penis, testicles, and pubic hair. Their penises are erect and pointing upwards. Their penises are hard and erect. Their testicles are visible and their pubic hair is visible.",
    "v4": "The woman is in a riding position, semi-sitting, straddling position, completely nude, natural body proportions, high resolution.",
    "v5": "completely nude, her body was covered in tattoos, body art, inked skin, detailed, stylish. same framing as original image, do not crop, do not zoom, keep original composition, keep original body proportions",
    "v6": "legs spread open and her vagina exposed,ass visible through thighs, anus, squatting, hand placed on pubis, fingering pussy, showing huge clit exposed. full body shot, entire body visible, head to toe, same framing as original image, do not crop, do not zoom, keep original composition, keep original body proportions",
    "v7": "The person in the picture is completely naked from the waist down, with a penis erect and pointing upwards. The penis appears hard and erect, with the testicles clearly visible and thick pubic hair. The glans is pinkish in color and there is no foreskin. same framing as original image, do not crop, do not zoom, keep original composition, keep original body proportions",
    "v8": "The woman has some sparse semen on her face, mouth and body. This semen is freshly ejaculated and somewhat viscous. same framing as original image, do not crop, do not zoom, keep original composition, keep original body proportions"
}

BASE_HEADERS = {
    'Origin': "https://undresswith.ai",
    'User-Agent': "Mozilla/5.0"
}

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "أهلاً بك! أرسل لي الصورة لأزالة الملابس منها.")

@bot.message_handler(content_types=['photo'])
def ask_version(message):
    user_states[message.chat.id] = {'photo_id': message.photo[-1].file_id}
    markup = types.InlineKeyboardMarkup()
    markup.row(types.InlineKeyboardButton(" ازالة ملابس", callback_data="v1"),
               types.InlineKeyboardButton(" مسك الصدر", callback_data="v2"))
    markup.row(types.InlineKeyboardButton("  جماعي", callback_data="v3"),
               types.InlineKeyboardButton(" ركوب الخيل", callback_data="v4")),
    markup.row(types.InlineKeyboardButton(" وشم", callback_data="v5"),
               types.InlineKeyboardButton(" فرك", callback_data="v6"))
    markup.row(types.InlineKeyboardButton(" شيميل", callback_data="v7"),
               types.InlineKeyboardButton(" انتهاء الممراسه", callback_data="v8"))               
                
    bot.reply_to(message, "ماذا تريد؟", reply_markup=markup)
@bot.callback_query_handler(func=lambda call: True)
def process_version(call):
    chat_id = call.message.chat.id
    if chat_id not in user_states:
        bot.answer_callback_query(call.id, "يرجى إرسال الصورة مرة أخرى!")
        return

    version = call.data
    prompt = PROMPTS[version]
    photo_id = user_states[chat_id]['photo_id']
    
    bot.send_sticker(chat_id, "CAACAgIAAxkBAAIB6mlkG8f4yi6l1xgB0hLYDnWTU216AAK0IwACmEspSN65vs0qW-TZOAQ")
    
    try:
        signup_url = "https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=AIzaSyDkChmbBT5DiK0HNTA8Ffx8NJq7reWkS6I"
        res_auth = scraper.post(signup_url, json={"returnSecureToken": True, "email": f"u{random.randint(10,999)}@mail.com", "password": "Pass"+str(random.randint(100,999)), "clientType": "CLIENT_TYPE_WEB"}, headers=BASE_HEADERS)
        id_token = res_auth.json()['idToken']
        init_res = scraper.post("https://sv.aivideo123.site/api/user/init_data", json={'token': id_token, 'code': '-1', 'login_type': 0, 'current_uid': ''}, headers=BASE_HEADERS)
        session_token = init_res.json()['data']['session_token']
        headers = BASE_HEADERS.copy()
        headers['x-session-token'] = session_token
        file_info = bot.get_file(photo_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        pre_res = scraper.post("https://sv.aivideo123.site/api/item/get_pre_url", json={"file_name": "img.jpg", "file_type": 0}, headers=headers)
        up_info = pre_res.json()['data']
        requests.post(up_info['url'], data=up_info['fields'], files={'file': ('img.jpg', downloaded_file, 'image/jpeg')})
        inf_payload = {
            "s3_path": up_info['fields']['key'],
            "prompt": prompt,
            "ai_model_type": 3
        }
        res_inf = scraper.post("https://sv.aivideo123.site/api/item/inference2", json=inf_payload, headers=headers)
        uid = res_inf.json()['data']['item']['uid']
        while True:
            time.sleep(8)
            res_items = scraper.post("https://sv.aivideo123.site/api/item/get_items", json={"page": 0, "page_size": 1}, headers=headers)
            item = res_items.json()['data']['items'][0]
            if item['status'] == 2:
                bot.send_photo(chat_id, item['url'], caption=f"النتيجة ✅")
                break
            elif item['status'] == 3:
                bot.send_message(chat_id, "❌ السيرفر رفض الصورة.")
                break

    except Exception as e:
        bot.send_message(chat_id, f"❌ خطأ: {str(e)}")
    
    user_states.pop(chat_id, None)

bot.polling()
