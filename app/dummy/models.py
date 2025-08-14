from app.extensions import db
from app.models import BaseModel


class Item(BaseModel):
    __tablename__ = 'items'

    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)

    def to_dict(self):
        data = super().to_dict()
        data.update({
            'name': self.name,
            'description': self.description,
            'is_active': self.is_active
        })
        return data

    def __repr__(self):
        return f'<Item {self.name}>'