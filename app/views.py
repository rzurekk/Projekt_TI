from flask_appbuilder import ModelView, BaseView, expose, has_access
from flask_appbuilder.models.sqla.interface import SQLAInterface
from flask_appbuilder.charts.views import GroupByChartView
from flask_babel import lazy_gettext as _
from flask import g, redirect, flash, request, url_for
from flask_appbuilder.models.sqla.filters import FilterEqualFunction
from flask_appbuilder.models.group import aggregate_count
from flask_appbuilder.actions import action
from .models import Genre, Book, BookRental, Renter, Author
from . import appbuilder, db
from sqlalchemy import func
from datetime import datetime

class GenreModelView(ModelView):
    datamodel = SQLAInterface(Genre)
    list_columns = ["name"]
    label_columns = {"name": _("Name")}


class AuthorModelView(ModelView):
    datamodel = SQLAInterface(Author)
    list_columns = ["name"]
    show_columns = ["name"]
    add_columns = ["name"]
    edit_columns = ["name"]
    label_columns = {"name": _("Name")}


class BookModelView(ModelView):
    datamodel = SQLAInterface(Book)
    list_columns = [
        "title",
        "authors",
        "isbn",
        "internal_id",
        "genre",
        "status",
        "created_by",
        "created_on",
        "changed_by",
        "changed_on",
    ]
    search_columns = ["title", "authors", "isbn", "internal_id", "status"]
    show_columns = ["title", "authors", "isbn", "internal_id", "genre", "status", "created_by", "created_on"]
    edit_columns = ["title", "authors", "isbn", "internal_id", "genre", "status"]
    add_columns = ["title", "authors", "isbn", "internal_id", "genre", "status"]
    label_columns = {
        "title": _("Title"),
        "authors": _("Authors"),
        "genre": _("Genre"),
        "status": _("Status"),
        "isbn": _("ISBN"),
        "internal_id": _("Internal Book ID"),
        "created_by": _("Created By"),
        "created_on": _("Created On"),
        "changed_by": _("Changed By"),
        "changed_on": _("Changed On"),
    }


class BookRentalModelView(ModelView):
    datamodel = SQLAInterface(BookRental)
    base_order = ("rental_date", "desc")
    list_columns = ["book", "renter", "rental_date", "return_deadline", "return_date"]
    add_columns = ["book", "renter", "rental_date", "return_deadline", "return_date"]
    edit_columns = ["book", "renter", "rental_date", "return_deadline", "return_date"]
    label_columns = {
        "book": _("Book"),
        "renter": _("Renter"),
        "rental_date": _("Rental Date"),
        "return_deadline": _("Return Deadline"),
        "return_date": _("Return Date"),
    }

    @action("return_book", _("Return Book"), _("Are you sure you want to return the selected book(s)?"), "fa-undo", single=True, multiple=True)
    def return_book(self, items):
        if not isinstance(items, list):
            items = [items]
        for item in items:
            if not item.return_date:
                item.return_date = datetime.now()
                item.book.status = "Available"
                db.session.add(item)
                db.session.add(item.book)
        db.session.commit()
        flash(_("Selected book(s) returned successfully."), "info")
        self.update_redirect()
        return redirect(self.get_redirect())


class BookStatusChartView(GroupByChartView):
    datamodel = SQLAInterface(Book)
    chart_title = _("Books by Status")
    chart_type = "pie"

    definitions = [
        {
            "label": _("Books by Status"),
            "group": "status",
            "series": [(aggregate_count, "id")],
        }
    ]

class LibraryDashboardView(BaseView):
    route_base = "/dashboard"
    @expose("/list/")
    @has_access
    def list(self):
        session = db.session
        totalBooks = session.query(func.count(Book.id)).scalar() or 0
        activeRentals = session.query(func.count(BookRental.id)).filter(BookRental.return_date == None).scalar() or 0

        return self.render_template(
            "dashboard.html",
            total_books=totalBooks,
            active_rentals=activeRentals
        )


class RenterModelView(ModelView):
    datamodel = SQLAInterface(Renter)
    list_columns = ["card_number", "first_name", "last_name", "email", "phone", "user"]
    show_columns = ["card_number", "first_name", "last_name", "email", "phone", "user"]
    add_columns = ["card_number", "first_name", "last_name", "email", "phone", "user"]
    edit_columns = ["card_number", "first_name", "last_name", "email", "phone", "user"]
    search_columns = ["card_number", "first_name", "last_name", "email"]
    label_columns = {
        "card_number": _("Card Number"),
        "first_name": _("First Name"),
        "last_name": _("Last Name"),
        "email": _("Email"),
        "phone": _("Phone"),
        "user": _("User Account"),
    }


def get_user():
    return g.user


def get_current_renter():
    if g.user:
        return db.session.query(Renter).filter(Renter.user_id == g.user.id).first()
    return None


class MyBookRentalModelView(ModelView):
    datamodel = SQLAInterface(BookRental)
    base_filters = [["renter", FilterEqualFunction, get_current_renter]]
    base_order = ("rental_date", "desc")
    list_columns = ["book", "rental_date", "return_deadline", "return_date"]
    show_columns = ["book", "rental_date", "return_deadline", "return_date"]
    add_columns = []
    edit_columns = []
    label_columns = {
        "book": _("Book"),
        "rental_date": _("Rental Date"),
        "return_deadline": _("Return Deadline"),
        "return_date": _("Return Date"),
    }


class BookLookupView(BaseView):
    route_base = "/booklookup"
    default_view = "search"

    @expose("/search/", methods=["GET", "POST"])
    @has_access
    def search(self):
        internal_id = request.args.get("internal_id") or request.form.get("internal_id")
        book = None
        active_rental = None

        if internal_id:
            internal_id = internal_id.strip()
            book = db.session.query(Book).filter_by(internal_id=internal_id).first()
            if book:
                active_rental = db.session.query(BookRental).filter_by(book_id=book.id, return_date=None).first()
            else:
                flash(_("Book with internal ID '%(id)s' not found.", id=internal_id), "danger")

        return self.render_template(
            "book_lookup.html",
            book=book,
            active_rental=active_rental,
            internal_id=internal_id
        )

    @expose("/return/<int:book_id>/", methods=["POST"])
    @has_access
    def return_book(self, book_id):
        book = db.session.query(Book).get(book_id)
        if book:
            active_rental = db.session.query(BookRental).filter_by(book_id=book.id, return_date=None).first()
            if active_rental:
                active_rental.return_date = datetime.now()
                book.status = "Available"
                db.session.add(active_rental)
                db.session.add(book)
                db.session.commit()
                flash(_("Book '%(title)s' successfully returned.", title=book.title), "success")
            else:
                flash(_("Book is not currently rented."), "warning")
            return redirect(url_for("BookLookupView.search", internal_id=book.internal_id))
        else:
            flash(_("Book not found."), "danger")
            return redirect(url_for("BookLookupView.search"))


class RenterLookupView(BaseView):
    route_base = "/renterlookup"
    default_view = "search"

    @expose("/search/", methods=["GET", "POST"])
    @has_access
    def search(self):
        card_number = request.args.get("card_number") or request.form.get("card_number")
        renter = None
        total_rented = 0
        not_returned = 0
        active_rentals = []
        has_overdue = False
        now = datetime.now()

        if card_number:
            card_number = card_number.strip()
            renter = db.session.query(Renter).filter_by(card_number=card_number).first()
            if renter:
                total_rented = db.session.query(func.count(BookRental.id)).filter_by(renter_id=renter.id).scalar() or 0
                active_rentals = db.session.query(BookRental).filter_by(renter_id=renter.id, return_date=None).all()
                not_returned = len(active_rentals)
                for rental in active_rentals:
                    if rental.return_deadline < now:
                        has_overdue = True
            else:
                flash(_("Renter with Card Number '%(card)s' not found.", card=card_number), "danger")

        return self.render_template(
            "renter_lookup.html",
            renter=renter,
            total_rented=total_rented,
            not_returned=not_returned,
            active_rentals=active_rentals,
            has_overdue=has_overdue,
            card_number=card_number,
            now=now
        )

    @expose("/return/<int:rental_id>/", methods=["POST"])
    @has_access
    def return_book(self, rental_id):
        rental = db.session.query(BookRental).get(rental_id)
        if rental:
            if not rental.return_date:
                rental.return_date = datetime.now()
                rental.book.status = "Available"
                db.session.add(rental)
                db.session.add(rental.book)
                db.session.commit()
                flash(_("Book '%(title)s' successfully returned.", title=rental.book.title), "success")
            else:
                flash(_("Book is already returned."), "info")
            return redirect(url_for("RenterLookupView.search", card_number=rental.renter.card_number))
        else:
            flash(_("Rental record not found."), "danger")
            return redirect(url_for("RenterLookupView.search"))


appbuilder.add_view(
    GenreModelView, "Genres", label=_("Genres"), icon="fa-tags", category="Catalog", category_label=_("Catalog")
)
appbuilder.add_view(
    AuthorModelView, "Authors", label=_("Authors"), icon="fa-user", category="Catalog", category_label=_("Catalog")
)
appbuilder.add_view(
    BookModelView, "Books", label=_("Books"), icon="fa-book", category="Catalog", category_label=_("Catalog")
)
appbuilder.add_view(
    BookLookupView, "Book Lookup", label=_("Book Lookup"), icon="fa-search", category="Catalog", category_label=_("Catalog")
)
appbuilder.add_view(
    RenterModelView, "Renters", label=_("Renters"), icon="fa-users", category="Renters", category_label=_("Renters")
)
appbuilder.add_view(
    RenterLookupView, "Renter Lookup", label=_("Renter Lookup"), icon="fa-user-circle", category="Renters", category_label=_("Renters")
)
appbuilder.add_view(
    BookRentalModelView, "Rentals", label=_("Rentals"), icon="fa-exchange", category="Rentals", category_label=_("Rentals")
)
appbuilder.add_view(
    MyBookRentalModelView, "My Rentals", label=_("My Rentals"), icon="fa-user", category="Rentals", category_label=_("Rentals")
)
appbuilder.add_view(
    BookStatusChartView, "Book Status Chart", label=_("Book Status Chart"), icon="fa-pie-chart", category="Analytics", category_label=_("Analytics")
)

appbuilder.add_view(
    LibraryDashboardView, "Dashboard", label=_("Dashboard"), icon="fa-dashboard", category="Analytics", category_label=_("Analytics")
)

