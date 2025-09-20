import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from flask_migrate import Migrate
from dotenv import load_dotenv

def create_app():
    """Application factory pattern"""
    load_dotenv()
    
    # Create Flask app with explicit template and static folders
    app = Flask(__name__, 
                template_folder='../templates',
                static_folder='../static')
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL') or 'sqlite:///medical_booking.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Mail configuration
    app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER')
    app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT') or 587)
    app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
    
    # Initialize extensions
    from app.models import db
    db.init_app(app)
    
    migrate = Migrate(app, db)
    mail = Mail(app)
    
    # Login manager setup
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        return User.query.get(int(user_id))
    
    # Register blueprints
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')
    
    from app.main import bp as main_bp
    app.register_blueprint(main_bp)
    
    from app.appointments import bp as appointments_bp
    app.register_blueprint(appointments_bp, url_prefix='/appointments')
    
    from app.doctors import bp as doctors_bp
    app.register_blueprint(doctors_bp, url_prefix='/doctors')
    
    # Create tables
    with app.app_context():
        db.create_all()
        create_sample_data()
    
    return app

def create_sample_data():
    """Create sample doctors and users for testing"""
    from app.models import User, Doctor, db
    
    # Check if sample data already exists
    if User.query.first():
        return
    
    # Create sample doctor
    doctor_user = User(
        email='doctor@example.com',
        first_name='Dr. John',
        last_name='Smith',
        phone='+1234567890',
        is_doctor=True
    )
    doctor_user.set_password('doctor123')
    db.session.add(doctor_user)
    db.session.commit()
    
    # Create doctor profile
    doctor_profile = Doctor(
        user_id=doctor_user.id,
        specialty='General Medicine',
        license_number='MD12345',
        experience_years=10,
        education='MD from Harvard Medical School',
        bio='Experienced general practitioner with 10 years of experience.',
        consultation_fee=100.0,
        available_days='monday,tuesday,wednesday,thursday,friday'
    )
    db.session.add(doctor_profile)
    
    # Create sample cardiologist
    cardio_user = User(
        email='cardio@example.com',
        first_name='Dr. Sarah',
        last_name='Johnson',
        phone='+1234567891',
        is_doctor=True
    )
    cardio_user.set_password('cardio123')
    db.session.add(cardio_user)
    db.session.commit()
    
    cardio_profile = Doctor(
        user_id=cardio_user.id,
        specialty='Cardiology',
        license_number='MD67890',
        experience_years=15,
        education='MD from Johns Hopkins, Cardiology Fellowship',
        bio='Board-certified cardiologist specializing in heart disease prevention.',
        consultation_fee=200.0,
        available_days='monday,wednesday,friday'
    )
    db.session.add(cardio_profile)
    
    # Create sample patient
    patient_user = User(
        email='patient@example.com',
        first_name='Jane',
        last_name='Doe',
        phone='+1234567892',
        is_doctor=False
    )
    patient_user.set_password('patient123')
    db.session.add(patient_user)
    
    db.session.commit()
    print("Sample data created successfully!")