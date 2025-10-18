from flask import jsonify, request
from werkzeug.security import check_password_hash
from app.routes import auth_bp
from app.services.registration import RegistrationService
from app.services.verification import VerificationService
from app.services.email import EmailService
from app.validators.taiwan_id import validate_taiwan_id


def validate_password(password: str) -> tuple[bool, str]:
    """驗證密碼強度"""
    if not password or len(password) < 8 or len(password) > 20:
        return False, "密碼必須為 8-20 字元"
    
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    
    if not (has_upper and has_lower and has_digit):
        return False, "密碼必須包含大小寫英文與數字"
    
    return True, ""


def validate_email(email: str) -> tuple[bool, str]:
    """驗證 E-Mail 格式"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return True, ""
    return False, "E-Mail 格式無效"


@auth_bp.route('/register', methods=['POST'])
def register():
    """註冊新會員 (T020)"""
    data = request.get_json() or {}
    
    # 驗證必填欄位
    required_fields = ['taiwan_id', 'name', 'email', 'password']
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({
                'success': False,
                'error': f'缺少必填欄位: {field}',
                'field': field
            }), 400
    
    taiwan_id = data.get('taiwan_id', '').strip()
    name = data.get('name', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')
    
    # 驗證身分證
    if not validate_taiwan_id(taiwan_id):
        return jsonify({
            'success': False,
            'error': '身分證字號格式錯誤或檢查碼無效',
            'field': 'taiwan_id'
        }), 400
    
    # 驗證姓名
    if not name or len(name) < 1 or len(name) > 100:
        return jsonify({
            'success': False,
            'error': '姓名長度必須為 1-100 字元',
            'field': 'name'
        }), 400
    
    # 驗證 E-Mail
    is_valid_email, email_error = validate_email(email)
    if not is_valid_email:
        return jsonify({
            'success': False,
            'error': email_error,
            'field': 'email'
        }), 400
    
    # 驗證密碼
    is_valid_pwd, pwd_error = validate_password(password)
    if not is_valid_pwd:
        return jsonify({
            'success': False,
            'error': pwd_error,
            'field': 'password'
        }), 400
    
    # 註冊會員
    try:
        member = RegistrationService.register_member(taiwan_id, name, email, password)
        
        # 建立驗證碼
        verification_code = VerificationService.create_verification_code(member.id)
        
        # 寄送驗證碼
        EmailService.send_verification_code(member.email, member.name, verification_code.code)
        
        return jsonify({
            'success': True,
            'message': '註冊成功，請查收 E-Mail 並輸入驗證碼',
            'data': {
                'member_id': member.id,
                'email': member.email,
                'next_step': '/verify'
            }
        }), 201
    
    except ValueError as e:
        if '已註冊' in str(e):
            return jsonify({
                'success': False,
                'error': '此身分證字號已註冊',
                'field': 'taiwan_id'
            }), 409
        else:
            return jsonify({
                'success': False,
                'error': str(e),
                'field': 'taiwan_id'
            }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'error': '系統錯誤，請稍後再試',
            'details': str(e)
        }), 500


@auth_bp.route('/verify', methods=['POST'])
def verify():
    """驗證 E-Mail (T021)"""
    data = request.get_json() or {}
    
    member_id = data.get('member_id')
    code = data.get('code', '').strip()
    
    # 驗證必填欄位
    if not member_id:
        return jsonify({
            'success': False,
            'error': '缺少必填欄位: member_id',
            'field': 'member_id'
        }), 400
    
    if not code:
        return jsonify({
            'success': False,
            'error': '缺少必填欄位: code',
            'field': 'code'
        }), 400
    
    # 驗證驗證碼格式
    if len(code) != 6 or not code.isdigit():
        return jsonify({
            'success': False,
            'error': '驗證碼必須為 6 位數字',
            'field': 'code'
        }), 400
    
    try:
        # 驗證驗證碼
        VerificationService.verify_code(member_id, code)
        
        # 標記會員為已驗證
        member = RegistrationService.mark_as_verified(member_id)
        
        return jsonify({
            'success': True,
            'message': '驗證成功，您的帳號已啟用',
            'data': {
                'is_verified': member.is_verified,
                'next_step': '/login'
            }
        }), 200
    
    except ValueError as e:
        error_str = str(e)
        if '已過期' in error_str:
            return jsonify({
                'success': False,
                'error': '驗證碼已過期，請重新取得',
                'field': 'code',
                'actions': [{
                    'action': 'resend',
                    'label': '重新寄送驗證碼',
                    'endpoint': '/api/resend-code'
                }]
            }), 410
        elif '找不到' in error_str:
            return jsonify({
                'success': False,
                'error': '找不到此會員',
                'field': 'member_id'
            }), 404
        else:  # 驗證碼錯誤
            return jsonify({
                'success': False,
                'error': '驗證碼錯誤',
                'field': 'code'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': '系統錯誤，請稍後再試',
            'details': str(e)
        }), 500


@auth_bp.route('/resend-code', methods=['POST'])
def resend_code():
    """重新寄送驗證碼 (T022)"""
    data = request.get_json() or {}
    
    member_id = data.get('member_id')
    
    if not member_id:
        return jsonify({
            'success': False,
            'error': '缺少必填欄位: member_id',
            'field': 'member_id'
        }), 400
    
    try:
        member = RegistrationService.get_member_by_id(member_id)
        if not member:
            return jsonify({
                'success': False,
                'error': '找不到此會員',
                'field': 'member_id'
            }), 404
        
        # 檢查會員是否已驗證
        if member.is_verified:
            return jsonify({
                'success': False,
                'error': '會員已完成驗證，無需重新寄送'
            }), 400
        
        # 檢查是否可以重新寄送
        if not VerificationService.can_resend(member_id):
            next_time = VerificationService.get_next_resend_time(member_id)
            from datetime import datetime
            retry_after = int((next_time - datetime.utcnow()).total_seconds())
            return jsonify({
                'success': False,
                'error': '請等待 1 分鐘後再重新寄送',
                'retry_after': retry_after
            }), 429
        
        # 建立新驗證碼
        verification_code = VerificationService.create_verification_code(member_id)
        
        # 寄送驗證碼
        EmailService.send_verification_code(member.email, member.name, verification_code.code)
        
        from datetime import datetime, timedelta
        next_resend = (datetime.utcnow() + timedelta(minutes=1)).isoformat() + 'Z'
        
        return jsonify({
            'success': True,
            'message': '驗證碼已重新寄送至您的 E-Mail',
            'data': {
                'email': member.email,
                'next_resend_at': next_resend
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': '系統錯誤，請稍後再試',
            'details': str(e)
        }), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """會員登入 (T023)"""
    data = request.get_json() or {}
    
    identifier = data.get('identifier', '').strip()
    password = data.get('password', '')
    
    # 驗證必填欄位
    if not identifier:
        return jsonify({
            'success': False,
            'error': '缺少必填欄位: identifier',
            'field': 'identifier'
        }), 400
    
    if not password:
        return jsonify({
            'success': False,
            'error': '缺少必填欄位: password',
            'field': 'password'
        }), 400
    
    try:
        member = RegistrationService.get_member_by_identifier(identifier)
        
        if not member or not check_password_hash(member.password_hash, password):
            return jsonify({
                'success': False,
                'error': '身分證字號/E-Mail 或密碼錯誤',
                'field': 'identifier'
            }), 401
        
        # 回傳會員驗證狀態
        status_message = '登入成功'
        next_step = '/dashboard'
        
        if not member.is_verified:
            status_message = '登入成功（帳號未驗證，部分功能受限）'
            next_step = '/verify'
        
        return jsonify({
            'success': True,
            'message': status_message,
            'data': {
                'member_id': member.id,
                'is_verified': member.is_verified,
                'email': member.email,
                'next_step': next_step
            }
        }), 200
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': '系統錯誤，請稍後再試',
            'details': str(e)
        }), 500
