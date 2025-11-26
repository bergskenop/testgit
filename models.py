from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    group_memberships = db.relationship('GroupMember', back_populates='user', cascade='all, delete-orphan')
    expenses_paid = db.relationship('Expense', back_populates='paid_by_user', foreign_keys='Expense.paid_by')
    expense_splits = db.relationship('ExpenseSplit', back_populates='user', cascade='all, delete-orphan')
    settlements_from = db.relationship('Settlement', foreign_keys='Settlement.from_user_id', back_populates='from_user')
    settlements_to = db.relationship('Settlement', foreign_keys='Settlement.to_user_id', back_populates='to_user')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class Group(db.Model):
    __tablename__ = 'groups'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))

    # Relationships
    members = db.relationship('GroupMember', back_populates='group', cascade='all, delete-orphan')
    expenses = db.relationship('Expense', back_populates='group', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Group {self.name}>'


class GroupMember(db.Model):
    __tablename__ = 'group_members'

    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    group = db.relationship('Group', back_populates='members')
    user = db.relationship('User', back_populates='group_memberships')

    __table_args__ = (db.UniqueConstraint('group_id', 'user_id', name='unique_group_member'),)

    def __repr__(self):
        return f'<GroupMember group_id={self.group_id} user_id={self.user_id}>'


class Expense(db.Model):
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    paid_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expense_date = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    paid_by_user = db.relationship('User', back_populates='expenses_paid', foreign_keys=[paid_by])
    group = db.relationship('Group', back_populates='expenses')
    splits = db.relationship('ExpenseSplit', back_populates='expense', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Expense {self.description} ${self.amount}>'


class ExpenseSplit(db.Model):
    __tablename__ = 'expense_splits'

    id = db.Column(db.Integer, primary_key=True)
    expense_id = db.Column(db.Integer, db.ForeignKey('expenses.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)  # How much this user owes for this expense

    # Relationships
    expense = db.relationship('Expense', back_populates='splits')
    user = db.relationship('User', back_populates='expense_splits')

    def __repr__(self):
        return f'<ExpenseSplit expense_id={self.expense_id} user_id={self.user_id} amount=${self.amount}>'


class Settlement(db.Model):
    __tablename__ = 'settlements'

    id = db.Column(db.Integer, primary_key=True)
    from_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    to_user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.id'), nullable=True)
    settled_at = db.Column(db.DateTime, default=datetime.utcnow)
    note = db.Column(db.String(200))

    # Relationships
    from_user = db.relationship('User', foreign_keys=[from_user_id], back_populates='settlements_from')
    to_user = db.relationship('User', foreign_keys=[to_user_id], back_populates='settlements_to')

    def __repr__(self):
        return f'<Settlement from={self.from_user_id} to={self.to_user_id} amount=${self.amount}>'
