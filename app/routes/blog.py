from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user
import markdown
from app import db
from app.models.post import Post
from app.models.comment import Comment
from app.models.user import User

bp = Blueprint('blog', __name__)


@bp.route('/')
def index():
    return render_template('index.html')


@bp.route('/posts')
def posts():
    posts = Post.query.order_by(Post.create_time.desc()).all()
    return render_template('posts.html', posts=posts)


@bp.route('/post/<int:post_id>', methods=['GET', 'POST'])
def post_detail(post_id):
    post = Post.query.get_or_404(post_id)
    
    # 如果文章没有作者，自动关联到管理员
    if post.author_id is None:
        admin = User.query.filter_by(is_admin=True).first()
        if admin:
            post.author_id = admin.id
            db.session.commit()
    
    md = markdown.Markdown(extensions=['extra', 'codehilite', 'toc'])
    html_content = md.convert(post.content)
    
    if request.method == 'POST':
        if not current_user.is_authenticated:
            flash('请先登录后再发表评论', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        
        content = request.form.get('content', '').strip()
        if not content:
            flash('评论内容不能为空', 'danger')
            return redirect(url_for('blog.post_detail', post_id=post_id))
        
        try:
            comment = Comment(
                content=content,
                post_id=post_id,
                user_id=current_user.id
            )
            db.session.add(comment)
            db.session.commit()
            flash('评论发表成功', 'success')
            return redirect(url_for('blog.post_detail', post_id=post_id))
        except Exception as e:
            db.session.rollback()
            flash('评论发表失败，请稍后重试', 'danger')
    
    comments = post.comments.all()
    return render_template('post.html', post=post, html_content=html_content, comments=comments)
