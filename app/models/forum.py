from app import db
from datetime import datetime


class Forum(db.Model):
    """论坛/聊天室模型"""
    __tablename__ = 'forums'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(500), nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    creator = db.relationship('User', backref='created_forums')
    messages = db.relationship('ForumMessage', backref='forum', lazy='dynamic',
                               cascade='all, delete-orphan',
                               order_by='ForumMessage.created_at.asc()')
    
    def __repr__(self):
        return f'<Forum {self.title}>'
    
    def get_last_message(self):
        """获取最后一条消息"""
        return self.messages.order_by(ForumMessage.created_at.desc()).first()
    
    def get_message_count(self):
        """获取消息总数"""
        return self.messages.count()


class ForumMessage(db.Model):
    """论坛消息模型"""
    __tablename__ = 'forum_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    forum_id = db.Column(db.Integer, db.ForeignKey('forums.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # 关系
    author = db.relationship('User', backref='forum_messages')
    
    def __repr__(self):
        return f'<ForumMessage {self.id}>'
