from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user
from app import db
from app.models.user import User
from app.models.invite_code import InviteCode

bp = Blueprint('auth', __name__)


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('blog.index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash('请输入用户名和密码', 'danger')
            return render_template('login.html')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'欢迎回来，{user.username}！', 'success')
            return redirect(next_page if next_page else url_for('blog.index'))
        else:
            flash('用户名或密码错误', 'danger')
    
    return render_template('login.html')


@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('blog.index'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        invite_code = request.form.get('invite_code', '').strip()
        
        if not username or not password or not invite_code:
            flash('请填写所有必填项', 'danger')
            return render_template('register.html')
        
        if User.query.filter_by(username=username).first():
            flash('用户名已存在', 'danger')
            return render_template('register.html')
        
        if not InviteCode.is_valid(invite_code):
            flash('邀请码无效或已被使用', 'danger')
            return render_template('register.html')
        
        try:
            new_user = User(username=username, password=password)
            db.session.add(new_user)
            db.session.flush()
            
            InviteCode.use_code(invite_code, new_user.id)
            db.session.commit()
            
            login_user(new_user)
            flash('注册成功！', 'success')
            return redirect(url_for('blog.index'))
        except Exception as e:
            db.session.rollback()
            flash('注册失败，请稍后重试', 'danger')
    
    return render_template('register.html')


@bp.route('/logout')
def logout():
    logout_user()
    flash('您已成功退出登录', 'info')
    return redirect(url_for('blog.index'))
