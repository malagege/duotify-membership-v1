from flask import render_template_string
from flask_mail import Mail, Message
from app import mail


class EmailService:
    """E-Mail 寄送服務"""
    
    @staticmethod
    def send_verification_code(recipient_email: str, recipient_name: str, verification_code: str) -> bool:
        """
        寄送驗證碼 E-Mail
        
        Args:
            recipient_email: 收件者 E-Mail
            recipient_name: 收件者姓名
            verification_code: 6 位數驗證碼
            
        Returns:
            True 如果寄送成功，False 如果失敗
        """
        try:
            # 簡單的驗證碼 E-Mail 模板
            html_template = """
            <html>
            <head>
                <meta charset="utf-8">
                <style>
                    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }
                    .container { max-width: 600px; margin: 0 auto; }
                    .card { background: #f8f9fa; padding: 40px 20px; }
                    .content { background: #fff; border-radius: 8px; padding: 30px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
                    .header { color: #007bff; font-size: 24px; font-weight: bold; margin-bottom: 20px; text-align: center; }
                    .code-box { background: #f0f0f0; border: 2px solid #007bff; border-radius: 4px; padding: 15px; text-align: center; font-size: 32px; font-weight: bold; letter-spacing: 5px; color: #007bff; margin: 20px 0; }
                    .note { background: #fff3cd; border-left: 4px solid #ffc107; padding: 12px; margin-top: 20px; border-radius: 4px; font-size: 14px; }
                    .footer { font-size: 12px; color: #666; margin-top: 20px; text-align: center; border-top: 1px solid #eee; padding-top: 20px; }
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="card">
                        <div class="content">
                            <div class="header">驗證您的帳號</div>
                            <p>親愛的 {{ name }} 您好，</p>
                            <p>感謝您在 Duotify 上註冊帳號！請使用以下驗證碼完成帳號驗證：</p>
                            <div class="code-box">{{ code }}</div>
                            <p>此驗證碼有效期為 5 分鐘。如果這不是您的帳號，請忽略此 E-Mail。</p>
                            <div class="note">
                                <strong>安全提示：</strong>請勿分享此驗證碼。Duotify 工作人員不會要求您提供此驗證碼。
                            </div>
                            <div class="footer">
                                <p>© 2025 Duotify. All rights reserved.</p>
                            </div>
                        </div>
                    </div>
                </div>
            </body>
            </html>
            """
            
            html_content = render_template_string(
                html_template,
                name=recipient_name,
                code=verification_code
            )
            
            msg = Message(
                subject='Duotify 帳號驗證碼',
                recipients=[recipient_email],
                html=html_content
            )
            
            mail.send(msg)
            return True
        except Exception as e:
            print(f"Error sending verification email: {str(e)}")
            return False
