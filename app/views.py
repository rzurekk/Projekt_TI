from flask_appbuilder import ModelView, BaseView, expose, has_access
from flask_appbuilder.models.sqla.interface import SQLAInterface
from flask_appbuilder.charts.views import GroupByChartView
from .models import Genre, Book, BookRental
from . import appbuilder, db
from sqlalchemy import func

class GenreModelView(ModelView):
    datamodel = SQLAInterface(Genre)
    list_columns = ["name"]


class BookModelView(ModelView):
    datamodel = SQLAInterface(Book)
    list_columns = [
        "title",
        "author",
        "genre",
        "status",
        "created_by",
        "created_on",
        "changed_by",
        "changed_on",
    ]
    search_columns = ["title", "author", "status"]
    show_columns = ["title", "author", "isbn", "genre", "status", "created_by", "created_on"]
    edit_columns = ["title", "author", "isbn", "genre", "status"]
    add_columns = ["title", "author", "isbn", "genre", "status"]


class BookRentalModelView(ModelView):
    datamodel = SQLAInterface(BookRental)
    list_columns = ["book", "user", "rental_date", "return_deadline", "is_returned"]
    add_columns = ["book", "user", "rental_date", "return_deadline", "is_returned"]
    edit_columns = ["book", "user", "rental_date", "return_deadline", "is_returned"]


class BookStatusChartView(GroupByChartView):
    datamodel = SQLAInterface(Book)
    chart_title = "Books by Status"
    
    label_columns = {
        "status": "Status książki",
        "id_count": "Liczba książek"
    }
    
    group_by_columns = ["status"]
    search_aggregate_fields = [("id", "count")]
    chart_type = "pie"

class LibraryDashboardView(BaseView):
    route_base = "/dashboard"
    @expose("/list/")
    @has_access
    def list(self):
        session = db.session
        totalBooks = session.query(func.count(Book.id)).scalar() or 0
        activeRentals = session.query(func.count(BookRental.id)).filter(BookRental.is_returned == False).scalar() or 0

        return self.render_template(
            "dashboard.html",
            total_books=totalBooks,
            active_rentals=activeRentals
        )


appbuilder.add_view(
    GenreModelView, "Genres", icon="fa-tags", category="Catalog"
)
appbuilder.add_view(
    BookModelView, "Books", icon="fa-book", category="Catalog"
)
appbuilder.add_view(
    BookRentalModelView, "Rentals", icon="fa-exchange", category="Rentals"
)
appbuilder.add_view(
    BookStatusChartView, "Book Status Chart", icon="fa-pie-chart", category="Analytics"
)

appbuilder.add_view(
    LibraryDashboardView, "Dashboard", icon="fa-dashboard", category="Analytics"
)
