from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Group, Expense, ExpenseSplit, Settlement, User
from forms import ExpenseForm, SettlementForm

expenses_bp = Blueprint('expenses', __name__, url_prefix='/expenses')

@expenses_bp.route('/group/<int:group_id>/add', methods=['GET', 'POST'])
@login_required
def add_expense(group_id):
    group = Group.query.get_or_404(group_id)

    # Check if user is a member
    is_member = any(m.user_id == current_user.id for m in group.members)
    if not is_member:
        flash('You are not a member of this group.', 'danger')
        return redirect(url_for('groups.list_groups'))

    form = ExpenseForm()
    if form.validate_on_submit():
        expense = Expense(
            description=form.description.data,
            amount=form.amount.data,
            paid_by=current_user.id,
            group_id=group_id
        )
        db.session.add(expense)
        db.session.flush()

        # Get split type and members from form
        split_type = request.form.get('split_type', 'equal')
        selected_members = request.form.getlist('split_members')

        if not selected_members:
            # Default to all group members
            selected_members = [str(m.user_id) for m in group.members]

        if split_type == 'equal':
            # Split equally among selected members
            split_amount = expense.amount / len(selected_members)
            for user_id in selected_members:
                split = ExpenseSplit(
                    expense_id=expense.id,
                    user_id=int(user_id),
                    amount=split_amount
                )
                db.session.add(split)
        else:
            # Custom split - get amounts from form
            for user_id in selected_members:
                custom_amount = request.form.get(f'amount_{user_id}')
                if custom_amount:
                    split = ExpenseSplit(
                        expense_id=expense.id,
                        user_id=int(user_id),
                        amount=float(custom_amount)
                    )
                    db.session.add(split)

        db.session.commit()
        flash('Expense added successfully!', 'success')
        return redirect(url_for('groups.view_group', group_id=group_id))

    members = group.members
    return render_template('expenses/add.html', form=form, group=group, members=members)


@expenses_bp.route('/<int:expense_id>')
@login_required
def view_expense(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    group = expense.group

    # Check if user is a member
    is_member = any(m.user_id == current_user.id for m in group.members)
    if not is_member:
        flash('You are not a member of this group.', 'danger')
        return redirect(url_for('groups.list_groups'))

    return render_template('expenses/view.html', expense=expense, group=group)


@expenses_bp.route('/<int:expense_id>/delete', methods=['POST'])
@login_required
def delete_expense(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    group_id = expense.group_id

    # Only the person who created the expense can delete it
    if expense.paid_by != current_user.id:
        flash('You can only delete expenses you created.', 'danger')
        return redirect(url_for('groups.view_group', group_id=group_id))

    db.session.delete(expense)
    db.session.commit()
    flash('Expense deleted successfully.', 'success')
    return redirect(url_for('groups.view_group', group_id=group_id))


@expenses_bp.route('/settle/<int:group_id>', methods=['GET', 'POST'])
@login_required
def settle_up(group_id):
    group = Group.query.get_or_404(group_id)

    # Check if user is a member
    is_member = any(m.user_id == current_user.id for m in group.members)
    if not is_member:
        flash('You are not a member of this group.', 'danger')
        return redirect(url_for('groups.list_groups'))

    form = SettlementForm()

    if form.validate_on_submit():
        to_user_id = request.form.get('to_user_id')
        settlement = Settlement(
            from_user_id=current_user.id,
            to_user_id=int(to_user_id),
            amount=form.amount.data,
            group_id=group_id,
            note=form.note.data
        )
        db.session.add(settlement)
        db.session.commit()
        flash('Payment recorded successfully!', 'success')
        return redirect(url_for('groups.view_group', group_id=group_id))

    # Calculate who the user owes
    from utils import calculate_group_balances
    balances = calculate_group_balances(group_id)
    user_balances = balances.get(current_user.id, {})

    # Filter to show only people the user owes
    people_owed = {user_id: amount for user_id, amount in user_balances.items() if amount < 0}

    return render_template('expenses/settle.html', form=form, group=group, people_owed=people_owed)
