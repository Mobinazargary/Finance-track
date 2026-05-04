from flask import Flask, render_template, request, redirect
import sqlite3
import os
from datetime import datetime, timedelta

app = Flask(__name__)

def get_db():
    return sqlite3.connect('db.sqlite')


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS income (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        amount REAL,
        category TEXT,
        date TEXT,
        note TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        amount REAL,
        date TEXT
    )
    """)

    conn.commit()


@app.route('/')
def index():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM income ORDER BY date DESC")
    data = cur.fetchall()

    cur.execute("SELECT SUM(amount) FROM income")
    total = cur.fetchone()[0] or 0

    cur.execute("SELECT * FROM payments ORDER BY date DESC")
    payments = cur.fetchall()

    cur.execute("SELECT SUM(amount) FROM payments")
    paid = cur.fetchone()[0] or 0

    remaining = total - paid

    cur.execute("""
    SELECT strftime('%Y-%m', date), SUM(amount)
    FROM income
    GROUP BY strftime('%Y-%m', date)
    ORDER BY strftime('%Y-%m', date) DESC
    """)
    monthly = cur.fetchall()

    grouped_data = {}
    for row in data:
        month = row[3][:7]
        grouped_data.setdefault(month, []).append(row)

    # OFF DAYS
    selected_month = request.args.get('month') or datetime.now().strftime('%Y-%m')
    year, month = map(int, selected_month.split('-'))
    start = datetime(year, month, 1)

    today = datetime.now()

    if year == today.year and month == today.month:
        end = today
    else:
        if month == 12:
            end = datetime(year+1, 1, 1) - timedelta(days=1)
        else:
            end = datetime(year, month+1, 1) - timedelta(days=1)

    income_days = set()
    for row in data:
        if row[3].startswith(selected_month):
            income_days.add(row[3])

    off_list = []
    current = start

    while current <= end:
        d = current.strftime("%Y-%m-%d")
        if d not in income_days:
            off_list.append(d)
        current += timedelta(days=1)

    return render_template(
        'index.html',
        total=total,
        monthly=monthly,
        grouped_data=grouped_data,
        payments=payments,
        paid=paid,
        remaining=remaining,
        selected_month=selected_month,
        off_list=off_list,
        off_count=len(off_list)
    )


@app.route('/add', methods=['POST'])
def add():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO income (amount, category, date, note)
    VALUES (?, ?, ?, ?)
    """, (
        request.form['amount'],
        request.form['category'],
        request.form['date'],
        request.form['note']
    ))

    conn.commit()
    return redirect('/#records')


@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("DELETE FROM income WHERE id=?", (id,))
    conn.commit()

    return redirect('/#records')


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = get_db()
    cur = conn.cursor()

    if request.method == 'POST':
        cur.execute("""
        UPDATE income
        SET amount=?, category=?, date=?, note=?
        WHERE id=?
        """, (
            request.form['amount'],
            request.form['category'],
            request.form['date'],
            request.form['note'],
            id
        ))
        conn.commit()
        return redirect('/#records')

    cur.execute("SELECT * FROM income WHERE id=?", (id,))
    record = cur.fetchone()

    return render_template('edit.html', record=record)


@app.route('/add_payment', methods=['POST'])
def add_payment():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO payments (amount, date)
    VALUES (?, ?)
    """, (
        request.form['amount'],
        request.form['date']
    ))

    conn.commit()
    return redirect('/#financial')


@app.route('/delete_payment/<int:id>')
def delete_payment(id):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("DELETE FROM payments WHERE id=?", (id,))
    conn.commit()

    return redirect('/#financial')


if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 5001)))