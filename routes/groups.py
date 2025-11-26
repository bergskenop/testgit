from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from models import db, Group, GroupMember, User
from forms import GroupForm

groups_bp = Blueprint('groups', __name__, url_prefix='/groups')

@groups_bp.route('/')
@login_required
def list_groups():
    user_groups = [membership.group for membership in current_user.group_memberships]
    return render_template('groups/list.html', groups=user_groups)


@groups_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_group():
    form = GroupForm()
    if form.validate_on_submit():
        group = Group(
            name=form.name.data,
            description=form.description.data,
            created_by=current_user.id
        )
        db.session.add(group)
        db.session.flush()  # Get the group ID

        # Add the creator as a member
        member = GroupMember(group_id=group.id, user_id=current_user.id)
        db.session.add(member)
        db.session.commit()

        flash(f'Group "{group.name}" created successfully!', 'success')
        return redirect(url_for('groups.view_group', group_id=group.id))

    return render_template('groups/create.html', form=form)


@groups_bp.route('/<int:group_id>')
@login_required
def view_group(group_id):
    group = Group.query.get_or_404(group_id)

    # Check if user is a member
    is_member = any(m.user_id == current_user.id for m in group.members)
    if not is_member:
        flash('You are not a member of this group.', 'danger')
        return redirect(url_for('groups.list_groups'))

    # Get all expenses for this group
    expenses = Expense.query.filter_by(group_id=group_id).order_by(Expense.created_at.desc()).all()

    # Calculate balances for this group
    from utils import calculate_group_balances
    balances = calculate_group_balances(group_id)

    return render_template('groups/view.html', group=group, expenses=expenses, balances=balances)


@groups_bp.route('/<int:group_id>/add_member', methods=['POST'])
@login_required
def add_member(group_id):
    group = Group.query.get_or_404(group_id)

    # Check if user is a member
    is_member = any(m.user_id == current_user.id for m in group.members)
    if not is_member:
        flash('You are not a member of this group.', 'danger')
        return redirect(url_for('groups.list_groups'))

    email = request.form.get('email')
    user = User.query.filter_by(email=email).first()

    if not user:
        flash('User not found.', 'danger')
        return redirect(url_for('groups.view_group', group_id=group_id))

    # Check if already a member
    existing = GroupMember.query.filter_by(group_id=group_id, user_id=user.id).first()
    if existing:
        flash('User is already a member of this group.', 'warning')
        return redirect(url_for('groups.view_group', group_id=group_id))

    member = GroupMember(group_id=group_id, user_id=user.id)
    db.session.add(member)
    db.session.commit()

    flash(f'{user.username} added to the group!', 'success')
    return redirect(url_for('groups.view_group', group_id=group_id))


@groups_bp.route('/<int:group_id>/leave', methods=['POST'])
@login_required
def leave_group(group_id):
    group = Group.query.get_or_404(group_id)

    member = GroupMember.query.filter_by(group_id=group_id, user_id=current_user.id).first()
    if not member:
        flash('You are not a member of this group.', 'danger')
        return redirect(url_for('groups.list_groups'))

    db.session.delete(member)
    db.session.commit()

    flash(f'You have left the group "{group.name}".', 'info')
    return redirect(url_for('groups.list_groups'))
