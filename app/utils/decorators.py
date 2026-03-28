from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user


def login_required_redirect(f):
    """要求用户登录的装饰器，未登录则重定向到登录页面"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('请先登录以访问此页面', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """要求管理员权限的装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('请先登录', 'warning')
            return redirect(url_for('auth.login'))
        if not current_user.is_admin:
            flash('您没有权限访问此页面', 'danger')
            return redirect(url_for('blog.index'))
        return f(*args, **kwargs)
    return decorated_function
