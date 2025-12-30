import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, 
    CallbackQueryHandler, ConversationHandler, 
    filters, ContextTypes
)
from datetime import datetime
import pytz

from config.settings import TELEGRAM_TOKEN, DATABASE_URL
from database.crud import get_user, create_user
from services.ai_processor import analyze_journal, generate_insight
from services.analytics import calculate_mood_trend, generate_weekly_report

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Conversation states
MOOD, JOURNAL, EXERCISE = range(3)

class MindMateBot:
    def __init__(self):
        self.application = Application.builder().token(TELEGRAM_TOKEN).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Register all command and message handlers"""
        
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("mood", self.mood_command))
        self.application.add_handler(CommandHandler("journal", self.journal_command))
        self.application.add_handler(CommandHandler("breathe", self.breathing_exercise))
        self.application.add_handler(CommandHandler("insights", self.show_insights))
        self.application.add_handler(CommandHandler("community", self.community_support))
        
        # Mood tracking conversation
        mood_conv = ConversationHandler(
            entry_points=[CommandHandler("logmood", self.start_mood_logging)],
            states={
                MOOD: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.receive_mood)
                ],
            },
            fallbacks=[CommandHandler("cancel", self.cancel)]
        )
        self.application.add_handler(mood_conv)
        
        # Message handlers
        self.application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND, 
            self.handle_message
        ))
        
        # Callback query handlers for buttons
        self.application.add_handler(CallbackQueryHandler(self.button_callback))
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Send welcome message and create user profile"""
        user = update.effective_user
        user_data = {
            'telegram_id': user.id,
            'username': user.username,
            'first_name': user.first_name,
            'last_name': user.last_name
        }
        
        # Create or get user
        db_user = get_user(user.id) or create_user(user_data)
        
        welcome_message = f"""
        🌈 Welcome to MindMate, {user.first_name}!

        I'm here to support your mental wellness journey.

        🎯 **Available Commands:**
        /mood - Log your current mood
        /journal - Write a journal entry
        /breathe - Start a breathing exercise
        /insights - View your wellness analytics
        /community - Share anonymously & read others' stories
        /logmood - Detailed mood tracking
        
        💡 *Tip: Try writing "I feel anxious today" or "I'm grateful for..."*
        """
        
        keyboard = [
            [InlineKeyboardButton("😊 Log Mood", callback_data='quick_mood')],
            [InlineKeyboardButton("📝 Quick Journal", callback_data='quick_journal')],
            [InlineKeyboardButton("🌬️ Breathing Exercise", callback_data='breathe_now')],
            [InlineKeyboardButton("📊 My Insights", callback_data='view_insights')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_message, reply_markup=reply_markup)
    
    async def mood_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Quick mood logging with emoji scale"""
        mood_scale = [
            ("😢 Very Low", "1"),
            ("😞 Low", "2"),
            ("😐 Neutral", "3"),
            ("🙂 Good", "4"),
            ("😊 Great", "5")
        ]
        
        keyboard = [
            [InlineKeyboardButton(text, callback_data=f"mood_{value}")] 
            for text, value in mood_scale
        ]
        
        await update.message.reply_text(
            "How are you feeling right now?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    
    async def breathing_exercise(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Guide through 4-7-8 breathing exercise"""
        steps = [
            ("💨 Inhale deeply through your nose for 4 seconds...", 4),
            ("⏳ Hold your breath for 7 seconds...", 7),
            ("😮‍💨 Exhale slowly through your mouth for 8 seconds...", 8)
        ]
        
        message = await update.message.reply_text("🌬️ **Breathing Exercise Started**\n\nGet comfortable...")
        
        for instruction, duration in steps * 3:  # Repeat 3 cycles
            await message.edit_text(f"**{instruction}**")
            await asyncio.sleep(duration)
        
        await message.edit_text(
            "✅ Exercise complete!\n\n"
            "Notice how your body feels. This technique can help reduce anxiety "
            "and promote relaxation. Try practicing this daily!"
        )
    
    async def show_insights(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Generate personalized insights from user data"""
        user_id = update.effective_user.id
        
        # Calculate mood trend
        trend = calculate_mood_trend(user_id)
        
        # Generate weekly report
        report = generate_weekly_report(user_id)
        
        insights_message = f"""
        📊 **Your Weekly Insights** 

        📈 **Mood Trend:** {trend['trend']} ({trend['change']}% from last week)
        
        📝 **Journal Stats:**
        - Entries this week: {report['journal_count']}
        - Most common emotion: {report['top_emotion']}
        - Average sentiment: {report['avg_sentiment']}/10
        
        🎯 **Patterns Detected:**
        {report['patterns']}
        
        💡 **Recommendation:** {report['recommendation']}
        """
        
        await update.message.reply_text(insights_message)
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle inline keyboard button presses"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        if data.startswith('mood_'):
            mood_value = data.split('_')[1]
            mood_text = {
                '1': 'Very Low', '2': 'Low', 
                '3': 'Neutral', '4': 'Good', '5': 'Great'
            }[mood_value]
            
            # Save mood to database
            # [Database save logic here]
            
            responses = {
                '1': "I'm sorry you're feeling low. 💙 Remember, this feeling is temporary.",
                '2': "Thanks for sharing. It's okay to have difficult days. 🌧️",
                '3': "Thanks for checking in! Neutral days are normal too. ⚖️",
                '4': "Glad you're feeling good! 😊",
                '5': "Wonderful! Celebrate these great moments! 🎉"
            }
            
            await query.edit_message_text(
                f"Logged: {mood_text}\n\n{responses[mood_value]}\n\n"
                f"Want to add a note about why you feel this way?"
            )
        
        elif data == 'breathe_now':
            await self.breathing_exercise(update, context)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """AI-powered response to natural language messages"""
        user_message = update.message.text.lower()
        user_id = update.effective_user.id
        
        # Check for emotional keywords
        emotional_words = {
            'anxious': 'anxiety',
            'stressed': 'stress',
            'sad': 'sadness',
            'happy': 'happiness',
            'angry': 'anger',
            'grateful': 'gratitude'
        }
        
        detected_emotions = [
            emotion for word, emotion in emotional_words.items() 
            if word in user_message
        ]
        
        if detected_emotions:
            # AI-generated response
            ai_response = generate_insight(user_message, detected_emotions)
            await update.message.reply_text(ai_response)
            
            # Offer to save as journal
            keyboard = [[
                InlineKeyboardButton("📝 Save as Journal", callback_data='save_journal'),
                InlineKeyboardButton("🎭 Track Mood", callback_data='track_mood')
            ]]
            await update.message.reply_text(
                "Would you like to save this for reflection?",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        else:
            # General supportive response
            await update.message.reply_text(
                "Thanks for sharing that with me. 🤗\n\n"
                "Remember, being aware of your thoughts and feelings is the first step "
                "towards understanding yourself better."
            )
    
    def run(self):
        """Start the bot"""
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    bot = MindMateBot()
    bot.run()