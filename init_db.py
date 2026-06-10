import logging
import sys
from app import app, db, appbuilder

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("init_db")

def init_db():
    logger.info("Initializing database...")
    with app.app_context():
        # Create all database tables
        db.create_all()
        logger.info("Database tables created/checked.")

        # Converge security permissions (creates views, permissions and links them)
        logger.info("Converging FAB security permissions...")
        appbuilder.security_converge()
        logger.info("Security permissions converged.")

        # Define roles and their permissions to grant
        roles_permissions = {
            "Worker": [
                # Managing Books
                ("can_list", "BookModelView"),
                ("can_show", "BookModelView"),
                ("can_download", "BookModelView"),
                ("can_add", "BookModelView"),
                ("can_edit", "BookModelView"),
                ("can_delete", "BookModelView"),
                ("menu_access", "Books"),
                ("menu_access", "Catalog"),
                # Managing Authors
                ("can_list", "AuthorModelView"),
                ("can_show", "AuthorModelView"),
                ("can_add", "AuthorModelView"),
                ("can_edit", "AuthorModelView"),
                ("can_delete", "AuthorModelView"),
                ("menu_access", "Authors"),
                # Lookup Book
                ("can_search", "BookLookupView"),
                ("can_return_book", "BookLookupView"),
                ("menu_access", "Book Lookup"),
                # Managing Renters
                ("can_list", "RenterModelView"),
                ("can_show", "RenterModelView"),
                ("can_download", "RenterModelView"),
                ("can_add", "RenterModelView"),
                ("can_edit", "RenterModelView"),
                ("can_delete", "RenterModelView"),
                ("menu_access", "Renters"),
                # Lookup Renter
                ("can_search", "RenterLookupView"),
                ("can_return_book", "RenterLookupView"),
                ("menu_access", "Renter Lookup"),
            ],
            "Renter": [
                # Viewing own rentals
                ("can_list", "MyBookRentalModelView"),
                ("can_show", "MyBookRentalModelView"),
                ("menu_access", "My Rentals"),
                ("menu_access", "Rentals"),
            ]
        }

        # Create roles and grant permissions
        for role_name, permissions in roles_permissions.items():
            role = appbuilder.sm.find_role(role_name)
            if not role:
                role = appbuilder.sm.add_role(role_name)
                logger.info(f"Role '{role_name}' created.")
            else:
                logger.info(f"Role '{role_name}' already exists.")

            for perm_name, view_name in permissions:
                pvm = appbuilder.sm.find_permission_view_menu(perm_name, view_name)
                if pvm:
                    if pvm not in role.permissions:
                        appbuilder.sm.add_permission_role(role, pvm)
                        logger.info(f"Granted '{perm_name}' on '{view_name}' to '{role_name}'.")
                    else:
                        logger.info(f"Permission '{perm_name}' on '{view_name}' already granted to '{role_name}'.")
                else:
                    logger.error(f"Permission '{perm_name}' on '{view_name}' not found!")
                    sys.exit(1)

        db.session.commit()
        logger.info("Database initialization completed successfully.")

if __name__ == "__main__":
    init_db()
