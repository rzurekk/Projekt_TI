import logging
import random
from datetime import datetime, timedelta
from faker import Faker
from app import app, db, appbuilder
from app.models import Genre, Book, BookRental, Renter, Author

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("seed_data")

fake = Faker()

from flask import g

def seed_data():
    with app.app_context():
        logger.info("Starting database seeding...")

        # Get default user for audit fields (AuditMixin requires created_by/changed_by)
        admin_user = db.session.query(appbuilder.sm.user_model).first()
        g.user = admin_user

        # 1. Seed Genres
        genre_names = ["Science Fiction", "Biography", "Fantasy", "Mystery", "History", "Classics", "Poetry"]
        genres = []
        for name in genre_names:
            genre = db.session.query(Genre).filter_by(name=name).first()
            if not genre:
                genre = Genre(name=name)
                db.session.add(genre)
                logger.info(f"Added genre: {name}")
            genres.append(genre)
        db.session.commit()

        # Refresh genres from DB
        genres = db.session.query(Genre).all()

        # 1.5 Seed Authors
        author_count = db.session.query(Author).count()
        if author_count < 15:
            authors_needed = 15 - author_count
            logger.info(f"Seeding {authors_needed} authors...")
            for _ in range(authors_needed):
                author = Author(name=fake.name())
                db.session.add(author)
            db.session.commit()

        # Refresh all authors from DB
        all_authors = db.session.query(Author).all()

        # 2. Seed Books
        book_count = db.session.query(Book).count()

        if book_count < 50:
            books_needed = 50 - book_count
            logger.info(f"Seeding {books_needed} books...")
            for i in range(books_needed):
                title = fake.sentence(nb_words=random.randint(2, 5)).rstrip(".")
                isbn = fake.isbn13()
                internal_id = f"LIB-{100000 + book_count + i}"
                genre = random.choice(genres)
                book_authors = random.sample(all_authors, k=random.randint(1, 3))
                book = Book(
                    title=title,
                    authors=book_authors,
                    isbn=isbn,
                    internal_id=internal_id,
                    genre=genre,
                    status="Available",
                    created_by=admin_user,
                    changed_by=admin_user
                )
                db.session.add(book)
            db.session.commit()
            logger.info("Books seeded successfully.")

        # Refresh all books from DB
        all_books = db.session.query(Book).all()

        # 3. Find Renter Role
        renter_role = appbuilder.sm.find_role("Renter")
        if not renter_role:
            logger.error("Renter role not found. Please run init.sh first!")
            return

        # 4. Seed 10 Renters
        logger.info("Seeding 10 Renters...")
        renters = []
        for i in range(10):
            first_name = fake.first_name()
            last_name = fake.last_name()
            email = fake.unique.email()
            phone = fake.phone_number()
            username = f"renter_{i+1}_{fake.user_name()}"[:30]  # Keep username unique and within length limits

            # Create standard User account for portal access
            user = appbuilder.sm.add_user(
                username=username,
                first_name=first_name,
                last_name=last_name,
                email=email,
                role=renter_role,
                password="password123"
            )

            if not user:
                logger.error(f"Failed to create user account for {username}")
                continue

            card_number = f"CARD-{200000 + i + 1}"
            # Create Renter record
            renter = Renter(
                first_name=first_name,
                last_name=last_name,
                email=email,
                phone=phone,
                card_number=card_number,
                user=user
            )
            db.session.add(renter)
            renters.append(renter)
        db.session.commit()

        # 5. Seed rentals for each renter
        logger.info("Seeding rentals for renters...")
        actively_rented_books = set()

        for renter in renters:
            # Decide if this renter returned all of their books
            # Some will return all (returned_all = True), some will not (returned_all = False)
            returned_all = random.choice([True, False])
            
            # Generate between 1 and 15 rentals
            num_rentals = random.randint(1, 15)
            logger.info(f"Creating {num_rentals} rentals for renter '{renter.first_name} {renter.last_name}' (Returned all: {returned_all})")

            for r_idx in range(num_rentals):
                # Select a book that isn't currently actively rented
                available_books = [b for b in all_books if b.id not in actively_rented_books]
                if not available_books:
                    break
                book = random.choice(available_books)

                # Determine if this specific rental is returned
                if returned_all:
                    is_returned = True
                else:
                    # If they didn't return all, make at least one rental active
                    if r_idx == 0:
                        is_returned = False
                    else:
                        is_returned = random.choice([True, False])

                # Generate dates in the past
                days_ago = random.randint(5, 60)
                rental_date = datetime.now() - timedelta(days=days_ago)
                return_deadline = rental_date + timedelta(days=14)

                if is_returned:
                    return_date = rental_date + timedelta(days=random.randint(1, 13))
                else:
                    return_date = None

                rental = BookRental(
                    book=book,
                    renter=renter,
                    rental_date=rental_date,
                    return_deadline=return_deadline,
                    return_date=return_date
                )
                db.session.add(rental)

                if not return_date:
                    actively_rented_books.add(book.id)
                    book.status = "Rented"
                else:
                    # If it is returned and wasn't marked rented by another active rental
                    if book.id not in actively_rented_books:
                        book.status = "Available"

        db.session.commit()
        logger.info("Database seeding completed successfully.")

if __name__ == "__main__":
    seed_data()
