from flask_sqlalchemy import SQLAlchemy
from datetime import date

db = SQLAlchemy()


class Position(db.Model):
    __tablename__ = 'position'

    position_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(100))
    salary = db.Column(db.Numeric(10, 2))

    # чтобы в шаблоне можно было писать item.id
    @property
    def id(self):
        return self.position_id

    def __str__(self):
        return self.title or 'Должность'


class Employee(db.Model):
    __tablename__ = 'employee'

    employee_id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(50))
    gender = db.Column(db.String(20))
    birth_date = db.Column(db.Date)
    position_id = db.Column(db.Integer, db.ForeignKey('position.position_id'))

    position = db.relationship('Position')

    @property
    def id(self):
        return self.employee_id

    def __str__(self):
        return self.full_name or 'Сотрудник'


class Book(db.Model):
    __tablename__ = 'book'

    book_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(200))

    @property
    def id(self):
        return self.book_id

    def __str__(self):
        return self.title or 'Книга'


class BookCopy(db.Model):
    __tablename__ = 'book_copy'

    copy_id = db.Column(db.Integer, primary_key=True)
    barcode = db.Column(db.String(50))
    number = db.Column(db.Integer)
    price = db.Column(db.Numeric(10, 2))
    book_id = db.Column(db.Integer, db.ForeignKey('book.book_id'))

    book = db.relationship('Book')

    @property
    def id(self):
        return self.copy_id

    def __str__(self):
        if self.book:
            return f'Экз. {self.copy_id} — {self.book.title}'
        return f'Экз. {self.copy_id}'


class User(db.Model):
    __tablename__ = 'library_user'   # было 'user'

    user_id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(200), nullable=False)
    passport = db.Column(db.String(50))
    birth_date = db.Column(db.Date)
    phone = db.Column(db.String(50))
    gender = db.Column(db.String(20))
    workplace = db.Column(db.String(200))
    registration_date = db.Column(db.Date, default=date.today)
    category = db.Column(db.String(100))
    address = db.Column(db.Text)

    @property
    def id(self):
        return self.user_id

    def __str__(self):
        return self.full_name or 'Пользователь'


class Loan(db.Model):
    __tablename__ = 'loan'

    

    loan_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('library_user.user_id'))
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.employee_id'))
    copy_id = db.Column(db.Integer, db.ForeignKey('book_copy.copy_id'))
    issue_date = db.Column(db.Date)
    due_date = db.Column(db.Date)
    return_date = db.Column(db.Date)
    status = db.Column(db.String(50))

    user = db.relationship('User')
    employee = db.relationship('Employee')
    copy = db.relationship('BookCopy')

    @property
    def id(self):
        return self.loan_id

    def __str__(self):
        return f'Выдача {self.loan_id}'


class Fine(db.Model):
    __tablename__ = 'fine'

    fine_id = db.Column(db.Integer, primary_key=True)
    loan_id = db.Column(db.Integer, db.ForeignKey('loan.loan_id'))
    days_overdue = db.Column(db.Integer)
    daily_rate = db.Column(db.Numeric(10, 2))
    total_amount = db.Column(db.Numeric(10, 2))
    is_paid = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.Date, default=date.today)

    loan = db.relationship('Loan')

    @property
    def id(self):
        return self.fine_id

    def __str__(self):
        return f'Штраф {self.fine_id}'