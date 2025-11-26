# Flask Splitwise Clone

A web application that replicates the core functionality of Splitwise - a popular expense sharing and bill splitting application. Built with Flask, SQLAlchemy, and Bootstrap.

## Features

- **User Authentication**: Register, login, and logout functionality
- **Group Management**: Create groups, add members, and manage group details
- **Expense Tracking**: Add expenses, split them equally among group members
- **Balance Calculation**: Automatically calculate who owes whom
- **Settlement**: Record payments to settle up debts
- **Dashboard**: View overall balances and recent expenses across all groups

## Technology Stack

- **Backend**: Flask 3.0
- **Database**: SQLAlchemy with SQLite (easily configurable for PostgreSQL/MySQL)
- **Authentication**: Flask-Login
- **Forms**: Flask-WTF
- **Frontend**: Bootstrap 5, Jinja2 templates

## Project Structure

```
.
├── app.py                  # Main application file
├── config.py              # Configuration settings
├── models.py              # Database models
├── forms.py               # WTForms definitions
├── utils.py               # Utility functions (balance calculations)
├── requirements.txt       # Python dependencies
├── routes/
│   ├── auth.py           # Authentication routes
│   ├── main.py           # Main dashboard routes
│   ├── groups.py         # Group management routes
│   └── expenses.py       # Expense management routes
├── templates/
│   ├── base.html         # Base template
│   ├── login.html        # Login page
│   ├── register.html     # Registration page
│   ├── dashboard.html    # User dashboard
│   ├── groups/           # Group templates
│   │   ├── list.html
│   │   ├── create.html
│   │   └── view.html
│   └── expenses/         # Expense templates
│       ├── add.html
│       ├── view.html
│       └── settle.html
└── static/
    └── css/
        └── style.css     # Custom styles
```

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd testgit
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables** (optional):
   ```bash
   cp .env.example .env
   # Edit .env file with your configuration
   ```

5. **Run the application**:
   ```bash
   python app.py
   ```

6. **Access the application**:
   Open your browser and navigate to `http://localhost:5000`

## Usage

### Getting Started

1. **Register an account**: Navigate to the registration page and create a new account
2. **Login**: Use your credentials to log in
3. **Create a group**: Click "Create Group" and give it a name and description
4. **Add members**: In the group view, add members by entering their email addresses
5. **Add expenses**: Click "Add Expense" to record a new expense
6. **Split expenses**: Choose how to split the expense (equally by default)
7. **View balances**: See who owes whom in the group
8. **Settle up**: Record payments to settle debts

### Database Models

- **User**: Stores user information and authentication
- **Group**: Represents expense sharing groups
- **GroupMember**: Many-to-many relationship between users and groups
- **Expense**: Individual expenses paid by a user
- **ExpenseSplit**: How an expense is split among group members
- **Settlement**: Records of payments made to settle debts

### Balance Calculation

The application uses a sophisticated balance calculation algorithm that:
- Tracks who paid what and who owes what
- Simplifies debts by netting out mutual obligations
- Accounts for settlements/payments
- Calculates both group-specific and overall balances

## Configuration

Edit `config.py` or set environment variables to customize:

- `SECRET_KEY`: Flask secret key for session management
- `DATABASE_URL`: Database connection string (default: SQLite)

## Development

### Adding New Features

The application is designed with modularity in mind:
- Add new routes in the `routes/` directory
- Create new models in `models.py`
- Add forms in `forms.py`
- Create templates in the `templates/` directory

### Database Migrations

For production use, consider implementing Flask-Migrate for database migrations:
```bash
pip install Flask-Migrate
```

## Future Enhancements

Potential features to add:
- Custom split amounts (unequal splits)
- Expense categories
- Currency conversion
- Email notifications
- Mobile responsive design improvements
- Export expenses to CSV/PDF
- Search and filter expenses
- Group activity feed
- User profile pictures

## Security Considerations

- Passwords are hashed using Werkzeug's security functions
- CSRF protection enabled via Flask-WTF
- User authentication required for all expense/group operations
- SQL injection protection via SQLAlchemy ORM

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
