from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app.auth import bp
from app.models import User, Doctor, db
from urllib.parse import urlparse

@bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login route"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember_me = request.form.get('remember_me', False)
        
        if not email or not password:
            flash('Please provide both email and password.', 'error')
            return render_template('auth/login.html')
        
        user = User.query.filter_by(email=email.lower()).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember_me)
            next_page = request.args.get('next')
            if not next_page or urlparse(next_page).netloc != '':
                next_page = url_for('main.dashboard')
            flash(f'Welcome back, {user.first_name}!', 'success')
            return redirect(next_page)
        else:
            flash('Invalid email or password.', 'error')
    
    return render_template('auth/login.html')

@bp.route('/register', methods=['GET', 'POST'])
def register():
    """User registration route"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        # Get form data
        email = request.form.get('email', '').lower().strip()
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        phone = request.form.get('phone', '').strip()
        user_type = request.form.get('user_type', 'patient')
        
        # Validation
        errors = []
        if not email:
            errors.append('Email is required.')
        elif User.query.filter_by(email=email).first():
            errors.append('Email already registered.')
        
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters long.')
        elif password != confirm_password:
            errors.append('Passwords do not match.')
        
        if not first_name:
            errors.append('First name is required.')
        if not last_name:
            errors.append('Last name is required.')
        
        # Doctor-specific validation
        if user_type == 'doctor':
            specialty = request.form.get('specialty', '').strip()
            license_number = request.form.get('license_number', '').strip()
            
            if not specialty:
                errors.append('Medical specialty is required for doctors.')
            if not license_number:
                errors.append('Medical license number is required for doctors.')
            elif Doctor.query.filter_by(license_number=license_number).first():
                errors.append('License number already registered.')
        
        if errors:
            for error in errors:
                flash(error, 'error')
            return render_template('auth/register.html')
        
        # Create user
        user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            is_doctor=(user_type == 'doctor')
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        # Create doctor profile if needed
        if user_type == 'doctor':
            doctor_profile = Doctor(
                user_id=user.id,
                specialty=specialty,
                license_number=license_number,
                experience_years=int(request.form.get('experience_years', 0) or 0),
                education=request.form.get('education', '').strip(),
                bio=request.form.get('bio', '').strip(),
                consultation_fee=float(request.form.get('consultation_fee', 0) or 0)
            )
            db.session.add(doctor_profile)
            db.session.commit()
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html')

@bp.route('/logout')
@login_required
def logout():
    """User logout route"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('main.index'))

@bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile management"""
    if request.method == 'POST':
        # Update user profile
        current_user.first_name = request.form.get('first_name', current_user.first_name)
        current_user.last_name = request.form.get('last_name', current_user.last_name)
        current_user.phone = request.form.get('phone', current_user.phone)
        
        # Update doctor profile if user is a doctor
        if current_user.is_doctor and current_user.doctor_profile:
            doctor_profile = current_user.doctor_profile[0]
            doctor_profile.specialty = request.form.get('specialty', doctor_profile.specialty)
            doctor_profile.experience_years = int(request.form.get('experience_years', doctor_profile.experience_years) or 0)
            doctor_profile.education = request.form.get('education', doctor_profile.education)
            doctor_profile.bio = request.form.get('bio', doctor_profile.bio)
            doctor_profile.consultation_fee = float(request.form.get('consultation_fee', doctor_profile.consultation_fee) or 0)
        
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('auth.profile'))
    
    return render_template('auth/profile.html')

@bp.route('/check-email')
def check_email():
    """AJAX endpoint to check if email is available"""
    email = request.args.get('email', '').lower().strip()
    if not email:
        return jsonify({'available': False, 'message': 'Email is required'})
    
    user = User.query.filter_by(email=email).first()
    if user:
        return jsonify({'available': False, 'message': 'Email already registered'})
    
    return jsonify({'available': True, 'message': 'Email available'})