from app import db


class Todo(db.Model):
    __tablename__ = 'todos'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.String(500), nullable=False)
    is_completed = db.Column(db.Boolean, default=False)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    completed_at = db.Column(db.DateTime, nullable=True)
    
    def __init__(self, user_id, content, sort_order=0):
        self.user_id = user_id
        self.content = content
        self.sort_order = sort_order
    
    def __repr__(self):
        return f'<Todo {self.content[:20]}...>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'content': self.content,
            'is_completed': self.is_completed,
            'sort_order': self.sort_order,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None,
            'completed_at': self.completed_at.strftime('%Y-%m-%d %H:%M') if self.completed_at else None
        }
    
    def toggle_complete(self):
        self.is_completed = not self.is_completed
        if self.is_completed:
            self.completed_at = db.func.current_timestamp()
        else:
            self.completed_at = None
