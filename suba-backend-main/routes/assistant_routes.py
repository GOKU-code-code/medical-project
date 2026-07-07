from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from services.assistant_service import chat_with_gpt, get_user_daily_usage

assistant_bp = Blueprint('assistant', __name__, url_prefix='/api/v1/assistant')


def get_user_id():
    """Get user ID from JWT or fallback to X-User-ID header"""
    try:
        return get_jwt_identity()  # From JWT token
    except:
        return request.headers.get('X-User-ID', request.remote_addr)


@assistant_bp.route('/chat', methods=['POST'])
@jwt_required()  # ADD THIS
def chat():
    """Chat endpoint with GPT"""
    try:
        user_id = get_user_id()
        
        data = request.get_json(force=True)
        if not data:
            return jsonify({
                'success': False,
                'error': 'Invalid request body'
            }), 400
        
        message = data.get('message')
        
        try:
            result = chat_with_gpt(message, user_id)
            
            return jsonify({
                'success': True,
                'data': result
            }), 200
        
        except ValueError as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 400
        
        except RuntimeError as e:
            error_msg = str(e)
            
            if 'Daily message limit' in error_msg:
                daily_usage = get_user_daily_usage(user_id)
                return jsonify({
                    'success': False,
                    'error': error_msg,
                    'used': daily_usage,
                    'limit': 20
                }), 429
            
            if 'temporarily' in error_msg.lower():
                return jsonify({
                    'success': False,
                    'error': error_msg
                }), 503
            
            return jsonify({
                'success': False,
                'error': error_msg
            }), 500
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'An error occurred. Please try again later.'
        }), 500


@assistant_bp.route('/usage', methods=['GET'])
@jwt_required()  # ADD THIS
def get_usage():
    """Get user's daily usage"""
    try:
        user_id = get_user_id()
        daily_usage = get_user_daily_usage(user_id)
        daily_limit = 20
        
        return jsonify({
            'success': True,
            'data': {
                'messages_today': daily_usage,
                'daily_limit': daily_limit,
                'remaining': max(0, daily_limit - daily_usage)
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Failed to get usage'
        }), 500


def register_assistant_routes(app):
    """Register assistant routes with the app"""
    app.register_blueprint(assistant_bp)