from flask import render_template, request, jsonify
from flask_login import login_required, current_user
from app.main import bp
from app.models import User, Doctor, Appointment, Notification, db
from datetime import datetime, timedelta
from sqlalchemy import or_, and_

@bp.route('/')
def index():
    """Homepage"""
    doctors = db.session.query(User, Doctor).join(Doctor, User.id == Doctor.user_id).limit(6).all()
    return render_template('index.html', doctors=doctors)

@bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard"""
    if current_user.is_doctor:
        return doctor_dashboard()
    else:
        return patient_dashboard()

def doctor_dashboard():
    """Dashboard for doctors"""
    # Get today's appointments
    today = datetime.now().date()
    today_appointments = Appointment.query.filter(
        Appointment.doctor_id == current_user.id,
        db.func.date(Appointment.appointment_datetime) == today,
        Appointment.status.in_(['confirmed', 'pending'])
    ).order_by(Appointment.appointment_datetime).all()
    
    # Get upcoming appointments (next 7 days)
    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == current_user.id,
        Appointment.appointment_datetime > datetime.now(),
        Appointment.appointment_datetime <= datetime.now() + timedelta(days=7),
        Appointment.status.in_(['confirmed', 'pending'])
    ).order_by(Appointment.appointment_datetime).limit(10).all()
    
    # Get recent notifications
    notifications = Notification.query.filter_by(
        user_id=current_user.id
    ).order_by(Notification.created_at.desc()).limit(5).all()
    
    # Get statistics
    total_appointments = Appointment.query.filter_by(doctor_id=current_user.id).count()
    pending_appointments = Appointment.query.filter_by(
        doctor_id=current_user.id, status='pending'
    ).count()
    
    return render_template('dashboard/doctor.html',
                         today_appointments=today_appointments,
                         upcoming_appointments=upcoming_appointments,
                         notifications=notifications,
                         total_appointments=total_appointments,
                         pending_appointments=pending_appointments)

def patient_dashboard():
    """Dashboard for patients"""
    # Get upcoming appointments
    upcoming_appointments = Appointment.query.filter(
        Appointment.patient_id == current_user.id,
        Appointment.appointment_datetime > datetime.now()
    ).order_by(Appointment.appointment_datetime).limit(5).all()
    
    # Get past appointments
    past_appointments = Appointment.query.filter(
        Appointment.patient_id == current_user.id,
        Appointment.appointment_datetime < datetime.now()
    ).order_by(Appointment.appointment_datetime.desc()).limit(5).all()
    
    # Get recent notifications
    notifications = Notification.query.filter_by(
        user_id=current_user.id
    ).order_by(Notification.created_at.desc()).limit(5).all()
    
    # Get favorite doctors (based on appointment history)
    favorite_doctors = db.session.query(User, Doctor).join(
        Doctor, User.id == Doctor.user_id
    ).join(
        Appointment, User.id == Appointment.doctor_id
    ).filter(
        Appointment.patient_id == current_user.id
    ).distinct().limit(3).all()
    
    return render_template('dashboard/patient.html',
                         upcoming_appointments=upcoming_appointments,
                         past_appointments=past_appointments,
                         notifications=notifications,
                         favorite_doctors=favorite_doctors)

@bp.route('/search')
def search():
    """Search doctors"""
    query = request.args.get('q', '')
    specialty = request.args.get('specialty', '')
    
    # Build search query
    search_query = db.session.query(User, Doctor).join(Doctor, User.id == Doctor.user_id)
    
    if query:
        search_query = search_query.filter(
            or_(
                User.first_name.contains(query),
                User.last_name.contains(query),
                Doctor.specialty.contains(query)
            )
        )
    
    if specialty:
        search_query = search_query.filter(Doctor.specialty.contains(specialty))
    
    doctors = search_query.all()
    
    # Get all specialties for filter
    all_specialties = db.session.query(Doctor.specialty).distinct().all()
    specialties = [s[0] for s in all_specialties]
    
    return render_template('search.html', 
                         doctors=doctors, 
                         query=query, 
                         specialty=specialty,
                         specialties=specialties)

@bp.route('/notifications')
@login_required
def notifications():
    """User notifications"""
    page = request.args.get('page', 1, type=int)
    notifications = Notification.query.filter_by(
        user_id=current_user.id
    ).order_by(Notification.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    
    return render_template('notifications.html', notifications=notifications)

@bp.route('/notifications/<int:notification_id>/read', methods=['POST'])
@login_required
def mark_notification_read(notification_id):
    """Mark notification as read"""
    notification = Notification.query.filter_by(
        id=notification_id, user_id=current_user.id
    ).first_or_404()
    
    notification.is_read = True
    db.session.commit()
    
    return jsonify({'success': True})

@bp.route('/about')
def about():
    """About page"""
    return render_template('about.html')

@bp.route('/contact')
def contact():
    """Contact page"""
    return render_template('contact.html')