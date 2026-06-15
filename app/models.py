from flask_appbuilder import Model
from flask_appbuilder.models.mixins import AuditMixin
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, Table, case, select, Float, func, MetaData
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property
from flask_appbuilder.security.sqla.models import User



class Genre(Model):
    __tablename__ = "genre"
    id = Column(Integer, primary_key=True)
    name = Column(String(50), unique=True, nullable=False)

    def __repr__(self):
        return self.name


class Author(Model):
    __tablename__ = "author"
    id = Column(Integer, primary_key=True)
    name = Column(String(150), unique=True, nullable=False)

    def __repr__(self):
        return self.name


book_author_association = Table(
    "book_author",
    Model.metadata,
    Column("book_id", Integer, ForeignKey("book.id"), primary_key=True),
    Column("author_id", Integer, ForeignKey("author.id"), primary_key=True),
)


class Book(AuditMixin, Model):
    __tablename__ = "book"
    id = Column(Integer, primary_key=True)
    title = Column(String(150), nullable=False)
    authors = relationship("Author", secondary=book_author_association, backref="books")
    isbn = Column(String(30), unique=True, nullable=False)
    internal_id = Column(String(50), unique=True, nullable=False)
    genre_id = Column(Integer, ForeignKey("genre.id"), nullable=False)
    genre = relationship("Genre")
    comment = Column(String(500), nullable=True)
    retired_at = Column(DateTime, nullable=True)
    rentals = relationship("BookRental", back_populates="book")

    @hybrid_property
    def status(self):
        if self.retired_at is not None:
            return "Retired"
        for rental in self.rentals:
            if rental.return_date is None:
                return "Rented"
        return "Available"

    @status.expression
    def status(cls):
        return case(
            (cls.retired_at != None, "Retired"),
            (
                select(BookRental.id)
                .where(BookRental.book_id == cls.id)
                .where(BookRental.return_date == None)
                .exists(),
                "Rented",
            ),
            else_="Available",
        )

    def __repr__(self):
        return self.internal_id


class BookRental(Model):
    __tablename__ = "book_rental"
    id = Column(Integer, primary_key=True)
    book_id = Column(Integer, ForeignKey("book.id"), nullable=False)
    book = relationship("Book", back_populates="rentals")
    renter_id = Column(Integer, ForeignKey("renter.id"), nullable=False)
    renter = relationship("Renter")
    rental_date = Column(DateTime, nullable=False)
    return_deadline = Column(DateTime, nullable=False)
    return_date = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"{self.book.title} rented by {self.renter.first_name} {self.renter.last_name}"


class Renter(Model):
    __tablename__ = "renter"
    id = Column(Integer, primary_key=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    phone = Column(String(20), nullable=True)
    card_number = Column(String(50), unique=True, nullable=False)
    user_id = Column(Integer, ForeignKey("ab_user.id"), nullable=True)
    user = relationship(User)

    def __repr__(self):
        return f"{self.first_name} {self.last_name} ({self.card_number})"




