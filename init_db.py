"""
Database initialization script
Run this to create tables and optionally add sample data
"""
from app.database import create_db_and_tables, get_session
# Import all models to ensure they're registered with SQLModel
from app.models import Admin, ContentSettings, BlogPost, Project, Career, Service, TeamMember
from app.utils.security import get_password_hash


def init_database():
    """Initialize database with tables"""
    print("Creating database tables...")
    create_db_and_tables()
    print("✓ Database tables created successfully!")


def create_admin_user(username: str, email: str, password: str):
    """Create an admin user"""
    print(f"\nCreating admin user: {username}")

    session_generator = get_session()
    session = next(session_generator)

    try:
        # Check if admin already exists
        from sqlmodel import select
        statement = select(Admin).where(Admin.username == username)
        existing_admin = session.exec(statement).first()

        if existing_admin:
            print(f"✗ Admin user '{username}' already exists!")
            return False

        # Create new admin
        admin = Admin(
            username=username,
            email=email,
            password_hash=get_password_hash(password),
            is_active=True
        )

        session.add(admin)
        session.commit()
        session.refresh(admin)

        print(f"✓ Admin user '{username}' created successfully!")
        print(f"  Email: {email}")
        print(f"  ID: {admin.id}")
        return True

    except Exception as e:
        session.rollback()
        print(f"✗ Error creating admin user: {str(e)}")
        return False
    finally:
        session.close()


def create_initial_content():
    """Create initial content settings"""
    print("\nCreating initial content settings...")

    session_generator = get_session()
    session = next(session_generator)

    try:
        from sqlmodel import select
        statement = select(ContentSettings)
        existing_content = session.exec(statement).first()

        if existing_content:
            print("✗ Content settings already exist!")
            return False

        content = ContentSettings(
            vision="To be Africa's leading integrated energy company, driving sustainable development through innovation and excellence in the energy sector.",
            mission="Providing reliable, sustainable, and innovative energy solutions across the entire value chain, from exploration to distribution, while maintaining the highest standards of safety, environmental stewardship, and corporate responsibility.",
            about_text="ASEDO Energy Group is a fully integrated energy company with operations spanning the entire oil and gas value chain. From upstream exploration and offshore drilling to refining, gas infrastructure, and nationwide distribution, we deliver comprehensive energy solutions across Africa."
        )

        session.add(content)
        session.commit()

        print("✓ Initial content settings created successfully!")
        return True

    except Exception as e:
        session.rollback()
        print(f"✗ Error creating content settings: {str(e)}")
        return False
    finally:
        session.close()


if __name__ == "__main__":
    print("=" * 60)
    print("ASEDO Energy Group - Database Initialization")
    print("=" * 60)

    # Initialize database
    init_database()

    # Ask if user wants to create admin account
    print("\n" + "=" * 60)
    create_admin = input("Do you want to create an admin user? (y/n): ").lower()

    if create_admin == 'y':
        print("\nEnter admin credentials:")
        username = input("Username: ").strip()
        email = input("Email: ").strip()
        password = input("Password: ").strip()

        if username and email and password:
            create_admin_user(username, email, password)
        else:
            print("✗ All fields are required!")

    # Ask if user wants to create initial content
    print("\n" + "=" * 60)
    create_content = input("Do you want to create initial content? (y/n): ").lower()

    if create_content == 'y':
        create_initial_content()

    print("\n" + "=" * 60)
    print("Database initialization complete!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Start the backend: uvicorn app.main:app --reload")
    print("2. Visit http://localhost:8000/docs to see API documentation")
    print("3. Login to admin panel: http://localhost:3000/admin/login")
    print("=" * 60)
