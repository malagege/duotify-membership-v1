import pytest
import json


class TestRegistrationAPI:
    """註冊 API 契約測試"""
    
    def test_register_success(self, client, app):
        """測試成功註冊 (201)"""
        with app.app_context():
            response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            
            assert response.status_code == 201
            data = json.loads(response.data)
            assert data['success'] is True
            assert 'member_id' in data['data']
            assert 'email' in data['data']
    
    def test_register_invalid_taiwan_id(self, client):
        """測試身分證格式錯誤 (400)"""
        response = client.post('/api/register', json={
            'taiwan_id': 'INVALID',
            'name': '王小明',
            'email': 'wang@example.com',
            'password': 'Pass1234'
        })
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert data['field'] == 'taiwan_id'
    
    def test_register_invalid_password(self, client):
        """測試密碼格式錯誤 (400)"""
        response = client.post('/api/register', json={
            'taiwan_id': 'A123456789',
            'name': '王小明',
            'email': 'wang@example.com',
            'password': 'short'
        })
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['success'] is False
        assert data['field'] == 'password'
    
    def test_register_duplicate_taiwan_id(self, client, app):
        """測試身分證已註冊 (409)"""
        with app.app_context():
            # 首次註冊
            client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            
            # 第二次註冊相同身分證
            response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '李小華',
                'email': 'li@example.com',
                'password': 'Pass1234'
            })
            
            assert response.status_code == 409
            data = json.loads(response.data)
            assert data['success'] is False
            assert '已註冊' in data['error']


class TestVerificationAPI:
    """驗證 API 契約測試"""
    
    def test_verify_success(self, client, app):
        """測試成功驗證 (200)"""
        with app.app_context():
            # 先註冊
            reg_response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            member_id = json.loads(reg_response.data)['data']['member_id']
            
            # 取得最後一個驗證碼
            from app import db
            from app.models.verification import VerificationCode
            code = VerificationCode.query.filter_by(member_id=member_id).order_by(
                VerificationCode.created_at.desc()
            ).first()
            
            # 驗證
            response = client.post('/api/verify', json={
                'member_id': member_id,
                'code': code.code
            })
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert data['data']['is_verified'] is True
    
    def test_verify_invalid_code_format(self, client, app):
        """測試驗證碼格式無效 (400)"""
        with app.app_context():
            # 先註冊
            reg_response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            member_id = json.loads(reg_response.data)['data']['member_id']
            
            response = client.post('/api/verify', json={
                'member_id': member_id,
                'code': 'invalid'
            })
            
            assert response.status_code == 400
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_verify_wrong_code(self, client, app):
        """測試驗證碼錯誤 (404)"""
        with app.app_context():
            # 先註冊
            reg_response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            member_id = json.loads(reg_response.data)['data']['member_id']
            
            response = client.post('/api/verify', json={
                'member_id': member_id,
                'code': '000000'
            })
            
            assert response.status_code == 404
            data = json.loads(response.data)
            assert data['success'] is False
    
    def test_verify_expired_code(self, client, app):
        """測試驗證碼已過期 (410)"""
        with app.app_context():
            from app import db
            from app.models.verification import VerificationCode
            from datetime import datetime, timedelta
            
            # 先註冊
            reg_response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            member_id = json.loads(reg_response.data)['data']['member_id']
            
            # 修改驗證碼使其過期
            code = VerificationCode.query.filter_by(member_id=member_id).order_by(
                VerificationCode.created_at.desc()
            ).first()
            code.created_at = datetime.utcnow() - timedelta(minutes=6)
            db.session.commit()
            
            response = client.post('/api/verify', json={
                'member_id': member_id,
                'code': code.code
            })
            
            assert response.status_code == 410
            data = json.loads(response.data)
            assert data['success'] is False
            assert '已過期' in data['error']


class TestResendCodeAPI:
    """重新寄送驗證碼 API 契約測試"""
    
    def test_resend_success(self, client, app):
        """測試成功重新寄送 (200)"""
        with app.app_context():
            from datetime import datetime, timedelta
            from app import db
            from app.models.verification import VerificationCode
            
            # 先註冊
            reg_response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            member_id = json.loads(reg_response.data)['data']['member_id']
            
            # 修改驗證碼時間以允許重新寄送
            code = VerificationCode.query.filter_by(member_id=member_id).order_by(
                VerificationCode.created_at.desc()
            ).first()
            code.created_at = datetime.utcnow() - timedelta(minutes=2)
            db.session.commit()
            
            response = client.post('/api/resend-code', json={
                'member_id': member_id
            })
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
    
    def test_resend_too_frequent(self, client, app):
        """測試寄送過於頻繁 (429)"""
        with app.app_context():
            # 先註冊
            reg_response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            member_id = json.loads(reg_response.data)['data']['member_id']
            
            # 立即嘗試重新寄送
            response = client.post('/api/resend-code', json={
                'member_id': member_id
            })
            
            assert response.status_code == 429
            data = json.loads(response.data)
            assert data['success'] is False
            assert '1 分鐘' in data['error']
