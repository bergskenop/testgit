from collections import defaultdict
from models import Expense, ExpenseSplit, Settlement, Group, GroupMember

def calculate_group_balances(group_id):
    """
    Calculate balances for a specific group.
    Returns a dictionary: {user_id: {other_user_id: amount}}
    Positive amount means user_id is owed by other_user_id
    Negative amount means user_id owes to other_user_id
    """
    # Get all group members
    group = Group.query.get(group_id)
    if not group:
        return {}

    member_ids = [m.user_id for m in group.members]

    # Initialize balance matrix
    balances = defaultdict(lambda: defaultdict(float))

    # Process all expenses in the group
    expenses = Expense.query.filter_by(group_id=group_id).all()

    for expense in expenses:
        paid_by = expense.paid_by
        # Get all splits for this expense
        splits = ExpenseSplit.query.filter_by(expense_id=expense.id).all()

        for split in splits:
            if split.user_id != paid_by:
                # This user owes the payer
                balances[paid_by][split.user_id] += split.amount
                balances[split.user_id][paid_by] -= split.amount

    # Process settlements to reduce balances
    settlements = Settlement.query.filter_by(group_id=group_id).all()

    for settlement in settlements:
        from_user = settlement.from_user_id
        to_user = settlement.to_user_id
        amount = settlement.amount

        # Reduce the debt
        balances[to_user][from_user] -= amount
        balances[from_user][to_user] += amount

    # Simplify: net out balances between pairs of users
    simplified = defaultdict(lambda: defaultdict(float))
    processed = set()

    for user1 in balances:
        for user2 in balances[user1]:
            if (user1, user2) not in processed and (user2, user1) not in processed:
                balance1 = balances[user1][user2]
                balance2 = balances[user2][user1]
                net_balance = balance1 + balance2

                if abs(net_balance) > 0.01:  # Ignore very small amounts
                    if net_balance > 0:
                        simplified[user1][user2] = net_balance
                    else:
                        simplified[user2][user1] = abs(net_balance)

                processed.add((user1, user2))
                processed.add((user2, user1))

    return dict(simplified)


def calculate_user_balances(user_id):
    """
    Calculate overall balances for a user across all their groups.
    Returns a dictionary: {other_user_id: amount}
    Positive amount means user is owed by other_user
    Negative amount means user owes to other_user
    """
    # Get all groups the user is a member of
    memberships = GroupMember.query.filter_by(user_id=user_id).all()
    group_ids = [m.group_id for m in memberships]

    overall_balances = defaultdict(float)

    for group_id in group_ids:
        group_balances = calculate_group_balances(group_id)

        # Add this user's balances from this group
        if user_id in group_balances:
            for other_user, amount in group_balances[user_id].items():
                overall_balances[other_user] += amount

        # Check if others owe this user
        for other_user, debts in group_balances.items():
            if user_id in debts:
                overall_balances[other_user] -= debts[user_id]

    # Filter out zero balances
    return {user: amount for user, amount in overall_balances.items() if abs(amount) > 0.01}


def get_simplified_debts(group_id):
    """
    Get a simplified list of who should pay whom to settle all debts.
    Returns a list of tuples: [(from_user_id, to_user_id, amount)]
    """
    balances = calculate_group_balances(group_id)

    # Calculate net balance for each user
    net_balances = defaultdict(float)
    for user in balances:
        for other_user, amount in balances[user].items():
            net_balances[user] += amount

    # Separate creditors (positive balance) and debtors (negative balance)
    creditors = [(user, amount) for user, amount in net_balances.items() if amount > 0.01]
    debtors = [(user, -amount) for user, amount in net_balances.items() if amount < -0.01]

    # Sort by amount
    creditors.sort(key=lambda x: x[1], reverse=True)
    debtors.sort(key=lambda x: x[1], reverse=True)

    # Generate simplified transactions
    transactions = []
    i, j = 0, 0

    while i < len(creditors) and j < len(debtors):
        creditor, credit = creditors[i]
        debtor, debt = debtors[j]

        amount = min(credit, debt)
        transactions.append((debtor, creditor, round(amount, 2)))

        creditors[i] = (creditor, credit - amount)
        debtors[j] = (debtor, debt - amount)

        if creditors[i][1] < 0.01:
            i += 1
        if debtors[j][1] < 0.01:
            j += 1

    return transactions
