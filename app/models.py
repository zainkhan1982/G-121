from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """Base user model for both patients and doctors"""
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    date_created = db.Column(db.DateTime, default=datetime.utcnow)
    is_doctor = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    patient_appointments = db.relationship('Appointment', 
                                         foreign_keys='Appointment.patient_id',
                                         backref='patient', lazy='dynamic')
    doctor_appointments = db.relationship('Appointment', 
                                        foreign_keys='Appointment.doctor_id',
                                        backref='doctor', lazy='dynamic')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash"""
        return check_password_hash(self.password_hash, password)
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"
    
    def __repr__(self):
        return f'<User {self.email}>'

class Doctor(db.Model):
    """Extended doctor information"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    specialty = db.Column(db.String(100), nullable=False)
    license_number = db.Column(db.String(50), unique=True, nullable=False)
    experience_years = db.Column(db.Integer, nullable=True)
    education = db.Column(db.Text, nullable=True)
    bio = db.Column(db.Text, nullable=True)
    consultation_fee = db.Column(db.Float, nullable=True)
    available_days = db.Column(db.String(50), default='monday,tuesday,wednesday,thursday,friday')
    start_time = db.Column(db.Time, default=datetime.strptime('09:00', '%H:%M').time())
    end_time = db.Column(db.Time, default=datetime.strptime('17:00', '%H:%M').time())
    appointment_duration = db.Column(db.Integer, default=30)  # minutes
    
    # Relationship
    user = db.relationship('User', backref='doctor_profile')
    
    def __repr__(self):
        return f'<Doctor {self.user.full_name} - {self.specialty}>'
    
    def get_available_slots(self, date):
        """Get available appointment slots for a given date"""
        day_name = date.strftime('%A').lower()
        if day_name not in self.available_days.split(','):
            return []
        
        slots = []
        current_time = datetime.combine(date, self.start_time)
        end_datetime = datetime.combine(date, self.end_time)
        
        # Get existing appointments for this date
        existing_appointments = Appointment.query.filter(
            Appointment.doctor_id == self.user_id,
            db.func.date(Appointment.appointment_datetime) == date,
            Appointment.status.in_(['confirmed', 'pending'])
        ).all()
        
        booked_times = [apt.appointment_datetime for apt in existing_appointments]
        
        while current_time < end_datetime:
            if current_time not in booked_times and current_time > datetime.now():
                slots.append(current_time.time())
            current_time += timedelta(minutes=self.appointment_duration)
        
        return slots

class Appointment(db.Model):
    """Appointment booking model"""
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    appointment_datetime = db.Column(db.DateTime, nullable=False)
    reason = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, cancelled, completed
    notes = db.Column(db.Text, nullable=True)  # Doctor's notes
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Appointment {self.id}: {self.patient.full_name} with {self.doctor.full_name}>'
    
    @property
    def duration_minutes(self):
        """Get appointment duration from doctor's settings"""
        doctor_profile = Doctor.query.filter_by(user_id=self.doctor_id).first()
        return doctor_profile.appointment_duration if doctor_profile else 30

class Notification(db.Model):
    """User notifications model"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.String(50), default='info')  # info, success, warning, error
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    related_appointment_id = db.Column(db.Integer, db.ForeignKey('appointment.id'), nullable=True)
    
    # Relationship
    related_appointment = db.relationship('Appointment', backref='notifications')
    
    def __repr__(self):
        return f'<Notification {self.id}: {self.title}>'

class Schedule(db.Model):
    """Doctor's schedule and availability"""
    id = db.Column(db.Integer, primary_key=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    is_available = db.Column(db.Boolean, default=True)
    break_start = db.Column(db.Time, nullable=True)
    break_end = db.Column(db.Time, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    
    # Relationship
    doctor_user = db.relationship('User', backref='schedules')
    
    def __repr__(self):
        return f'<Schedule {self.doctor_user.full_name} - {self.date}>'