# converter_bot.py
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Bot tokenini o'rnating (BotFather dan olingan)
BOT_TOKEN = "8325626228:AAG99-jOsV6qPYod5MB3IEGCQhDuDFk2_7A"

# Log qilish
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# /start komandasi
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = """
🔄 Konvertatsiya Botiga Xush Kelibsiz!

Mening vazifam - turli birliklarni bir-biriga aylantirish.

📝 **Qo'llanma:**
• Valyuta: `100 USD to UZS`
• Harorat: `25 C to F` 
• Uzunlik: `10 km to mile`
• Vazn: `5 kg to lb`

🔄 **Misol:**
`100 USD to UZS`
`25 C to F`
`10 km to mile`

Bot ishlayaptimi tekshirish uchun: /test
    """
    await update.message.reply_text(help_text)

# Test komandasi
async def test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✅ Bot ishlayapti! Konvertatsiya qilish uchun misollardan foydalaning.")

# Konvertatsiya funksiyalari
def convert_currency(amount, from_curr, to_curr):
    """Valyuta konvertatsiyasi"""
    rates = {
        'USD': {'UZS': 12500, 'EUR': 0.92, 'RUB': 92},
        'UZS': {'USD': 0.00008, 'EUR': 0.000073, 'RUB': 0.0074},
        'EUR': {'USD': 1.09, 'UZS': 13600, 'RUB': 100},
        'RUB': {'USD': 0.011, 'UZS': 135, 'EUR': 0.01}
    }
    
    if from_curr in rates and to_curr in rates[from_curr]:
        return amount * rates[from_curr][to_curr]
    return None

def convert_temperature(amount, from_unit, to_unit):
    """Harorat konvertatsiyasi"""
    if from_unit == 'C' and to_unit == 'F':
        return (amount * 9/5) + 32
    elif from_unit == 'F' and to_unit == 'C':
        return (amount - 32) * 5/9
    elif from_unit == 'C' and to_unit == 'K':
        return amount + 273.15
    elif from_unit == 'K' and to_unit == 'C':
        return amount - 273.15
    return None

def convert_length(amount, from_unit, to_unit):
    """Uzunlik konvertatsiyasi"""
    rates = {
        'km': {'mile': 0.621371, 'm': 1000, 'cm': 100000},
        'mile': {'km': 1.60934, 'm': 1609.34, 'cm': 160934},
        'm': {'km': 0.001, 'mile': 0.000621371, 'cm': 100},
        'cm': {'m': 0.01, 'km': 0.00001, 'mile': 0.00000621371}
    }
    
    if from_unit in rates and to_unit in rates[from_unit]:
        return amount * rates[from_unit][to_unit]
    return None

def convert_weight(amount, from_unit, to_unit):
    """Vazn konvertatsiyasi"""
    rates = {
        'kg': {'lb': 2.20462, 'g': 1000},
        'lb': {'kg': 0.453592, 'g': 453.592},
        'g': {'kg': 0.001, 'lb': 0.00220462}
    }
    
    if from_unit in rates and to_unit in rates[from_unit]:
        return amount * rates[from_unit][to_unit]
    return None

# Asosiy konvertatsiya funksiyasi
async def convert_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        text = update.message.text.strip()
        
        # Formatni tekshirish: "100 USD to UZS"
        parts = text.split()
        
        if len(parts) != 4 or parts[2].lower() != 'to':
            await update.message.reply_text(
                "❌ Noto'g'ri format!\n"
                "To'g'ri format: `100 USD to UZS`\n"
                "Yordam olish uchun: /start"
            )
            return
        
        amount = float(parts[0])
        from_unit = parts[1].upper()
        to_unit = parts[3].upper()
        
        result = None
        
        # Valyuta konvertatsiyasi
        if from_unit in ['USD', 'UZS', 'EUR', 'RUB'] and to_unit in ['USD', 'UZS', 'EUR', 'RUB']:
            result = convert_currency(amount, from_unit, to_unit)
            unit_type = "valyuta"
        
        # Harorat konvertatsiyasi
        elif from_unit in ['C', 'F', 'K'] and to_unit in ['C', 'F', 'K']:
            result = convert_temperature(amount, from_unit, to_unit)
            unit_type = "harorat"
        
        # Uzunlik konvertatsiyasi
        elif from_unit in ['KM', 'MILE', 'M', 'CM'] and to_unit in ['KM', 'MILE', 'M', 'CM']:
            from_unit = from_unit.lower()
            to_unit = to_unit.lower()
            result = convert_length(amount, from_unit, to_unit)
            unit_type = "uzunlik"
        
        # Vazn konvertatsiyasi
        elif from_unit in ['KG', 'LB', 'G'] and to_unit in ['KG', 'LB', 'G']:
            from_unit = from_unit.lower()
            to_unit = to_unit.lower()
            result = convert_weight(amount, from_unit, to_unit)
            unit_type = "vazn"
        
        else:
            await update.message.reply_text(
                "❌ Bu birliklar o'rtasida konvertatsiya qila olmayman.\n"
                "Qo'llab-quvvatlanadigan birliklar:\n"
                "• Valyuta: USD, UZS, EUR, RUB\n"
                "• Harorat: C, F, K\n"
                "• Uzunlik: km, mile, m, cm\n"
                "• Vazn: kg, lb, g"
            )
            return
        
        if result is not None:
            await update.message.reply_text(
                f"🔄 **Konvertatsiya natijasi:**\n"
                f"`{amount} {from_unit} = {result:.2f} {to_unit}`\n"
                f"📊 **Turi:** {unit_type}"
            )
        else:
            await update.message.reply_text("❌ Konvertatsiya amalga oshirilmadi.")
            
    except ValueError:
        await update.message.reply_text("❌ Miqdorni noto'g'ri kiritdingiz. Son kiriting.")
    except Exception as e:
        await update.message.reply_text(f"❌ Xatolik yuz berdi: {str(e)}")

# Xatolik handler
async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logging.error(f"Xatolik: {context.error}")

def main():
    try:
        print("🤖 Konvertatsiya boti ishga tushmoqda...")
        
        # Botni yaratish
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Handlerlarni qo'shish
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("test", test))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, convert_message))
        
        # Xatolik handler
        application.add_error_handler(error_handler)
        
        print("✅ Bot muvaffaqiyatli ishga tushdi!")
        print("📱 Botni Telegram da oching va /start buyrug'ini yuboring")
        
        # Botni ishga tushirish
        application.run_polling()
        
    except Exception as e:
        print(f"❌ Botni ishga tushirishda xatolik: {e}")

if __name__ == "__main__":
    main()