from flask_login import UserMixin
from app import db, login_manager


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    # 新增字段
    avatar = db.Column(db.String(200), nullable=True)
    signature = db.Column(db.String(200), nullable=True, default='这个人很懒，还没有设置签名~')
    
    comments = db.relationship('Comment', backref='author', lazy='dynamic',
                               cascade='all, delete-orphan')
    used_invite_code = db.relationship('InviteCode', backref='used_by_user',
                                       uselist=False, foreign_keys='InviteCode.used_by')
    posts = db.relationship('Post', back_populates='author', lazy='dynamic')
    todos = db.relationship('Todo', backref='user', lazy='dynamic',
                           cascade='all, delete-orphan',
                           order_by='Todo.created_at.desc()')
    
    def __init__(self, username, password, is_admin=False):
        self.username = username
        self.password = password
        self.is_admin = is_admin
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def check_password(self, password):
        return self.password == password
    
    def get_avatar_url(self):
        if self.avatar:
            return self.avatar
        return '/static/images/default-avatar.png'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
