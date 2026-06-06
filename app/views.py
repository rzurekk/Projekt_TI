from flask_appbuilder import ModelView
from flask_appbuilder.models.sqla.interface import SQLAInterface
from flask_appbuilder.charts.views import GroupByChartView
from .models import Genre, Book, BookRental
from . import appbuilder, db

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
    label_columns = BookModelView.label_columns
    group_by_columns = ["status"]


# db.create_all() is handled by FAB if we follow standard patterns, 
# but for this script we can just let it be.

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
