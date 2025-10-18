import pytest
import json


class TestRegistrationFlow:
    """完整註冊流程整合測試"""
    
    def test_complete_registration_flow(self, client, app):
        """測試從註冊到收到驗證碼的完整流程 (T035)"""
        with app.app_context():
            # Step 1: 註冊新會員
            response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            
            assert response.status_code == 201
            data = json.loads(response.data)
            assert data['success'] is True
            
            member_id = data['data']['member_id']
            assert member_id is not None
            
            # Step 2: 驗證會員記錄
            from app.models.member import Member
            member = Member.query.get(member_id)
            assert member is not None
            assert member.taiwan_id == 'A123456789'
            assert member.name == '王小明'
            assert member.email == 'wang@example.com'
            assert member.is_verified is False
            
            # Step 3: 驗證驗證碼已產生
            from app.models.verification import VerificationCode
            code_record = VerificationCode.query.filter_by(member_id=member_id).order_by(
                VerificationCode.created_at.desc()
            ).first()
            assert code_record is not None
            assert len(code_record.code) == 6
            assert code_record.is_used is False
    
    def test_unverified_login(self, client, app):
        """測試未驗證帳號登入 (T037)"""
        with app.app_context():
            # Step 1: 註冊
            reg_response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            
            # Step 2: 嘗試登入未驗證的帳號
            response = client.post('/api/login', json={
                'identifier': 'A123456789',
                'password': 'Pass1234'
            })
            
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['success'] is True
            assert data['data']['is_verified'] is False
            assert '未驗證' in data['message']
            assert 'verify' in data['data']['next_step'].lower()


class TestVerificationFlow:
    """完整驗證流程整合測試"""
    
    def test_complete_verification_flow(self, client, app):
        """測試從輸入驗證碼到帳號啟用的完整流程 (T036)"""
        with app.app_context():
            # Step 1: 註冊
            reg_response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            
            member_id = json.loads(reg_response.data)['data']['member_id']
            
            # Step 2: 取得驗證碼
            from app.models.verification import VerificationCode
            code_record = VerificationCode.query.filter_by(member_id=member_id).order_by(
                VerificationCode.created_at.desc()
            ).first()
            
            # Step 3: 使用驗證碼驗證
            verify_response = client.post('/api/verify', json={
                'member_id': member_id,
                'code': code_record.code
            })
            
            assert verify_response.status_code == 200
            data = json.loads(verify_response.data)
            assert data['success'] is True
            assert data['data']['is_verified'] is True
            
            # Step 4: 確認會員已標記為已驗證
            from app.models.member import Member
            member = Member.query.get(member_id)
            assert member.is_verified is True
            
            # Step 5: 驗證驗證碼已標記為已使用
            assert code_record.is_used is True
            assert code_record.used_at is not None
    
    def test_duplicate_code_usage(self, client, app):
        """測試重複使用同一驗證碼應該失敗"""
        with app.app_context():
            # Step 1: 註冊
            reg_response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            
            member_id = json.loads(reg_response.data)['data']['member_id']
            
            # Step 2: 取得驗證碼
            from app.models.verification import VerificationCode
            code_record = VerificationCode.query.filter_by(member_id=member_id).order_by(
                VerificationCode.created_at.desc()
            ).first()
            
            # Step 3: 首次驗證成功
            verify_response = client.post('/api/verify', json={
                'member_id': member_id,
                'code': code_record.code
            })
            assert verify_response.status_code == 200
            
            # Step 4: 嘗試用相同驗證碼再驗證一次
            verify_response2 = client.post('/api/verify', json={
                'member_id': member_id,
                'code': code_record.code
            })
            
            # 應該失敗（驗證碼已被使用）
            assert verify_response2.status_code == 404
    
    def test_wrong_code_multiple_attempts(self, client, app):
        """測試多次輸入錯誤驗證碼"""
        with app.app_context():
            # Step 1: 註冊
            reg_response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            
            member_id = json.loads(reg_response.data)['data']['member_id']
            
            # Step 2: 多次嘗試錯誤的驗證碼
            for _ in range(3):
                response = client.post('/api/verify', json={
                    'member_id': member_id,
                    'code': '000000'
                })
                
                # 每次都應該失敗
                assert response.status_code == 404
                data = json.loads(response.data)
                assert data['success'] is False
            
            # Step 3: 正確的驗證碼仍應可用
            from app.models.verification import VerificationCode
            code_record = VerificationCode.query.filter_by(member_id=member_id).order_by(
                VerificationCode.created_at.desc()
            ).first()
            
            response = client.post('/api/verify', json={
                'member_id': member_id,
                'code': code_record.code
            })
            assert response.status_code == 200
    
    def test_resend_and_use_new_code(self, client, app):
        """測試重新寄送驗證碼並使用新驗證碼"""
        with app.app_context():
            from datetime import datetime, timedelta
            from app import db
            from app.models.verification import VerificationCode
            
            # Step 1: 註冊
            reg_response = client.post('/api/register', json={
                'taiwan_id': 'A123456789',
                'name': '王小明',
                'email': 'wang@example.com',
                'password': 'Pass1234'
            })
            
            member_id = json.loads(reg_response.data)['data']['member_id']
            
            # 取得初始驗證碼
            initial_code = VerificationCode.query.filter_by(member_id=member_id).order_by(
                VerificationCode.created_at.desc()
            ).first()
            
            # Step 2: 修改時間以允許重新寄送
            initial_code.created_at = datetime.utcnow() - timedelta(minutes=2)
            db.session.commit()
            
            # Step 3: 重新寄送驗證碼
            resend_response = client.post('/api/resend-code', json={
                'member_id': member_id
            })
            assert resend_response.status_code == 200
            
            # Step 4: 取得新驗證碼
            new_code = VerificationCode.query.filter_by(member_id=member_id).order_by(
                VerificationCode.created_at.desc()
            ).first()
            
            assert new_code.code != initial_code.code
            
            # Step 5: 使用新驗證碼驗證
            verify_response = client.post('/api/verify', json={
                'member_id': member_id,
                'code': new_code.code
            })
            
            assert verify_response.status_code == 200
            data = json.loads(verify_response.data)
            assert data['success'] is True
