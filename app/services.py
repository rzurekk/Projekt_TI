from datetime import datetime
from .models import BookRental

class RentalService:
    def __init__(self, session):
        """
        Dependency Injection: We inject the database session object at instantiation
        so the service layer is decoupled from global contexts or direct imports.
        """
        self.session = session

    def return_single(self, rental_id):
        """
        Returns a single book rental by its ID.
        """
        rental = self.session.query(BookRental).get(rental_id)
        if rental and not rental.return_date:
            rental.return_date = datetime.now()
            self.session.add(rental)
            self.session.commit()
            return rental
        return None

    def return_multiple(self, rentals):
        """
        Returns multiple book rentals.
        """
        returned_count = 0
        for rental in rentals:
            if not rental.return_date:
                rental.return_date = datetime.now()
                self.session.add(rental)
                returned_count += 1
        if returned_count > 0:
            self.session.commit()
        return returned_count

    def return_by_book_id(self, book_id):
        """
        Finds and returns the active rental of a book by its Book ID.
        """
        active_rental = self.session.query(BookRental).filter_by(book_id=book_id, return_date=None).first()
        if active_rental:
            active_rental.return_date = datetime.now()
            self.session.add(active_rental)
            self.session.commit()
            return active_rental
        return None
