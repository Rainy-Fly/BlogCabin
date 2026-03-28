from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.forum import Forum, ForumMessage
from app.models.user import User

bp = Blueprint('forum', __name__)


@bp.route('/forum')
def forum_list():
    """论坛列表页"""
    forums = Forum.query.order_by(Forum.updated_at.desc()).all()
    return render_template('forum_list.html', forums=forums)


@bp.route('/forum/create', methods=['POST'])
@login_required
def create_forum():
    """创建新论坛"""
    title = request.form.get('title', '').strip()
    description = request.form.get('description', '').strip()
    
    if not title:
        flash('论坛标题不能为空', 'danger')
        return redirect(url_for('forum.forum_list'))
    
    try:
        forum = Forum(
            title=title,
            description=description,
            created_by=current_user.id
        )
        db.session.add(forum)
        db.session.commit()
        flash('论坛创建成功', 'success')
        return redirect(url_for('forum.forum_detail', forum_id=forum.id))
    except Exception as e:
        db.session.rollback()
        flash('论坛创建失败，请稍后重试', 'danger')
        return redirect(url_for('forum.forum_list'))


@bp.route('/forum/<int:forum_id>')
def forum_detail(forum_id):
    """论坛详情页（聊天界面）"""
    forum = Forum.query.get_or_404(forum_id)
    messages = forum.messages.all()
    return render_template('forum_detail.html', forum=forum, messages=messages)


@bp.route('/forum/<int:forum_id>/message', methods=['POST'])
@login_required
def send_message(forum_id):
    """发送消息"""
    forum = Forum.query.get_or_404(forum_id)
    content = request.form.get('content', '').strip()
    
    if not content:
        flash('消息内容不能为空', 'danger')
        return redirect(url_for('forum.forum_detail', forum_id=forum_id))
    
    try:
        message = ForumMessage(
            forum_id=forum_id,
            user_id=current_user.id,
            content=content
        )
        db.session.add(message)
        
        # 更新论坛最后更新时间
        forum.updated_at = db.func.current_timestamp()
        
        db.session.commit()
        return redirect(url_for('forum.forum_detail', forum_id=forum_id))
    except Exception as e:
        db.session.rollback()
        flash('消息发送失败，请稍后重试', 'danger')
        return redirect(url_for('forum.forum_detail', forum_id=forum_id))


@bp.route('/forum/<int:forum_id>/delete', methods=['POST'])
@login_required
def delete_forum(forum_id):
    """删除论坛（只有创建者或管理员可以删除）"""
    forum = Forum.query.get_or_404(forum_id)
    
    if not current_user.is_admin and forum.created_by != current_user.id:
        flash('您没有权限删除此论坛', 'danger')
        return redirect(url_for('forum.forum_list'))
    
    try:
        db.session.delete(forum)
        db.session.commit()
        flash('论坛删除成功', 'success')
    except Exception as e:
        db.session.rollback()
        flash('论坛删除失败，请稍后重试', 'danger')
    
    return redirect(url_for('forum.forum_list'))
