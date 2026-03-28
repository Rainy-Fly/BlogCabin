from app import db


class InviteCode(db.Model):
    __tablename__ = 'invite_codes'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(8), unique=True, nullable=False)
    used = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    
    used_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    def __init__(self, code):
        self.code = code
    
    def __repr__(self):
        return f'<InviteCode {self.code}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'used': self.used,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M'),
            'used_by': self.used_by_user.username if self.used_by_user else None
        }
    
    @staticmethod
    def is_valid(code):
        invite = InviteCode.query.filter_by(code=code, used=False).first()
        return invite is not None
    
    @staticmethod
    def use_code(code, user_id):
        invite = InviteCode.query.filter_by(code=code, used=False).first()
        if invite:
            invite.used = True
            invite.used_by = user_id
            return True
        return False
