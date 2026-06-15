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

        # 1. Define classic books library
        classic_books_data = [
            {"title": "The Hobbit", "author": "J.R.R. Tolkien", "genre": "Fantasy"},
            {"title": "The Lord of the Rings", "author": "J.R.R. Tolkien", "genre": "Fantasy"},
            {"title": "To Kill a Mockingbird", "author": "Harper Lee", "genre": "Classics"},
            {"title": "1984", "author": "George Orwell", "genre": "Science Fiction"},
            {"title": "Animal Farm", "author": "George Orwell", "genre": "Classics"},
            {"title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "genre": "Classics"},
            {"title": "The Catcher in the Rye", "author": "J.D. Salinger", "genre": "Classics"},
            {"title": "One Hundred Years of Solitude", "author": "Gabriel García Márquez", "genre": "Fantasy"},
            {"title": "A Brief History of Time", "author": "Stephen Hawking", "genre": "Biography"},
            {"title": "The Diary of a Young Girl", "author": "Anne Frank", "genre": "Biography"},
            {"title": "Pride and Prejudice", "author": "Jane Austen", "genre": "Classics"},
            {"title": "The Sherlock Holmes Chronicles", "author": "Arthur Conan Doyle", "genre": "Mystery"},
            {"title": "Murder on the Orient Express", "author": "Agatha Christie", "genre": "Mystery"},
            {"title": "The Silent Patient", "author": "Alex Michaelides", "genre": "Mystery"},
            {"title": "Sapiens: A Brief History of Humankind", "author": "Yuval Noah Harari", "genre": "History"},
        ]

        # 2. Seed Genres & Authors from our classic list
        for item in classic_books_data:
            # Genre
            genre = db.session.query(Genre).filter_by(name=item["genre"]).first()
            if not genre:
                genre = Genre(name=item["genre"])
                db.session.add(genre)
            # Author
            author = db.session.query(Author).filter_by(name=item["author"]).first()
            if not author:
                author = Author(name=item["author"])
                db.session.add(author)
        db.session.commit()

        # 3. Seed multiple copies of the same books
        book_count = db.session.query(Book).count()
        if book_count == 0:
            logger.info("Seeding multiple copies of classic books...")
            copy_index = 0
            for book_def in classic_books_data:
                # Fetch genre and author objects
                genre = db.session.query(Genre).filter_by(name=book_def["genre"]).first()
                author = db.session.query(Author).filter_by(name=book_def["author"]).first()
                
                # Explicitly seed 3 to 7 copies for each title to ensure multiple copies exist
                num_copies = random.randint(3, 7)
                for _ in range(num_copies):
                    isbn = fake.unique.isbn13()
                    internal_id = f"LIB-{100000 + copy_index}"
                    copy_index += 1
                    
                    book = Book(
                        title=book_def["title"],
                        authors=[author],
                        isbn=isbn,
                        internal_id=internal_id,
                        genre=genre,
                        comment="Initial seed copy",
                        created_by=admin_user,
                        changed_by=admin_user
                    )
                    db.session.add(book)
            db.session.commit()
            logger.info(f"Books seeded successfully. Total copies created: {copy_index}")

        # Refresh all books from DB
        all_books = db.session.query(Book).all()

        # 3. Find Renter Role
        renter_role = appbuilder.sm.find_role("Renter")
        if not renter_role:
            logger.error("Renter role not found. Please run init.sh first!")
            return

        worker_role = appbuilder.sm.find_role("Worker")
        if not worker_role:
            logger.error("Worker role not found. Please run init.sh first!")
            return

        # Seed static Worker user account
        static_worker_user = appbuilder.sm.find_user(username="worker")
        if not static_worker_user:
            static_worker_user = appbuilder.sm.add_user(
                username="worker",
                first_name="John",
                last_name="Worker",
                email="worker@library.org",
                role=worker_role,
                password="worker"
            )
            logger.info("Created static Worker user account.")

        # Seed static Renter user account
        static_renter_user = appbuilder.sm.find_user(username="renter")
        if not static_renter_user:
            static_renter_user = appbuilder.sm.add_user(
                username="renter",
                first_name="Jane",
                last_name="Renter",
                email="renter@library.org",
                role=renter_role,
                password="renter"
            )
            logger.info("Created static Renter user account.")

        # Seed static Renter profile
        static_renter = db.session.query(Renter).filter_by(email="renter@library.org").first()
        if not static_renter:
            static_renter = Renter(
                first_name="Jane",
                last_name="Renter",
                email="renter@library.org",
                phone="123-456-7890",
                card_number="CARD-STATIC-111",
                user=static_renter_user
            )
            db.session.add(static_renter)
            db.session.commit()
            logger.info("Created static Renter profile.")

        # 4. Seed 10 Renters
        logger.info("Seeding 10 Renters...")
        renters = [static_renter] if static_renter else []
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

        db.session.commit()
        logger.info("Database seeding completed successfully.")

if __name__ == "__main__":
    seed_data()
