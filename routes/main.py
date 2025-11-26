from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from models import db, Group, Expense
from utils import calculate_user_balances

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))


@main_bp.route('/dashboard')
@login_required
def dashboard():
    # Get all groups the user is a member of
    user_groups = [membership.group for membership in current_user.group_memberships]

    # Calculate overall balances across all groups
    all_balances = calculate_user_balances(current_user.id)

    # Get recent expenses
    recent_expenses = Expense.query.join(Group).join(Group.members).filter(
        Group.members.any(user_id=current_user.id)
    ).order_by(Expense.created_at.desc()).limit(10).all()

    return render_template('dashboard.html',
                         groups=user_groups,
                         balances=all_balances,
                         recent_expenses=recent_expenses)
