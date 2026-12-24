import os
from datetime import datetime
from io import BytesIO

from flask import Flask, render_template, request, redirect, send_file, flash
from dotenv import load_dotenv
from sqlalchemy.exc import IntegrityError, DataError

from models import db, Position, Employee, Book, BookCopy, User, Loan, Fine

load_dotenv()

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-me')

db.init_app(app)


# ---------- безопасные преобразования ----------
def to_date(s):
    if s:
        try:
            return datetime.strptime(s, '%Y-%m-%d').date()
        except ValueError:
            return None
    return None

def to_float(s):
    if s:
        try:
            return float(s)
        except ValueError:
            return None
    return None

def to_int(s):
    if s:
        try:
            return int(s)
        except ValueError:
            return None
    return None


# ---------- сохранение с обработкой ошибок БД ----------
def commit_or_flash():
    try:
        db.session.commit()
        return True
    except (IntegrityError, DataError) as e:
        db.session.rollback()
        msg = str(e.orig) if hasattr(e, 'orig') else str(e)
        flash(f'Ошибка базы данных: {msg}', 'error')
        return False


# ================= ГЛАВНАЯ =================
@app.route('/')
def index():
    return render_template('index.html')


# ================= ДОЛЖНОСТИ =================
@app.route('/positions')
def positions_list():
    items = Position.query.all()
    return render_template('list.html', table='positions', items=items)

@app.route('/positions/add', methods=['GET', 'POST'])
def positions_add():
    if request.method == 'POST':
        p = Position(
            title=request.form['title'],
            category=request.form['category'] or None,
            salary=to_float(request.form['salary']),
        )
        db.session.add(p)
        if not commit_or_flash():
            return render_template('form.html', table='positions', item=None)
        return redirect('/positions')
    return render_template('form.html', table='positions', item=None)

@app.route('/positions/edit/<int:id>', methods=['GET', 'POST'])
def positions_edit(id):
    p = Position.query.get(id)
    if request.method == 'POST':
        p.title = request.form['title']
        p.category = request.form['category'] or None
        p.salary = to_float(request.form['salary'])
        if not commit_or_flash():
            return render_template('form.html', table='positions', item=p)
        return redirect('/positions')
    return render_template('form.html', table='positions', item=p)

@app.route('/positions/delete/<int:id>')
def positions_delete(id):
    p = Position.query.get(id)
    db.session.delete(p)
    if not commit_or_flash():
        return redirect('/positions')
    return redirect('/positions')


# ================= СОТРУДНИКИ =================
@app.route('/employees')
def employees_list():
    items = Employee.query.all()
    return render_template('list.html', table='employees', items=items)

@app.route('/employees/add', methods=['GET', 'POST'])
def employees_add():
    if request.method == 'POST':
        e = Employee(
            full_name=request.form['full_name'],
            phone=request.form['phone'] or None,
            gender=request.form['gender'] or None,
            birth_date=to_date(request.form['birth_date']),
            position_id=to_int(request.form['position_id']),
        )
        db.session.add(e)
        if not commit_or_flash():
            positions = Position.query.all()
            return render_template('form.html', table='employees', item=None, positions=positions)
        return redirect('/employees')
    positions = Position.query.all()
    return render_template('form.html', table='employees', item=None, positions=positions)

@app.route('/employees/edit/<int:id>', methods=['GET', 'POST'])
def employees_edit(id):
    e = Employee.query.get(id)
    if request.method == 'POST':
        e.full_name = request.form['full_name']
        e.phone = request.form['phone'] or None
        e.gender = request.form['gender'] or None
        e.birth_date = to_date(request.form['birth_date'])
        e.position_id = to_int(request.form['position_id'])
        if not commit_or_flash():
            positions = Position.query.all()
            return render_template('form.html', table='employees', item=e, positions=positions)
        return redirect('/employees')
    positions = Position.query.all()
    return render_template('form.html', table='employees', item=e, positions=positions)

@app.route('/employees/delete/<int:id>')
def employees_delete(id):
    e = Employee.query.get(id)
    db.session.delete(e)
    if not commit_or_flash():
        return redirect('/employees')
    return redirect('/employees')


# ================= КНИГИ =================
@app.route('/books')
def books_list():
    items = Book.query.all()
    return render_template('list.html', table='books', items=items)

@app.route('/books/add', methods=['GET', 'POST'])
def books_add():
    if request.method == 'POST':
        b = Book(
            title=request.form['title'],
            author=request.form['author'] or None,
        )
        db.session.add(b)
        if not commit_or_flash():
            return render_template('form.html', table='books', item=None)
        return redirect('/books')
    return render_template('form.html', table='books', item=None)

@app.route('/books/edit/<int:id>', methods=['GET', 'POST'])
def books_edit(id):
    b = Book.query.get(id)
    if request.method == 'POST':
        b.title = request.form['title']
        b.author = request.form['author'] or None
        if not commit_or_flash():
            return render_template('form.html', table='books', item=b)
        return redirect('/books')
    return render_template('form.html', table='books', item=b)

@app.route('/books/delete/<int:id>')
def books_delete(id):
    b = Book.query.get(id)
    db.session.delete(b)
    if not commit_or_flash():
        return redirect('/books')
    return redirect('/books')


# ================= ЭКЗЕМПЛЯРЫ КНИГ =================
@app.route('/book_copies')
def book_copies_list():
    items = BookCopy.query.all()
    return render_template('list.html', table='book_copies', items=items)

@app.route('/book_copies/add', methods=['GET', 'POST'])
def book_copies_add():
    if request.method == 'POST':
        c = BookCopy(
            barcode=request.form['barcode'] or None,
            number=to_int(request.form['number']),
            price=to_float(request.form['price']),
            book_id=to_int(request.form['book_id']),
        )
        db.session.add(c)
        if not commit_or_flash():
            books = Book.query.all()
            return render_template('form.html', table='book_copies', item=None, books=books)
        return redirect('/book_copies')
    books = Book.query.all()
    return render_template('form.html', table='book_copies', item=None, books=books)

@app.route('/book_copies/edit/<int:id>', methods=['GET', 'POST'])
def book_copies_edit(id):
    c = BookCopy.query.get(id)
    if request.method == 'POST':
        c.barcode = request.form['barcode'] or None
        c.number = to_int(request.form['number'])
        c.price = to_float(request.form['price'])
        c.book_id = to_int(request.form['book_id'])
        if not commit_or_flash():
            books = Book.query.all()
            return render_template('form.html', table='book_copies', item=c, books=books)
        return redirect('/book_copies')
    books = Book.query.all()
    return render_template('form.html', table='book_copies', item=c, books=books)

@app.route('/book_copies/delete/<int:id>')
def book_copies_delete(id):
    c = BookCopy.query.get(id)
    db.session.delete(c)
    if not commit_or_flash():
        return redirect('/book_copies')
    return redirect('/book_copies')


# ================= ПОЛЬЗОВАТЕЛИ =================
@app.route('/users')
def users_list():
    items = User.query.all()
    return render_template('list.html', table='users', items=items)

@app.route('/users/add', methods=['GET', 'POST'])
def users_add():
    if request.method == 'POST':
        u = User(
            full_name=request.form['full_name'],
            passport=request.form['passport'] or None,
            birth_date=to_date(request.form['birth_date']),
            phone=request.form['phone'] or None,
            gender=request.form['gender'] or None,
            workplace=request.form['workplace'] or None,
            registration_date=to_date(request.form['registration_date']),
            category=request.form['category'] or None,
            address=request.form['address'] or None,
        )
        db.session.add(u)
        if not commit_or_flash():
            return render_template('form.html', table='users', item=None)
        return redirect('/users')
    return render_template('form.html', table='users', item=None)

@app.route('/users/edit/<int:id>', methods=['GET', 'POST'])
def users_edit(id):
    u = User.query.get(id)
    if request.method == 'POST':
        u.full_name = request.form['full_name']
        u.passport = request.form['passport'] or None
        u.birth_date = to_date(request.form['birth_date'])
        u.phone = request.form['phone'] or None
        u.gender = request.form['gender'] or None
        u.workplace = request.form['workplace'] or None
        u.registration_date = to_date(request.form['registration_date'])
        u.category = request.form['category'] or None
        u.address = request.form['address'] or None
        if not commit_or_flash():
            return render_template('form.html', table='users', item=u)
        return redirect('/users')
    return render_template('form.html', table='users', item=u)

@app.route('/users/delete/<int:id>')
def users_delete(id):
    u = User.query.get(id)
    db.session.delete(u)
    if not commit_or_flash():
        return redirect('/users')
    return redirect('/users')


# ================= ВЫДАЧИ =================
@app.route('/loans')
def loans_list():
    items = Loan.query.all()
    return render_template('list.html', table='loans', items=items)

@app.route('/loans/add', methods=['GET', 'POST'])
def loans_add():
    if request.method == 'POST':
        l = Loan(
            user_id=to_int(request.form['user_id']),
            employee_id=to_int(request.form['employee_id']),
            copy_id=to_int(request.form['copy_id']),
            issue_date=to_date(request.form['issue_date']),
            due_date=to_date(request.form['due_date']),
            return_date=to_date(request.form['return_date']),
            status=request.form['status'] or None,
        )
        db.session.add(l)
        if not commit_or_flash():
            users = User.query.all()
            employees = Employee.query.all()
            copies = BookCopy.query.all()
            return render_template('form.html', table='loans', item=None,
                                   users=users, employees=employees, copies=copies)
        return redirect('/loans')
    users = User.query.all()
    employees = Employee.query.all()
    copies = BookCopy.query.all()
    return render_template('form.html', table='loans', item=None,
                           users=users, employees=employees, copies=copies)

@app.route('/loans/edit/<int:id>', methods=['GET', 'POST'])
def loans_edit(id):
    l = Loan.query.get(id)
    if request.method == 'POST':
        l.user_id = to_int(request.form['user_id'])
        l.employee_id = to_int(request.form['employee_id'])
        l.copy_id = to_int(request.form['copy_id'])
        l.issue_date = to_date(request.form['issue_date'])
        l.due_date = to_date(request.form['due_date'])
        l.return_date = to_date(request.form['return_date'])
        l.status = request.form['status'] or None
        if not commit_or_flash():
            users = User.query.all()
            employees = Employee.query.all()
            copies = BookCopy.query.all()
            return render_template('form.html', table='loans', item=l,
                                   users=users, employees=employees, copies=copies)
        return redirect('/loans')
    users = User.query.all()
    employees = Employee.query.all()
    copies = BookCopy.query.all()
    return render_template('form.html', table='loans', item=l,
                           users=users, employees=employees, copies=copies)

@app.route('/loans/delete/<int:id>')
def loans_delete(id):
    l = Loan.query.get(id)
    db.session.delete(l)
    if not commit_or_flash():
        return redirect('/loans')
    return redirect('/loans')


# ================= ШТРАФЫ =================
@app.route('/fines')
def fines_list():
    items = Fine.query.all()
    return render_template('list.html', table='fines', items=items)

@app.route('/fines/add', methods=['GET', 'POST'])
def fines_add():
    if request.method == 'POST':
        f = Fine(
            loan_id=to_int(request.form['loan_id']),
            days_overdue=to_int(request.form['days_overdue']),
            daily_rate=to_float(request.form['daily_rate']),
            total_amount=to_float(request.form['total_amount']),
            is_paid='is_paid' in request.form,
            created_at=to_date(request.form['created_at']),
        )
        db.session.add(f)
        if not commit_or_flash():
            loans = Loan.query.all()
            return render_template('form.html', table='fines', item=None, loans=loans)
        return redirect('/fines')
    loans = Loan.query.all()
    return render_template('form.html', table='fines', item=None, loans=loans)

@app.route('/fines/edit/<int:id>', methods=['GET', 'POST'])
def fines_edit(id):
    f = Fine.query.get(id)
    if request.method == 'POST':
        f.loan_id = to_int(request.form['loan_id'])
        f.days_overdue = to_int(request.form['days_overdue'])
        f.daily_rate = to_float(request.form['daily_rate'])
        f.total_amount = to_float(request.form['total_amount'])
        f.is_paid = 'is_paid' in request.form
        f.created_at = to_date(request.form['created_at'])
        if not commit_or_flash():
            loans = Loan.query.all()
            return render_template('form.html', table='fines', item=f, loans=loans)
        return redirect('/fines')
    loans = Loan.query.all()
    return render_template('form.html', table='fines', item=f, loans=loans)

@app.route('/fines/delete/<int:id>')
def fines_delete(id):
    f = Fine.query.get(id)
    db.session.delete(f)
    if not commit_or_flash():
        return redirect('/fines')
    return redirect('/fines')


# ================= ЭКСПОРТ =================
@app.route('/export/<table>/<fmt>')
def export_table(table, fmt):
    model_map = {
        'positions': Position,
        'employees': Employee,
        'books': Book,
        'book_copies': BookCopy,
        'users': User,
        'loans': Loan,
        'fines': Fine,
    }
    if table not in model_map:
        return 'Неизвестная таблица', 404

    items = model_map[table].query.all()
    headers, rows = build_export_data(table, items)

    if fmt == 'xlsx':
        return export_xlsx(table, headers, rows)
    elif fmt == 'pdf':
        return export_pdf(table, headers, rows)
    return 'Неизвестный формат', 404


def build_export_data(table, items):
    if table == 'positions':
        headers = ['ID', 'Наименование', 'Категория', 'Зарплата']
        rows = [[i.position_id, i.title, i.category, i.salary] for i in items]
    elif table == 'employees':
        headers = ['ID', 'ФИО', 'Телефон', 'Пол', 'Дата рождения', 'Должность']
        rows = [[i.employee_id, i.full_name, i.phone, i.gender,
                 i.birth_date, i.position.title if i.position else ''] for i in items]
    elif table == 'books':
        headers = ['ID', 'Название', 'Автор']
        rows = [[i.book_id, i.title, i.author] for i in items]
    elif table == 'book_copies':
        headers = ['ID', 'Штрих-код', 'Номер', 'Цена', 'Книга']
        rows = [[i.copy_id, i.barcode, i.number, i.price,
                 i.book.title if i.book else ''] for i in items]
    elif table == 'users':
        headers = ['ID', 'ФИО', 'Телефон', 'Категория']
        rows = [[i.user_id, i.full_name, i.phone, i.category] for i in items]
    elif table == 'loans':
        headers = ['ID', 'Пользователь', 'Сотрудник', 'Экземпляр',
                   'Выдана', 'Срок', 'Возврат', 'Статус']
        rows = [[i.loan_id,
                 i.user.full_name if i.user else '',
                 i.employee.full_name if i.employee else '',
                 i.copy.barcode if i.copy else '',
                 i.issue_date, i.due_date, i.return_date, i.status]
                for i in items]
    elif table == 'fines':
        headers = ['ID', 'Выдача', 'Дней', 'Сумма', 'Оплачено', 'Дата']
        rows = [[i.fine_id, i.loan_id, i.days_overdue, i.total_amount,
                 'Да' if i.is_paid else 'Нет', i.created_at] for i in items]
    else:
        headers, rows = [], []

    def norm(v):
        if v is None:
            return ''
        if hasattr(v, 'strftime'):
            return v.strftime('%Y-%m-%d')
        return str(v)

    rows = [[norm(c) for c in r] for r in rows]
    return headers, rows


def export_xlsx(table, headers, rows):
    from openpyxl import Workbook
    wb = Workbook()
    ws = wb.active
    ws.title = table[:31]
    ws.append(headers)
    for r in rows:
        ws.append(r)

    for col in ws.columns:
        max_len = max(len(str(c.value)) if c.value else 0 for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 2, 40)

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return send_file(
        buf,
        as_attachment=True,
        download_name=f'{table}.xlsx',
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )


def export_pdf(table, headers, rows):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph

    font_path = os.path.join(os.path.dirname(__file__), 'DejaVuSans.ttf')
    font_name = 'Helvetica'
    if os.path.exists(font_path):
        pdfmetrics.registerFont(TTFont('DejaVu', font_path))
        font_name = 'DejaVu'

    buf = BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=landscape(A4),
        leftMargin=10*mm, rightMargin=10*mm,
        topMargin=10*mm, bottomMargin=10*mm,
    )

    styles = getSampleStyleSheet()
    title = Paragraph(f'<b>{table}</b>', styles['Title'])

    data = [headers] + rows
    tbl = Table(data, repeatRows=1)
    tbl.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), font_name),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1b365d')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.3, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f4f6fa')]),
    ]))

    doc.build([title, tbl])
    buf.seek(0)
    return send_file(
        buf,
        as_attachment=True,
        download_name=f'{table}.pdf',
        mimetype='application/pdf'
    )


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)