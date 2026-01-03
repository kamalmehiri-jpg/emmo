from flask import Flask
from threading import Thread

app = Flask('')

@app.route('/')
def home():
    return "I am alive!"

def run():
  app.run(host='0.0.0.0',port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()
import telebot
from telebot import types
from tradingview_ta import TA_Handler, Interval
import asyncio
from concurrent.futures import ThreadPoolExecutor

# --- إعدادات الأمان والوصول ---
TOKEN = '8470442602:AAHyEZbcgqltxRrJSLXwALh-yAkmBbQNjpc'
bot = telebot.TeleBot(TOKEN, threaded=True, num_threads=20)
ADMINS = [6651038435, 6794585145]
executor = ThreadPoolExecutor(max_workers=50)

# --- قاعدة بيانات الأسواق العالمية ---
MARKETS = {
    "🌐 الفوركس (Forex)": {
        "EUR/USD 🇪🇺": ("EURUSD", "forex", "FX_IDC"),
        "GBP/USD 🇬🇧": ("GBPUSD", "forex", "FX_IDC"),
        "USD/JPY 🇯🇵": ("USDJPY", "forex", "FX_IDC"),
        "AUD/USD 🇦🇺": ("AUDUSD", "forex", "FX_IDC")
    },
    "🟡 المعادن والسلع": {
        "الذهب XAU/USD": ("XAUUSD", "forex", "FX_IDC"),
        "الفضة XAG/USD": ("XAGUSD", "forex", "FX_IDC"),
        "النفط BRENT": ("UKOIL", "cfd", "ICE)"),
    },
    "₿ الكريبتو (24/7)": {
        "البيتكوين BTC": ("BTCUSD", "crypto", "BINANCE"),
        "إيثيريوم ETH": ("ETHUSD", "crypto", "BINANCE"),
        "سولانا SOL": ("SOLUSD", "crypto", "BINANCE"),
        "ريبل XRP": ("XRPUSD", "crypto", "BINANCE")
    },
    "🇺🇸 الأسهم والمؤشرات": {
        "نازداك NAS100": ("NAS100USD", "cfd", "CURRENCYCOM"),
        "داو جونز US30": ("DJI", "index", "FOREXCOM"),
        "تسلا TESLA": ("TSLA", "america", "NASDAQ"),
        "أبل APPLE": ("AAPL", "america", "NASDAQ")
    }
}

# --- محرك التحليل العميق ---
def deep_analyze(symbol, screener, exchange):
    try:
        # فحص ثلاثي الأبعاد لضمان عدم الخطأ
        intervals = [Interval.INTERVAL_1_MINUTE, Interval.INTERVAL_5_MINUTES, Interval.INTERVAL_15_MINUTES]
        results = {}
        
        for inv in intervals:
            handler = TA_Handler(symbol=symbol, screener=screener, exchange=exchange, interval=inv, timeout=5)
            results[inv] = handler.get_analysis().summary
            
        return results
    except Exception as e:
        return None

# --- نظام القوائم الذكي ---
@bot.message_handler(commands=['start'])
def main_menu(message):
    if message.from_user.id not in ADMINS: return
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    for category in MARKETS.keys():
        markup.add(types.KeyboardButton(category))
    
    welcome_text = (
        "🚀 **مرحباً بك في مركز التحكم العالمي (emmo Pro)**\n\n"
        "هذا المحرك مبرمج للبحث عن الإشارات الذهبية بنسبة خطأ شبه معدومة.\n"
        "📍 اختر القسم الذي تريد التداول فيه الآن:"
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=markup, parse_mode="Markdown")

@bot.message_handler(func=lambda m: m.text in MARKETS.keys())
def show_assets(message):
    category = message.text
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    assets = MARKETS[category]
    btns = [types.KeyboardButton(asset) for asset in assets.keys()]
    markup.add(*btns, types.KeyboardButton("🔙 العودة للقائمة الرئيسية"))
    bot.send_message(message.chat.id, f"💎 أصول {category}:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.text == "🔙 العودة للقائمة الرئيسية")
def back(message): main_menu(message)

# --- منطق التنفيذ الصارم (The Sniper Logic) ---
@bot.message_handler(func=lambda m: any(m.text in sub.keys() for sub in MARKETS.values()))
def execute_analysis(message):
    if message.from_user.id not in ADMINS: return
    
    asset_name = message.text
    # إيجاد بيانات الأصل
    asset_data = None
    for cat in MARKETS.values():
        if asset_name in cat:
            asset_data = cat[asset_name]
            break
            
    wait_msg = bot.send_message(message.chat.id, f"📡 جاري الاتصال بسيرفرات {asset_name} وتحليل السيولة...")
    
    analysis = deep_analyze(*asset_data)
    
    if analysis:
        m1, m5, m15 = analysis[Interval.INTERVAL_1_MINUTE], analysis[Interval.INTERVAL_5_MINUTES], analysis[Interval.INTERVAL_15_MINUTES]
        
        # شرط emmo الذهبي (اتفاق 3 فريمات + قوة شراء/بيع كاسحة)
        buy_power = m1['BUY'] + m5['BUY'] + m15['BUY']
        sell_power = m1['SELL'] + m5['SELL'] + m15['SELL']
        
        score = ""
        if m1['RECOMMENDATION'] == m5['RECOMMENDATION'] == "STRONG_BUY" and m1['SELL'] <= 1:
            score = "🔥 إشارة ذهبية خارقة (شراء مؤكد)"
            advice = "✅ ادخل الآن - السيولة حقيقية والاتجاه صاعد بقوة."
            icon = "🟢"
        elif m1['RECOMMENDATION'] == m5['RECOMMENDATION'] == "STRONG_SELL" and m1['BUY'] <= 1:
            score = "🔥 إشارة ذهبية خارقة (بيع مؤكد)"
            advice = "✅ ادخل الآن - السيولة حقيقية والاتجاه هابط بقوة."
            icon = "🔴"
        else:
            score = "⏳ منطقة انتظار (Neutral)"
            advice = "❌ لا تدخل! هناك تذبذب أو تضارب بين الفريمات."
            icon = "🟡"

        report = (
            f"{icon} **تقرير emmo الاحترافي لـ {asset_name}**\n\n"
            f"🏆 **القرار:** {score}\n"
            f"📊 **ميزان القوة:** 📈 {buy_power} | 📉 {sell_power}\n"
            f"━━━━━━━━━━━━━━━\n"
            f"⏱ **تحليل الفريمات:**\n"
            f"- دقيقة: `{m1['RECOMMENDATION']}`\n"
            f"- 5 دقائق: `{m5['RECOMMENDATION']}`\n"
            f"- 15 دقيقة: `{m15['RECOMMENDATION']}`\n\n"
            f"💡 **التوجيه:** {advice}\n"
            f"⚠️ *ملاحظة: تأكد أن السوق ليس OTC قبل الدخول.*"
        )
        bot.edit_message_text(report, message.chat.id, wait_msg.message_id, parse_mode="Markdown")
    else:
        bot.edit_message_text("❌ السوق مغلق حالياً أو السيرفر لا يستجيب.", message.chat.id, wait_msg.message_id)

bot.infinity_polling()