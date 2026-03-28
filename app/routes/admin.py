from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from functools import wraps
import random
import string
from app import db
from app.models.post import Post
from app.models.invite_code import InviteCode

bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin:
            flash('您没有权限访问此页面', 'danger')
            return redirect(url_for('blog.index'))
        return f(*args, **kwargs)
    return decorated_function


def author_or_admin_required(f):
    """检查是否是文章作者或管理员"""
    @wraps(f)
    @login_required
    def decorated_function(post_id, *args, **kwargs):
        post = Post.query.get_or_404(post_id)
        if not current_user.is_admin and post.author_id != current_user.id:
            flash('您没有权限编辑此文章', 'danger')
            return redirect(url_for('blog.post_detail', post_id=post_id))
        return f(post_id, *args, **kwargs)
    return decorated_function


@bp.route('/admin')
@admin_required
def admin_dashboard():
    return redirect(url_for('admin.create_post'))


@bp.route('/admin/post/new', methods=['GET', 'POST'])
@login_required
def create_post():
    """所有登录用户都可以发布文章"""
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        
        if not title or not content:
            flash('标题和内容不能为空', 'danger')
            return render_template('admin.html')
        
        try:
            post = Post(title=title, content=content, author_id=current_user.id)
            db.session.add(post)
            db.session.commit()
            flash('文章发布成功', 'success')
            return redirect(url_for('blog.posts'))
        except Exception as e:
            db.session.rollback()
            flash('文章发布失败，请稍后重试', 'danger')
    
    return render_template('admin.html')


@bp.route('/admin/post/<int:post_id>/edit', methods=['GET', 'POST'])
@author_or_admin_required
def edit_post(post_id):
    """只有作者或管理员可以编辑"""
    post = Post.query.get_or_404(post_id)
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        
        if not title or not content:
            flash('标题和内容不能为空', 'danger')
            return render_template('admin.html', post=post)
        
        try:
            post.title = title
            post.content = content
            db.session.commit()
            flash('文章更新成功', 'success')
            return redirect(url_for('blog.post_detail', post_id=post_id))
        except Exception as e:
            db.session.rollback()
            flash('文章更新失败，请稍后重试', 'danger')
    
    return render_template('admin.html', post=post)


@bp.route('/admin/post/<int:post_id>/delete', methods=['POST'])
@author_or_admin_required
def delete_post(post_id):
    """只有作者或管理员可以删除"""
    post = Post.query.get_or_404(post_id)
    
    try:
        db.session.delete(post)
        db.session.commit()
        flash('文章删除成功', 'success')
    except Exception as e:
        db.session.rollback()
        flash('文章删除失败，请稍后重试', 'danger')
    
    return redirect(url_for('blog.index'))


@bp.route('/admin/invite/manage')
@admin_required
def invite_manage():
    invites = InviteCode.query.order_by(InviteCode.created_at.desc()).all()
    return render_template('invite_manage.html', invites=invites)


@bp.route('/admin/invite/generate/<int:count>')
@admin_required
def generate_invite(count):
    if count < 1 or count > 50:
        flash('一次最多生成50个邀请码', 'danger')
        return redirect(url_for('admin.invite_manage'))
    
    generated = 0
    for _ in range(count):
        code = _generate_unique_code()
        if code:
            invite = InviteCode(code=code)
            db.session.add(invite)
            generated += 1
    
    if generated > 0:
        try:
            db.session.commit()
            flash(f'成功生成 {generated} 个邀请码', 'success')
        except Exception as e:
            db.session.rollback()
            flash('邀请码生成失败', 'danger')
    else:
        flash('邀请码生成失败，请重试', 'danger')
    
    return redirect(url_for('admin.invite_manage'))


@bp.route('/admin/invite/<int:invite_id>/delete', methods=['POST'])
@admin_required
def delete_invite(invite_id):
    invite = InviteCode.query.get_or_404(invite_id)
    
    try:
        db.session.delete(invite)
        db.session.commit()
        flash('邀请码删除成功', 'success')
    except Exception as e:
        db.session.rollback()
        flash('邀请码删除失败', 'danger')
    
    return redirect(url_for('admin.invite_manage'))


def _generate_unique_code():
    max_attempts = 10
    for _ in range(max_attempts):
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        if not InviteCode.query.filter_by(code=code).first():
            return code
    return None
