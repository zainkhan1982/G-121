# MediBook - Medical Appointment Booking Platform

A responsive and interactive web-based platform for booking medical appointments with doctors. Built with Flask and modern web technologies.

## Features

- **User Authentication**: Secure login/registration system for patients and doctors
- **Doctor Profiles**: Browse and search doctors by specialty
- **Appointment Booking**: Real-time appointment scheduling with available time slots
- **Dashboard**: Separate dashboards for patients and doctors
- **Notifications**: Real-time notifications for appointment updates
- **Responsive Design**: Mobile-friendly interface using Bootstrap 5

## Technology Stack

- **Backend**: Flask (Python web framework)
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login
- **Forms**: Flask-WTF
- **Frontend**: Bootstrap 5, jQuery, Font Awesome
- **Template Engine**: Jinja2

## Project Structure

```
hack/
├── app/                    # Main application package
│   ├── __init__.py        # Flask app factory
│   ├── models.py          # Database models
│   ├── auth/              # Authentication blueprint
│   ├── main/              # Main navigation blueprint
│   ├── appointments/      # Appointment management blueprint
│   └── doctors/           # Doctor management blueprint
├── templates/             # Jinja2 templates
├── static/               # CSS, JavaScript, images
├── instance/             # Instance-specific files
├── requirements.txt      # Python dependencies
├── run.py               # Application entry point
└── .env                 # Environment variables
```

## Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

## Installation

1. **Clone or download the project**

   ```bash
   cd c:\Users\Admin\Downloads\hack
   ```

2. **Create a virtual environment (recommended)**

   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**

   On Windows:

   ```bash
   venv\Scripts\activate
   ```

   On macOS/Linux:

   ```bash
   source venv/bin/activate
   ```

4. **Install required Python modules**
   ```bash
   pip install -r requirements.txt
   ```

## Required Python Modules

The application requires the following Python packages (automatically installed with requirements.txt):

```
Flask>=2.3.0
Flask-SQLAlchemy>=3.0.0
Flask-Login>=0.6.0
Flask-WTF>=1.1.0
Flask-Mail>=0.9.1
WTForms>=3.0.0
Werkzeug>=2.3.0
```

### Manual Installation (if requirements.txt is not available)

```bash
pip install Flask
pip install Flask-SQLAlchemy
pip install Flask-Login
pip install Flask-WTF
pip install Flask-Mail
pip install WTForms
pip install Werkzeug
```

## Database Setup

The application uses SQLite database which will be automatically created when you first run the application.

To initialize the database with sample data:

```bash
python -c "from app import create_app; from app.models import db; app = create_app(); app.app_context().push(); db.create_all()"
```

## Running the Application

1. **Start the Flask development server**

   ```bash
   python run.py
   ```

2. **Access the application**
   Open your web browser and navigate to:

   - Local: http://127.0.0.1:5000
   - Network: http://192.168.137.249:5000 (or your local IP)

3. **Stop the server**
   Press `Ctrl+C` in the terminal to stop the server

## Environment Configuration

Create a `.env` file in the root directory with the following variables:

```
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///medibook.db
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=True
MAIL_USERNAME=your-email@gmail.com
MAIL_PASSWORD=your-app-password
```

## Usage

### For Patients:

1. Register as a new patient or login
2. Browse available doctors by specialty
3. Select a doctor and view their profile
4. Book an appointment by selecting date and time
5. View and manage appointments in the dashboard

### For Doctors:

1. Register as a doctor (requires approval)
2. Set up doctor profile with specialty and availability
3. View incoming appointment requests
4. Confirm or cancel appointments
5. Mark appointments as completed with notes

## API Endpoints

### Authentication

- `GET /auth/login` - Login page
- `POST /auth/login` - Process login
- `GET /auth/register` - Registration page
- `POST /auth/register` - Process registration
- `GET /auth/logout` - Logout user

### Appointments

- `GET /appointments/` - List user appointments
- `GET /appointments/book/<doctor_id>` - Booking form
- `POST /appointments/book/<doctor_id>` - Process booking
- `GET /appointments/<id>` - View appointment details
- `POST /appointments/<id>/confirm` - Confirm appointment (doctors)
- `POST /appointments/<id>/cancel` - Cancel appointment
- `POST /appointments/<id>/complete` - Complete appointment (doctors)

### Doctors

- `GET /doctors/` - List all doctors
- `GET /doctors/<id>` - Doctor profile
- `GET /doctors/specialties` - List specialties

## Development

### Adding New Features

1. Create new routes in appropriate blueprint
2. Add corresponding templates in `templates/` directory
3. Update models if database changes are needed
4. Add static files (CSS/JS) in `static/` directory

### Database Migrations

For database schema changes:

```bash
python -c "from app import create_app; from app.models import db; app = create_app(); app.app_context().push(); db.drop_all(); db.create_all()"
```

## Troubleshooting

### Common Issues

1. **Module not found errors**

   - Ensure virtual environment is activated
   - Install requirements: `pip install -r requirements.txt`

2. **Database errors**

   - Delete `instance/medibook.db` and restart application
   - Run database initialization command

3. **Template not found errors**

   - Check file paths in templates directory
   - Ensure Flask app configuration is correct

4. **Port already in use**
   - Change port in `run.py`: `app.run(debug=True, port=5001)`
   - Or kill existing Flask processes

### Debug Mode

The application runs in debug mode by default for development. To disable:

```python
# In run.py
app.run(debug=False, host='0.0.0.0', port=5000)
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is for educational purposes. Please ensure compliance with healthcare regulations if used in production.

## Support

For issues and questions:

1. Check the troubleshooting section
2. Review Flask documentation
3. Check application logs for error details

---

**Note**: This is a development server. For production deployment, use a proper WSGI server like Gunicorn or uWSGI.
