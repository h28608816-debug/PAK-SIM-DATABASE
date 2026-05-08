import telebot
import requests

# Bot Token
TOKEN = "8618169705:AAGxdUfTbUhDSFQqSAMTf0Tnk_EJQkPjGvo"

# Create bot instance
bot = telebot.TeleBot(TOKEN)

# API URL
API_URL = "https://sim-data.ftgmhacks.workers.dev/"

# Start command
@bot.message_handler(commands=['start'])
def start(message):
    welcome = """
🔍 *FTGM SIM Database Bot*

📱 *SEND ME ANY NUMBER TO CHECK DETAILS*

Simply send a phone number or CNIC number:
• 03XXXXXXXXX
• 3XXXXXXXXXX  
• XXXXXXXXXXXXX (CNIC)

I will search the database and show you the details.
"""
    bot.send_message(message.chat.id, welcome, parse_mode='Markdown')

# Handle all text messages
@bot.message_handler(func=lambda message: True)
def search_number(message):
    number = message.text.strip()
    
    if not number:
        bot.send_message(message.chat.id, "❌ Please enter a valid phone number or CNIC.")
        return
    
    # Send searching message
    msg = bot.send_message(message.chat.id, f"🔍 *Searching for:* `{number}`\n\n⏳ Please wait...", parse_mode='Markdown')
    
    try:
        # Make API request
        response = requests.get(f"{API_URL}?number={number}", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check different response formats
            records = []
            if isinstance(data, list):
                records = data
            elif isinstance(data, dict):
                if 'detail' in data and isinstance(data['detail'], list):
                    records = data['detail']
                elif 'records' in data and isinstance(data['records'], list):
                    records = data['records']
                elif 'data' in data and isinstance(data['data'], list):
                    records = data['data']
            
            if records:
                # Format results
                result = "*✅ SEARCH RESULTS*\n\n"
                result += f"📱 *Search Query:* `{number}`\n"
                result += f"📊 *Records Found:* {len(records)}\n\n"
                result += "━" * 30 + "\n\n"
                
                for i, record in enumerate(records, 1):
                    result += f"*📝 Record #{i}*\n"
                    result += f"• *Name:* {record.get('name', record.get('owner', 'N/A'))}\n"
                    result += f"• *Number:* {record.get('mobile', record.get('number', 'N/A'))}\n"
                    result += f"• *CNIC:* {record.get('cNIC', record.get('cnic', record.get('idcard', 'N/A')))}\n"
                    result += f"• *Address:* {record.get('address', record.get('location', 'N/A'))}\n"
                    
                    if i < len(records):
                        result += "\n" + "─" * 20 + "\n\n"
                
                result += "\n" + "━" * 30 + "\n"
                result += "🔒 *DATA SOURCE: OLD-STUDIO SIM DATABASE*"
                
                # Create inline keyboard
                from telebot import types
                markup = types.InlineKeyboardMarkup()
                markup.row(
                    types.InlineKeyboardButton("📋 Copy Results", callback_data=f"copy_{number}"),
                    types.InlineKeyboardButton("🔄 Search Again", callback_data="search_again")
                )
                
                # Edit original message with results
                bot.edit_message_text(
                    result,
                    chat_id=msg.chat.id,
                    message_id=msg.message_id,
                    parse_mode='Markdown',
                    reply_markup=markup
                )
                
            else:
                # No results found
                bot.edit_message_text(
                    f"❌ *NO RECORDS FOUND*\n\n"
                    f"Search query: `{number}`\n\n"
                    f"Try searching with another number.",
                    chat_id=msg.chat.id,
                    message_id=msg.message_id,
                    parse_mode='Markdown'
                )
        else:
            # API error
            bot.edit_message_text(
                f"⚠️ *API ERROR*\n\n"
                f"Status: {response.status_code}\n"
                f"Please try again later.",
                chat_id=msg.chat.id,
                message_id=msg.message_id,
                parse_mode='Markdown'
            )
            
    except requests.exceptions.Timeout:
        bot.edit_message_text(
            "⏱️ *REQUEST TIMEOUT*\n\n"
            "The search took too long. Please try again.",
            chat_id=msg.chat.id,
            message_id=msg.message_id,
            parse_mode='Markdown'
        )
    except Exception as e:
        print(f"Error: {e}")  # Log error to console
        bot.edit_message_text(
            "❌ *ERROR*\n\n"
            "Failed to search. Please try again.",
            chat_id=msg.chat.id,
            message_id=msg.message_id,
            parse_mode='Markdown'
        )

# Handle button callbacks
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    if call.data == "search_again":
        bot.edit_message_text(
            "🔄 *NEW SEARCH*\n\n"
            "📱 *SEND ME ANY NUMBER TO CHECK DETAILS*\n\n"
            "Enter phone number or CNIC:",
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            parse_mode='Markdown'
        )
    
    elif call.data.startswith("copy_"):
        number = call.data[5:]
        original_text = call.message.text
        copy_text = original_text.replace('*', '').replace('`', '')
        
        bot.send_message(
            call.message.chat.id,
            f"📋 *COPY RESULTS*\n\n"
            f"Here are the results for `{number}`:\n\n"
            f"```\n{copy_text}\n```\n\n"
            f"Select and copy the text above.",
            parse_mode='Markdown'
        )
    
    bot.answer_callback_query(call.id)

# Start polling
print("🤖 Bot is starting...")
print("🔍 Send any number to check details")
bot.polling()