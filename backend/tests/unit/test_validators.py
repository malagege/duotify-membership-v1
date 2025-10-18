import pytest
from app.validators.taiwan_id import validate_taiwan_id


class TestTaiwanIDValidator:
    """台灣身分證字號驗證測試"""
    
    def test_valid_taiwan_id(self):
        """測試有效的身分證字號"""
        # 有效的範例
        assert validate_taiwan_id("A123456789")
        assert validate_taiwan_id("B123456780")  # 修正為有效的檢查碼
        assert validate_taiwan_id("a123456789")  # 小寫也應該接受
    
    def test_invalid_format(self):
        """測試格式無效的身分證字號"""
        assert not validate_taiwan_id("123456789")  # 缺少英文
        assert not validate_taiwan_id("ABCD1234567")  # 英文太多
        assert not validate_taiwan_id("A12345678")  # 數字太少
        assert not validate_taiwan_id("A3123456789")  # 第二位不是 1 或 2
        assert not validate_taiwan_id("")  # 空字串
        assert not validate_taiwan_id(None)  # None
    
    def test_invalid_checksum(self):
        """測試檢查碼無效的身分證字號"""
        # 這些格式正確但檢查碼無效
        assert not validate_taiwan_id("A123456780")
        assert not validate_taiwan_id("B987654321")
    
    def test_case_insensitive(self):
        """測試大小寫不敏感"""
        assert validate_taiwan_id("a123456789") == validate_taiwan_id("A123456789")
        assert validate_taiwan_id("b123456780") == validate_taiwan_id("B123456780")
