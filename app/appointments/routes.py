from flask import render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.appointments import bp
from app.models import User, Doctor, Appointment, Notification, db
from datetime import datetime, timedelta, time
import json

@bp.route('/')
@login_required
def index():
    """List all appointments for current user"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    
    if current_user.is_doctor:
        query = Appointment.query.filter_by(doctor_id=current_user.id)
    else:
        query = Appointment.query.filter_by(patient_id=current_user.id)
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    appointments = query.order_by(Appointment.appointment_datetime.desc()).paginate(
        page=page, per_page=10, error_out=False
    )
    
    return render_template('appointments/index.html', 
                         appointments=appointments, 
                         status_filter=status_filter)

@bp.route('/book/<int:doctor_id>')
@login_required
def book(doctor_id):
    """Book appointment with a doctor"""
    if current_user.is_doctor:
        flash('Doctors cannot book appointments with other doctors.', 'error')
        return redirect(url_for('main.dashboard'))
    
    doctor_user = User.query.filter_by(id=doctor_id, is_doctor=True).first_or_404()
    doctor_profile = Doctor.query.filter_by(user_id=doctor_id).first_or_404()
    
    return render_template('appointments/book.html', 
                         doctor_user=doctor_user, 
                         doctor_profile=doctor_profile)

@bp.route('/book/<int:doctor_id>', methods=['POST'])
@login_required
def book_appointment(doctor_id):
    """Process appointment booking"""
    if current_user.is_doctor:
        return jsonify({'success': False, 'message': 'Doctors cannot book appointments'})
    
    try:
        # Get form data
        appointment_date = request.form.get('appointment_date')
        appointment_time = request.form.get('appointment_time')
        reason = request.form.get('reason', '').strip()
        
        if not appointment_date or not appointment_time:
            return jsonify({'success': False, 'message': 'Date and time are required'})
        
        # Parse datetime
        appointment_datetime = datetime.strptime(
            f"{appointment_date} {appointment_time}", 
            '%Y-%m-%d %H:%M'
        )
        
        # Validate appointment is in the future
        if appointment_datetime <= datetime.now():
            return jsonify({'success': False, 'message': 'Appointment must be in the future'})
        
        # Check if slot is available
        existing_appointment = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.appointment_datetime == appointment_datetime,
            Appointment.status.in_(['pending', 'confirmed'])
        ).first()
        
        if existing_appointment:
            return jsonify({'success': False, 'message': 'This time slot is already booked'})
        
        # Create appointment
        appointment = Appointment(
            patient_id=current_user.id,
            doctor_id=doctor_id,
            appointment_datetime=appointment_datetime,
            reason=reason,
            status='pending'
        )
        db.session.add(appointment)
        
        # Create notification for doctor
        doctor_user = User.query.get(doctor_id)
        notification = Notification(
            user_id=doctor_id,
            title='New Appointment Request',
            message=f'New appointment request from {current_user.full_name} for {appointment_datetime.strftime("%B %d, %Y at %I:%M %p")}',
            notification_type='info',
            related_appointment_id=appointment.id
        )
        db.session.add(notification)
        
        # Create notification for patient
        patient_notification = Notification(
            user_id=current_user.id,
            title='Appointment Request Submitted',
            message=f'Your appointment request with Dr. {doctor_user.full_name} has been submitted and is pending confirmation.',
            notification_type='success',
            related_appointment_id=appointment.id
        )
        db.session.add(patient_notification)
        
        db.session.commit()
        
        return jsonify({
            'success': True, 
            'message': 'Appointment request submitted successfully!',
            'redirect': url_for('appointments.view', appointment_id=appointment.id)
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error booking appointment: {str(e)}'})

@bp.route('/<int:appointment_id>')
@login_required
def view(appointment_id):
    """View appointment details"""
    appointment = Appointment.query.get_or_404(appointment_id)
    
    # Check if user has permission to view this appointment
    if not (appointment.patient_id == current_user.id or appointment.doctor_id == current_user.id):
        flash('You do not have permission to view this appointment.', 'error')
        return redirect(url_for('appointments.index'))
    
    return render_template('appointments/view.html', appointment=appointment)

@bp.route('/<int:appointment_id>/confirm', methods=['POST'])
@login_required
def confirm(appointment_id):
    """Confirm appointment (doctor only)"""
    appointment = Appointment.query.get_or_404(appointment_id)
    
    # Check if user is the doctor for this appointment
    if appointment.doctor_id != current_user.id:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    if appointment.status != 'pending':
        return jsonify({'success': False, 'message': 'Appointment cannot be confirmed'})
    
    appointment.status = 'confirmed'
    
    # Create notification for patient
    notification = Notification(
        user_id=appointment.patient_id,
        title='Appointment Confirmed',
        message=f'Your appointment with Dr. {current_user.full_name} on {appointment.appointment_datetime.strftime("%B %d, %Y at %I:%M %p")} has been confirmed.',
        notification_type='success',
        related_appointment_id=appointment.id
    )
    db.session.add(notification)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Appointment confirmed successfully'})

@bp.route('/<int:appointment_id>/cancel', methods=['POST'])
@login_required
def cancel(appointment_id):
    """Cancel appointment"""
    appointment = Appointment.query.get_or_404(appointment_id)
    
    # Check if user has permission to cancel this appointment
    if not (appointment.patient_id == current_user.id or appointment.doctor_id == current_user.id):
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    if appointment.status in ['cancelled', 'completed']:
        return jsonify({'success': False, 'message': 'Appointment cannot be cancelled'})
    
    appointment.status = 'cancelled'
    
    # Create notification for the other party
    if current_user.id == appointment.patient_id:
        # Patient cancelled, notify doctor
        notification = Notification(
            user_id=appointment.doctor_id,
            title='Appointment Cancelled',
            message=f'Appointment with {current_user.full_name} on {appointment.appointment_datetime.strftime("%B %d, %Y at %I:%M %p")} has been cancelled by the patient.',
            notification_type='warning',
            related_appointment_id=appointment.id
        )
    else:
        # Doctor cancelled, notify patient
        notification = Notification(
            user_id=appointment.patient_id,
            title='Appointment Cancelled',
            message=f'Your appointment with Dr. {current_user.full_name} on {appointment.appointment_datetime.strftime("%B %d, %Y at %I:%M %p")} has been cancelled.',
            notification_type='warning',
            related_appointment_id=appointment.id
        )
    
    db.session.add(notification)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Appointment cancelled successfully'})

@bp.route('/<int:appointment_id>/complete', methods=['POST'])
@login_required
def complete(appointment_id):
    """Mark appointment as completed (doctor only)"""
    appointment = Appointment.query.get_or_404(appointment_id)
    
    # Check if user is the doctor for this appointment
    if appointment.doctor_id != current_user.id:
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    if appointment.status != 'confirmed':
        return jsonify({'success': False, 'message': 'Only confirmed appointments can be completed'})
    
    notes = request.form.get('notes', '').strip()
    appointment.status = 'completed'
    appointment.notes = notes
    
    # Create notification for patient
    notification = Notification(
        user_id=appointment.patient_id,
        title='Appointment Completed',
        message=f'Your appointment with Dr. {current_user.full_name} has been completed.',
        notification_type='info',
        related_appointment_id=appointment.id
    )
    db.session.add(notification)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Appointment marked as completed'})

@bp.route('/available-slots/<int:doctor_id>')
@login_required
def available_slots(doctor_id):
    """Get available appointment slots for a doctor on a specific date"""
    date_str = request.args.get('date')
    if not date_str:
        return jsonify({'slots': []})
    
    try:
        date = datetime.strptime(date_str, '%Y-%m-%d').date()
        doctor_profile = Doctor.query.filter_by(user_id=doctor_id).first_or_404()
        slots = doctor_profile.get_available_slots(date)
        
        # Convert time objects to strings
        slot_strings = [slot.strftime('%H:%M') for slot in slots]
        
        return jsonify({'slots': slot_strings})
    except Exception as e:
        return jsonify({'slots': [], 'error': str(e)})