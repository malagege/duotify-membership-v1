import re


def validate_taiwan_id(id_number: str) -> bool:
    """
    驗證台灣身分證字號格式與檢查碼
    
    Args:
        id_number: 身分證字號字串
        
    Returns:
        True 如果有效，False 如果無效
    """
    if not id_number or not isinstance(id_number, str):
        return False
    
    # 檢查格式：1 個英文大寫字母 + 1 個數字（1 或 2）+ 8 個數字
    if not re.match(r'^[A-Z][12]\d{8}$', id_number.upper()):
        return False
    
    id_number = id_number.upper()
    
    # 英文字母對應數字
    letter_map = {
        'A': 10, 'B': 11, 'C': 12, 'D': 13, 'E': 14, 'F': 15,
        'G': 16, 'H': 17, 'I': 34, 'J': 18, 'K': 19, 'L': 20,
        'M': 21, 'N': 22, 'O': 35, 'P': 23, 'Q': 24, 'R': 25,
        'S': 26, 'T': 27, 'U': 28, 'V': 29, 'W': 32, 'X': 30,
        'Y': 31, 'Z': 33
    }
    
    # 計算檢查碼
    letter_value = letter_map[id_number[0]]
    checksum = (letter_value // 10) + (letter_value % 10) * 9
    
    weights = [8, 7, 6, 5, 4, 3, 2, 1, 1]
    for i, weight in enumerate(weights):
        checksum += int(id_number[i + 1]) * weight
    
    return checksum % 10 == 0
