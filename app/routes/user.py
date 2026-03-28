from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models import User, Todo, Post
from app.utils.decorators import login_required_redirect
import os
import uuid
from werkzeug.utils import secure_filename

bp = Blueprint('user', __name__)

ALLOWED_AVATAR_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
MAX_AVATAR_SIZE = 2 * 1024 * 1024  # 2MB


def allowed_avatar_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_AVATAR_EXTENSIONS


@bp.route('/user')
@login_required_redirect
def profile():
    """用户个人主页（带待办事项）"""
    todos = Todo.query.filter_by(user_id=current_user.id).order_by(Todo.sort_order.asc(), Todo.created_at.desc()).all()
    return render_template('user.html', user=current_user, todos=todos, is_own_profile=True)


@bp.route('/user/<int:user_id>')
def public_profile(user_id):
    """公开的用户资料页面（不带待办事项）"""
    user = User.query.get_or_404(user_id)
    
    # 如果是访问自己的页面，重定向到个人主页
    if current_user.is_authenticated and current_user.id == user_id:
        return redirect(url_for('user.profile'))
    
    # 获取用户的文章列表
    posts = user.posts.order_by(Post.create_time.desc()).limit(10).all()
    
    return render_template('user_public.html', user=user, posts=posts)


@bp.route('/user/avatar', methods=['POST'])
@login_required_redirect
def upload_avatar():
    """上传头像"""
    if 'avatar' not in request.files:
        flash('没有选择文件', 'danger')
        return redirect(url_for('user.profile'))
    
    file = request.files['avatar']
    if file.filename == '':
        flash('没有选择文件', 'danger')
        return redirect(url_for('user.profile'))
    
    if file and allowed_avatar_file(file.filename):
        # 检查文件大小
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > MAX_AVATAR_SIZE:
            flash('头像文件大小不能超过2MB', 'danger')
            return redirect(url_for('user.profile'))
        
        # 生成唯一文件名
        ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"avatar_{current_user.id}_{uuid.uuid4().hex[:8]}.{ext}"
        
        # 确保上传目录存在
        upload_folder = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'static', 'uploads', 'avatars')
        os.makedirs(upload_folder, exist_ok=True)
        
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)
        
        # 删除旧头像
        if current_user.avatar:
            old_avatar_path = os.path.join(upload_folder, os.path.basename(current_user.avatar))
            if os.path.exists(old_avatar_path):
                try:
                    os.remove(old_avatar_path)
                except:
                    pass
        
        # 更新用户头像
        current_user.avatar = f'/static/uploads/avatars/{filename}'
        db.session.commit()
        
        flash('头像上传成功', 'success')
    else:
        flash('不支持的文件格式，请上传 png, jpg, jpeg, gif 或 webp 格式的图片', 'danger')
    
    return redirect(url_for('user.profile'))


@bp.route('/user/signature', methods=['POST'])
@login_required_redirect
def update_signature():
    """更新签名"""
    signature = request.form.get('signature', '').strip()
    
    if len(signature) > 200:
        flash('签名不能超过200个字符', 'danger')
        return redirect(url_for('user.profile'))
    
    current_user.signature = signature if signature else '这个人很懒，还没有设置签名~'
    db.session.commit()
    
    flash('签名更新成功', 'success')
    return redirect(url_for('user.profile'))


# ==================== 待办事项 API ====================

@bp.route('/api/todos', methods=['GET'])
@login_required_redirect
def get_todos():
    """获取用户的所有待办事项"""
    todos = Todo.query.filter_by(user_id=current_user.id).order_by(Todo.sort_order.asc(), Todo.created_at.desc()).all()
    return jsonify({
        'success': True,
        'todos': [todo.to_dict() for todo in todos]
    })


@bp.route('/api/todos', methods=['POST'])
@login_required_redirect
def create_todo():
    """创建新的待办事项"""
    data = request.get_json()
    content = data.get('content', '').strip()
    
    if not content:
        return jsonify({'success': False, 'message': '待办内容不能为空'}), 400
    
    if len(content) > 500:
        return jsonify({'success': False, 'message': '待办内容不能超过500个字符'}), 400
    
    # 获取当前最大排序值
    max_order = db.session.query(db.func.max(Todo.sort_order)).filter_by(user_id=current_user.id).scalar() or 0
    
    todo = Todo(
        user_id=current_user.id,
        content=content,
        sort_order=max_order + 1
    )
    db.session.add(todo)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '待办事项创建成功',
        'todo': todo.to_dict()
    })


@bp.route('/api/todos/<int:todo_id>', methods=['PUT'])
@login_required_redirect
def update_todo(todo_id):
    """更新待办事项内容"""
    todo = Todo.query.filter_by(id=todo_id, user_id=current_user.id).first_or_404()
    
    data = request.get_json()
    content = data.get('content', '').strip()
    
    if not content:
        return jsonify({'success': False, 'message': '待办内容不能为空'}), 400
    
    if len(content) > 500:
        return jsonify({'success': False, 'message': '待办内容不能超过500个字符'}), 400
    
    todo.content = content
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '待办事项更新成功',
        'todo': todo.to_dict()
    })


@bp.route('/api/todos/<int:todo_id>/toggle', methods=['POST'])
@login_required_redirect
def toggle_todo(todo_id):
    """切换待办事项完成状态"""
    todo = Todo.query.filter_by(id=todo_id, user_id=current_user.id).first_or_404()
    
    todo.toggle_complete()
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '待办事项状态已更新',
        'todo': todo.to_dict()
    })


@bp.route('/api/todos/<int:todo_id>', methods=['DELETE'])
@login_required_redirect
def delete_todo(todo_id):
    """删除待办事项"""
    todo = Todo.query.filter_by(id=todo_id, user_id=current_user.id).first_or_404()
    
    db.session.delete(todo)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '待办事项已删除'
    })


@bp.route('/api/todos/reorder', methods=['POST'])
@login_required_redirect
def reorder_todos():
    """重新排序待办事项"""
    data = request.get_json()
    todo_ids = data.get('todo_ids', [])
    
    if not todo_ids:
        return jsonify({'success': False, 'message': '无效的排序数据'}), 400
    
    # 验证所有待办事项都属于当前用户
    todos = Todo.query.filter(Todo.id.in_(todo_ids), Todo.user_id == current_user.id).all()
    if len(todos) != len(todo_ids):
        return jsonify({'success': False, 'message': '无效的待办事项ID'}), 400
    
    # 更新排序
    for index, todo_id in enumerate(todo_ids):
        todo = next((t for t in todos if t.id == todo_id), None)
        if todo:
            todo.sort_order = index
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': '排序已更新'
    })
