from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://asedrupq_backend:Asedo@energygroup1024@localhost/asedrupq_backend1"
)

def upgrade():
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS services (
                id SERIAL PRIMARY KEY,
                slug VARCHAR(250) UNIQUE NOT NULL,
                title VARCHAR(300) NOT NULL,
                subtitle VARCHAR(500) NOT NULL,
                excerpt TEXT NOT NULL,
                image VARCHAR(500) NOT NULL,
                contact_email VARCHAR(200) NOT NULL,
                content JSONB NOT NULL,
                published BOOLEAN DEFAULT FALSE NOT NULL,
                "order" INTEGER DEFAULT 0 NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL
            );
        """))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_services_slug ON services(slug);"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_services_published ON services(published);"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_services_order ON services(\"order\");"))
        conn.commit()
        print("✅ Services table created")

if __name__ == "__main__":
    upgrade()
