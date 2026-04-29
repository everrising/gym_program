from app import create_app
from extensions import db
from services.scraper import MuscleScraper

app = create_app()

with app.app_context():
    print("Creating database tables...")
    db.create_all()
    
    print("Initializing muscle and exercise data...")
    scraper = MuscleScraper()
    scraper.run_full_scrape()
    
    print("Database initialization complete!")
    print("\nYou can now run the application with: python app.py")
