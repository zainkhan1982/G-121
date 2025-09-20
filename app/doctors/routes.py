from flask import render_template, request, jsonify
from flask_login import login_required, current_user
from app.doctors import bp
from app.models import User, Doctor, Appointment, db
from datetime import datetime

@bp.route('/')
def index():
    """List all doctors"""
    page = request.args.get('page', 1, type=int)
    specialty = request.args.get('specialty', '')
    
    query = db.session.query(User, Doctor).join(Doctor, User.id == Doctor.user_id)
    
    if specialty:
        query = query.filter(Doctor.specialty.contains(specialty))
    
    doctors = query.paginate(page=page, per_page=12, error_out=False)
    
    # Get all specialties for filter
    all_specialties = db.session.query(Doctor.specialty).distinct().all()
    specialties = [s[0] for s in all_specialties]
    
    return render_template('doctors/index.html', 
                         doctors=doctors, 
                         specialties=specialties,
                         selected_specialty=specialty)

@bp.route('/<int:doctor_id>')
def profile(doctor_id):
    """Doctor profile page"""
    doctor_user = User.query.filter_by(id=doctor_id, is_doctor=True).first_or_404()
    doctor_profile = Doctor.query.filter_by(user_id=doctor_id).first_or_404()
    
    # Get recent reviews/appointments (you can expand this)
    recent_appointments = Appointment.query.filter_by(
        doctor_id=doctor_id, 
        status='completed'
    ).order_by(Appointment.appointment_datetime.desc()).limit(5).all()
    
    return render_template('doctors/profile.html', 
                         doctor_user=doctor_user, 
                         doctor_profile=doctor_profile,
                         recent_appointments=recent_appointments)

@bp.route('/specialties')
def specialties():
    """List all medical specialties"""
    specialties_data = db.session.query(
        Doctor.specialty, 
        db.func.count(Doctor.id).label('doctor_count')
    ).group_by(Doctor.specialty).all()
    
    return render_template('doctors/specialties.html', specialties=specialties_data)