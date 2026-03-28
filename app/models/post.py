from app import db


class Post(db.Model):
    __tablename__ = 'posts'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    create_time = db.Column(db.DateTime, default=db.func.current_timestamp())
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    comments = db.relationship('Comment', backref='post', lazy='dynamic',
                               cascade='all, delete-orphan',
                               order_by='Comment.create_time.desc()')
    author = db.relationship('User', back_populates='posts', lazy=True)
    
    def __init__(self, title, content, author_id=None):
        self.title = title
        self.content = content
        self.author_id = author_id
    
    def __repr__(self):
        return f'<Post {self.title}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'create_time': self.create_time.strftime('%Y-%m-%d %H:%M'),
            'author': self.author.username if self.author else '管理员'
        }
