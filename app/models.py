from flask_appbuilder import Model
from flask_appbuilder.models.mixins import AuditMixin
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from flask_appbuilder.security.sqla.models import User

class Genre(Model):
    __tablename__ = "genre"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)

    def __repr__(self):
        return self.name


class Book(AuditMixin, Model):
    __tablename__ = "book"
    id = Column(Integer, primary_key=True)
    title = Column(String(150), nullable=False)
    author = Column(String(150), nullable=False)
    isbn = Column(String(30), unique=True, nullable=False)
    genre_id = Column(Integer, ForeignKey("genre.id"), nullable=False)
    genre = relationship("Genre")
    status = Column(String(20), default="Available")  # Available, Rented, Reserved

    def __repr__(self):
        return self.title


class BookRental(Model):
    __tablename__ = "book_rental"
    id = Column(Integer, primary_key=True)
    book_id = Column(Integer, ForeignKey("book.id"), nullable=False)
    book = relationship("Book")
    user_id = Column(Integer, ForeignKey("ab_user.id"), nullable=False)
    user = relationship(User)
    rental_date = Column(DateTime, nullable=False)
    return_deadline = Column(DateTime, nullable=False)
    is_returned = Column(Boolean, default=False)

    def __repr__(self):
        return f"{self.book.title} rented by {self.user.username}"
