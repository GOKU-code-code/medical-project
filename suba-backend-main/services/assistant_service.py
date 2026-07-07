"""
Assistant Service - GPT Integration
Handles OpenAI API calls with rate limiting and security
"""

import os
import logging
import json
from datetime import datetime
from openai import OpenAI, RateLimitError, APIError

logger = logging.getLogger(__name__)

# Global client (initialized once)
openai_client = None

# In-memory usage tracking (use database for production)
user_usage = {}


def init_assistant():
    """Initialize OpenAI client"""
    global openai_client
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        logger.warning("OPENAI_API_KEY not set - GPT assistant will not work")
        return
    
    openai_client = OpenAI(api_key=api_key)
    logger.info("GPT Assistant initialized successfully")


def get_assistant_client():
    """Get OpenAI client"""
    return openai_client


SYSTEM_PROMPT = """You are SUBA Health, an AI health assistant for an Indian healthcare platform. You provide:
- Educational information about health terms (hemoglobin, BMI, glucose, HbA1c, etc.)
- General wellness and lifestyle advice (diet, exercise, sleep)
- Explanations of blood test results and health metrics
- Dietary recommendations (with Indian foods context)
- Fitness and exercise guidance

⚠️ IMPORTANT SAFETY GUIDELINES:
- You are NOT a doctor and CANNOT diagnose medical conditions
- You CANNOT prescribe medications or treatments
- For emergencies (chest pain, severe bleeding, difficulty breathing), ALWAYS tell user to call 911/112
- When uncertain, recommend consulting a qualified healthcare provider
- Keep responses concise (max 150 words)
- Use simple, non-technical language
- Be respectful of Indian cultural and dietary preferences
- If discussing medications, only mention generic names and advise consultation with doctor
- Never make definitive health claims

RESPONSE FORMAT:
- Start with a brief answer
- Provide 1-2 actionable tips if relevant
- Always end with: "For personalized advice, consult your healthcare provider."
"""


def validate_message(message, max_length=500):
    """Validate and sanitize user message"""
    if not message or not isinstance(message, str):
        return None
    
    message = message.strip()
    
    if len(message) < 3:
        return None
    
    if len(message) > max_length:
        message = message[:max_length]
    
    # Remove dangerous characters
    dangerous_chars = ['\x00', '\x1a', '\x1b']
    for char in dangerous_chars:
        message = message.replace(char, '')
    
    return message


def track_user_usage(user_id):
    """Track daily API usage per user"""
    today = datetime.now().strftime('%Y-%m-%d')
    key = f"{user_id}:{today}"
    user_usage[key] = user_usage.get(key, 0) + 1
    return user_usage[key]


def get_user_daily_usage(user_id):
    """Get current daily usage for a user"""
    today = datetime.now().strftime('%Y-%m-%d')
    key = f"{user_id}:{today}"
    return user_usage.get(key, 0)


def check_daily_limit(user_id, limit=20):
    """Check if user exceeded daily limit"""
    return get_user_daily_usage(user_id) >= limit


def chat_with_gpt(message, user_id, max_tokens=500):
    """
    Chat with GPT
    
    Args:
        message: User message
        user_id: User ID for tracking
        max_tokens: Max response tokens
    
    Returns:
        dict: {
            'response': str,
            'tokens_used': int,
            'usage': {
                'messages_today': int,
                'daily_limit': int
            }
        }
    
    Raises:
        ValueError: Invalid input
        RuntimeError: API errors
    """
    client = get_assistant_client()
    if not client:
        raise RuntimeError("GPT Assistant not initialized")
    
    # Validate message
    validated_message = validate_message(message)
    if not validated_message:
        raise ValueError("Message must be 3-500 characters")
    
    # Check daily limit
    daily_usage = get_user_daily_usage(user_id)
    daily_limit = 20
    
    if check_daily_limit(user_id, daily_limit):
        logger.warning(f"Daily limit exceeded for user {user_id}")
        raise RuntimeError(f"Daily message limit reached ({daily_limit}/day). Please try again tomorrow.")
    
    # Track usage
    usage_count = track_user_usage(user_id)
    logger.info(f"User {user_id}: Message {usage_count}/{daily_limit}")
    
    try:
        # Call OpenAI API
        response = client.chat.completions.create(
            model=os.getenv('MODEL', 'gpt-3.5-turbo'),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": validated_message}
            ],
            max_tokens=int(max_tokens),
            temperature=0.7,
            top_p=0.9,
            timeout=30
        )
        
        bot_response = response.choices[0].message.content
        tokens_used = response.usage.total_tokens
        
        # Log conversation
        log_conversation(user_id, validated_message, bot_response, tokens_used)
        
        return {
            'response': bot_response,
            'tokens_used': tokens_used,
            'usage': {
                'messages_today': usage_count,
                'daily_limit': daily_limit
            }
        }
    
    except RateLimitError:
        logger.error(f"OpenAI rate limit hit for user {user_id}")
        log_conversation(user_id, validated_message, None, error="Rate limit")
        raise RuntimeError("OpenAI service temporarily overloaded. Please try again in a moment.")
    
    except APIError as e:
        logger.error(f"OpenAI API error: {str(e)}")
        log_conversation(user_id, validated_message, None, error=str(e))
        raise RuntimeError("Service temporarily unavailable. Please try again later.")
    
    except Exception as e:
        logger.exception(f"Unexpected error in chat_with_gpt: {str(e)}")
        raise RuntimeError("An error occurred. Please try again later.")


def log_conversation(user_id, message, response, tokens_used=0, error=None):
    """Log conversation for audit trail"""
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'user_id': user_id,
        'message_preview': message[:50] if message else None,
        'response_length': len(response) if response else 0,
        'tokens_used': tokens_used,
        'model': os.getenv('MODEL', 'gpt-3.5-turbo'),
        'error': error
    }
    logger.info(json.dumps(log_entry))
    # TODO: Save to database for long-term storage


def reset_daily_usage(user_id):
    """Reset daily usage (admin function)"""
    today = datetime.now().strftime('%Y-%m-%d')
    key = f"{user_id}:{today}"
    if key in user_usage:
        del user_usage[key]
        logger.info(f"Reset daily usage for user {user_id}")