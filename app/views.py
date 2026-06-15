from flask_appbuilder import ModelView, BaseView, expose, has_access
from flask_appbuilder.models.sqla.interface import SQLAInterface
from flask_appbuilder.charts.views import GroupByChartView
from flask_babel import lazy_gettext as _
from flask import g, redirect, flash, request, url_for
from flask_appbuilder.models.sqla.filters import FilterEqualFunction
from flask_appbuilder.models.group import aggregate_count
from flask_appbuilder.actions import action
from .models import Genre, Book, BookRental, Renter, Author
from .services import RentalService
from . import appbuilder, db
from sqlalchemy import func, case, Float
from datetime import datetime
from flask_appbuilder.models.sqla.filters import BaseFilter

class GenreModelView(ModelView):
    datamodel = SQLAInterface(Genre)
    list_title = _("List Genres")
    add_title = _("Add Genre")
    edit_title = _("Edit Genre")
    show_title = _("Show Genre")
    list_columns = ["name"]
    label_columns = {"name": _("Name")}


class AuthorModelView(ModelView):
    datamodel = SQLAInterface(Author)
    list_title = _("List Authors")
    add_title = _("Add Author")
    edit_title = _("Edit Author")
    show_title = _("Show Author")
    list_columns = ["name"]
    show_columns = ["name"]
    add_columns = ["name"]
    edit_columns = ["name"]
    label_columns = {"name": _("Name")}


class BookModelView(ModelView):
    datamodel = SQLAInterface(Book)
    list_title = _("List Books")
    add_title = _("Add Book")
    edit_title = _("Edit Book")
    show_title = _("Show Book")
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
    search_columns = ["title", "authors", "isbn", "internal_id"]
    show_columns = ["title", "authors", "isbn", "internal_id", "genre", "status", "created_by", "created_on"]
    edit_columns = ["title", "authors", "isbn", "internal_id", "genre", "comment", "retired_at"]
    add_columns = ["title", "authors", "isbn", "internal_id", "genre", "comment", "retired_at"]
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
        "comment": _("Comment"),
        "retired_at": _("Retired At"),
    }


class BaseBookRentalModelView(ModelView):
    datamodel = SQLAInterface(BookRental)
    show_template = "rental_show.html"

    @expose("/return/<int:pk>/", methods=["GET", "POST"])
    @has_access
    def return_single_book(self, pk):
        rental_service = RentalService(db.session)
        rental = rental_service.return_single(pk)
        if rental:
            flash(_("Book '%(title)s' successfully returned.", title=rental.book.title), "success")
        else:
            flash(_("Rental not found or already returned."), "warning")
        return redirect(request.referrer or self.get_redirect())

    @action("return_book", _("Return Book"), _("Are you sure you want to return the selected book(s)?"), "fa-undo", single=True, multiple=True)
    def return_book(self, items):
        if not isinstance(items, list):
            items = [items]
        rental_service = RentalService(db.session)
        returned_count = rental_service.return_multiple(items)
        flash(_("Selected book(s) returned successfully."), "info")
        self.update_redirect()
        return redirect(self.get_redirect())


class BookRentalModelView(BaseBookRentalModelView):
    list_title = _("List Rentals")
    add_title = _("Add Rental")
    edit_title = _("Edit Rental")
    show_title = _("Show Rental")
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


class FilterOverdue(BaseFilter):
    name = "Overdue Rentals"
    arg_name = "overdue"

    def apply(self, query, value):
        from datetime import datetime
        return query.filter(
            self.model.return_date == None,
            self.model.return_deadline < datetime.now()
        )


class OverdueBookRentalModelView(BaseBookRentalModelView):
    list_title = _("List Overdue Rentals")
    show_title = _("Show Overdue Rental")
    base_filters = [["id", FilterOverdue, ""]]
    base_order = ("return_deadline", "asc")
    list_columns = ["book", "renter", "rental_date", "return_deadline"]
    add_columns = []
    edit_columns = []
    label_columns = {
        "book": _("Book"),
        "renter": _("Renter"),
        "rental_date": _("Rental Date"),
        "return_deadline": _("Return Deadline"),
    }


class ActiveBookRentalModelView(BaseBookRentalModelView):
    list_title = _("List Active Rentals")
    show_title = _("Show Active Rental")
    base_filters = [["return_date", FilterEqualFunction, lambda: None]]
    base_order = ("rental_date", "desc")
    list_columns = ["book", "renter", "rental_date", "return_deadline"]
    add_columns = []
    edit_columns = []
    label_columns = {
        "book": _("Book"),
        "renter": _("Renter"),
        "rental_date": _("Rental Date"),
        "return_deadline": _("Return Deadline"),
    }





class BookStatusChartView(GroupByChartView):
    datamodel = SQLAInterface(Book)
    chart_title = _("Books by Status")
    chart_type = "PieChart"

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
        overdueRentals = session.query(func.count(BookRental.id)).filter(BookRental.return_date == None, BookRental.return_deadline < datetime.now()).scalar() or 0
        retiredBooks = session.query(func.count(Book.id)).filter(Book.retired_at != None).scalar() or 0

        # Query top 10 most borrowed books
        most_borrowed = (
            session.query(Book.title, func.count(BookRental.id).label("rent_count"))
            .join(BookRental, BookRental.book_id == Book.id)
            .group_by(Book.id, Book.title)
            .order_by(func.count(BookRental.id).desc())
            .limit(10)
            .all()
        )

        # Query top 10 renters with active rentals
        top_renters = (
            session.query(Renter.first_name, Renter.last_name, Renter.card_number, func.count(BookRental.id).label("active_count"))
            .join(BookRental, BookRental.renter_id == Renter.id)
            .filter(BookRental.return_date == None)
            .group_by(Renter.id, Renter.first_name, Renter.last_name, Renter.card_number)
            .order_by(func.count(BookRental.id).desc())
            .limit(10)
            .all()
        )

        # Query 1: Books currently rented out as to the proportion of how many of them we have
        active_rental_exists = (
            session.query(BookRental.id)
            .filter(BookRental.book_id == Book.id, BookRental.return_date == None)
        ).exists()

        rented_proportion = (
            session.query(
                Book.title,
                func.count(Book.id).label("total_copies"),
                func.sum(case((active_rental_exists, 1), else_=0)).label("rented_copies")
            )
            .group_by(Book.title)
            .having(func.sum(case((active_rental_exists, 1), else_=0)) > 0)
            .order_by(func.sum(case((active_rental_exists, 1), else_=0)).desc())
            .limit(10)
            .all()
        )

        # Query 2: List of people with overdue books sorted by overdue count
        overdue_people = (
            session.query(
                Renter.first_name,
                Renter.last_name,
                Renter.card_number,
                func.count(BookRental.id).label("overdue_count")
            )
            .join(BookRental, BookRental.renter_id == Renter.id)
            .filter(BookRental.return_date == None, BookRental.return_deadline < datetime.now())
            .group_by(Renter.id, Renter.first_name, Renter.last_name, Renter.card_number)
            .order_by(func.count(BookRental.id).desc())
            .limit(10)
            .all()
        )

        return self.render_template(
            "dashboard.html",
            app_name=appbuilder.app_name,
            total_books=totalBooks,
            active_rentals=activeRentals,
            overdue_rentals=overdueRentals,
            retired_books=retiredBooks,
            most_borrowed=most_borrowed,
            top_renters=top_renters,
            rented_proportion=rented_proportion,
            overdue_people=overdue_people
        )

    @expose("/utilization/")
    @has_access
    def utilization(self):
        session = db.session
        search_query = request.args.get("search", "").strip()
        sort_by = request.args.get("sort", "title")
        order = request.args.get("order", "asc")
        page = int(request.args.get("page", 1))
        per_page = 10

        # Subquery for active rentals check
        active_rental_exists = (
            session.query(BookRental.id)
            .filter(BookRental.book_id == Book.id, BookRental.return_date == None)
        ).exists()

        # Build base query
        q = session.query(
            Book.title.label("title"),
            func.count(Book.id).label("total_copies"),
            func.sum(case((active_rental_exists, 1), else_=0)).label("rented_copies")
        ).group_by(Book.title)

        # Apply search filter
        if search_query:
            q = q.filter(Book.title.ilike(f"%{search_query}%"))

        # Apply sorting
        if sort_by == "rented_copies":
            q = q.order_by(func.sum(case((active_rental_exists, 1), else_=0)).desc() if order == "desc" else func.sum(case((active_rental_exists, 1), else_=0)).asc())
        elif sort_by == "total_copies":
            q = q.order_by(func.count(Book.id).desc() if order == "desc" else func.count(Book.id).asc())
        elif sort_by == "utilization":
            util_expr = func.cast(func.sum(case((active_rental_exists, 1), else_=0)), Float) / func.count(Book.id)
            q = q.order_by(util_expr.desc() if order == "desc" else util_expr.asc())
        else:  # default to title
            q = q.order_by(Book.title.desc() if order == "desc" else Book.title.asc())

        # Count total items for pagination
        total_items = q.count()
        total_pages = (total_items + per_page - 1) // per_page

        # Fetch page items
        items = q.offset((page - 1) * per_page).limit(per_page).all()

        return self.render_template(
            "utilization.html",
            app_name=appbuilder.app_name,
            items=items,
            search_query=search_query,
            sort_by=sort_by,
            order=order,
            page=page,
            total_pages=total_pages,
            total_items=total_items
        )

    @expose("/overdue_renters/")
    @has_access
    def overdue_renters(self):
        session = db.session
        search_query = request.args.get("search", "").strip()
        sort_by = request.args.get("sort", "overdue_count")
        order = request.args.get("order", "desc")
        page = int(request.args.get("page", 1))
        per_page = 10

        # Build base query
        q = (
            session.query(
                Renter.first_name.label("first_name"),
                Renter.last_name.label("last_name"),
                Renter.card_number.label("card_number"),
                func.count(BookRental.id).label("overdue_count")
            )
            .join(BookRental, BookRental.renter_id == Renter.id)
            .filter(BookRental.return_date == None, BookRental.return_deadline < datetime.now())
            .group_by(Renter.id, Renter.first_name, Renter.last_name, Renter.card_number)
        )

        # Apply search filter
        if search_query:
            q = q.filter(
                (Renter.first_name.ilike(f"%{search_query}%")) |
                (Renter.last_name.ilike(f"%{search_query}%")) |
                (Renter.card_number.ilike(f"%{search_query}%"))
            )

        # Apply sorting
        if sort_by == "first_name" or sort_by == "name":
            q = q.order_by(Renter.first_name.desc() if order == "desc" else Renter.first_name.asc(), Renter.last_name.desc() if order == "desc" else Renter.last_name.asc())
        elif sort_by == "card_number":
            q = q.order_by(Renter.card_number.desc() if order == "desc" else Renter.card_number.asc())
        else:  # default to overdue_count
            q = q.order_by(func.count(BookRental.id).desc() if order == "desc" else func.count(BookRental.id).asc())

        # Count total items for pagination
        total_items = q.count()
        total_pages = (total_items + per_page - 1) // per_page

        # Fetch page items
        items = q.offset((page - 1) * per_page).limit(per_page).all()

        return self.render_template(
            "overdue_renters.html",
            app_name=appbuilder.app_name,
            items=items,
            search_query=search_query,
            sort_by=sort_by,
            order=order,
            page=page,
            total_pages=total_pages,
            total_items=total_items
        )


class RenterModelView(ModelView):
    datamodel = SQLAInterface(Renter)
    list_title = _("List Renters")
    add_title = _("Add Renter")
    edit_title = _("Edit Renter")
    show_title = _("Show Renter")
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
    list_title = _("List My Rentals")
    show_title = _("Show My Rental")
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


class RenterDashboardView(BaseView):
    route_base = "/renter_dashboard"
    default_view = "dashboard"

    @expose("/dashboard/")
    @has_access
    def dashboard(self):
        renter = get_current_renter()
        if not renter:
            flash(_("You do not have a Renter profile linked to your user account."), "danger")
            return self.render_template("renter_dashboard_empty.html")

        session = db.session
        now = datetime.now()

        # Query metrics
        total_rented = session.query(func.count(BookRental.id)).filter_by(renter_id=renter.id).scalar() or 0
        active_rentals = session.query(BookRental).filter_by(renter_id=renter.id, return_date=None).all()
        not_returned = len(active_rentals)

        has_overdue = False
        for rental in active_rentals:
            if rental.return_deadline < now:
                has_overdue = True

        # Query all past rentals (returned)
        past_rentals = (
            session.query(BookRental)
            .filter(BookRental.renter_id == renter.id, BookRental.return_date != None)
            .order_by(BookRental.return_date.desc())
            .all()
        )

        return self.render_template(
            "renter_dashboard.html",
            renter=renter,
            total_rented=total_rented,
            not_returned=not_returned,
            active_rentals=active_rentals,
            past_rentals=past_rentals,
            has_overdue=has_overdue,
            now=now
        )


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
            rental_service = RentalService(db.session)
            active_rental = rental_service.return_by_book_id(book.id)
            if active_rental:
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
            rental_service = RentalService(db.session)
            returned = rental_service.return_single(rental.id)
            if returned:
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
    ActiveBookRentalModelView, "Active Rentals", label=_("Active Rentals"), icon="fa-tasks", category="Rentals", category_label=_("Rentals")
)
appbuilder.add_view(
    OverdueBookRentalModelView, "Overdue Rentals", label=_("Overdue Rentals"), icon="fa-exclamation-triangle", category="Rentals", category_label=_("Rentals")
)
appbuilder.add_view(
    RenterDashboardView, "My Rentals", label=_("My Dashboard"), icon="fa-dashboard", category="Rentals", category_label=_("Rentals")
)
appbuilder.add_link(
    "Stock Utilization",
    href="/dashboard/utilization/",
    icon="fa-pie-chart",
    category="Analytics",
    category_label=_("Analytics")
)
appbuilder.add_link(
    "Overdue Renters",
    href="/dashboard/overdue_renters/",
    icon="fa-exclamation-circle",
    category="Rentals",
    category_label=_("Rentals")
)
appbuilder.add_view(
    BookStatusChartView, "Book Status Chart", label=_("Book Status Chart"), icon="fa-bar-chart", category="Analytics", category_label=_("Analytics")
)

appbuilder.add_view(
    LibraryDashboardView, "Dashboard", label=_("Dashboard"), icon="fa-dashboard", category="Analytics", category_label=_("Analytics")
)

