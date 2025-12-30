import openai
from typing import List, Dict
import json
from config.settings import OPENAI_API_KEY

openai.api_key = OPENAI_API_KEY

def analyze_journal(content: str) -> Dict:
    """Analyze journal entry using GPT"""
    prompt = f"""
    Analyze this journal entry for emotional content and provide:
    1. Primary emotions detected (list top 3)
    2. Sentiment score (1-10)
    3. Notable patterns or concerns
    4. One supportive reflection question
    
    Entry: "{content}"
    
    Return as JSON with keys: emotions, sentiment_score, patterns, reflection_question.
    """
    
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )
    
    return json.loads(response.choices[0].message.content)

def generate_insight(message: str, emotions: List[str]) -> str:
    """Generate supportive insight based on user message"""
    insights = {
        'anxiety': "Anxiety often comes from worrying about the future. "
                  "Try focusing on what you can control right now. 🧘",
        'stress': "Stress is your body's response to challenge. "
                 "Take three deep breaths and prioritize one small task. 🌱",
        'sadness': "It's okay to feel sad. These feelings are valid and temporary. "
                  "Be gentle with yourself today. 💙",
        'happiness': "Savor this moment of happiness! What made you feel this way? "
                    "Remembering positive experiences builds resilience. 🌟",
        'gratitude': "Practicing gratitude rewires your brain for positivity. "
                    "Keep noticing the good things! 🙏"
    }
    
    for emotion in emotions:
        if emotion in insights:
            return insights[emotion]
    
    return "Thank you for sharing your thoughts. Self-awareness is a superpower! 💫"