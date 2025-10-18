from flask import Blueprint, render_template, redirect


# 提供前端頁面（入口網站）
web_bp = Blueprint('web', __name__)


@web_bp.route('/')
def home():
    # 目前以註冊頁作為入口
    return redirect('/register.html')


@web_bp.route('/register')
@web_bp.route('/register.html')
def register_page():
    return render_template('register.html')


@web_bp.route('/verify')
@web_bp.route('/verify.html')
def verify_page():
    return render_template('verify.html')


@web_bp.route('/login')
@web_bp.route('/login.html')
def login_page():
    return render_template('login.html')
