
from datetime import date

from flask import Flask, render_template
from flask_login import login_required, current_user
from sqlalchemy import func
from werkzeug.middleware.proxy_fix import ProxyFix

from config import Config
from app.extensions import db, login_manager, csrf


def create_app():
    app = Flask(__name__)
    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_prefix=1
    )

    app.config.from_object(Config)

    # Inisialisasi extension
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"

    # Blueprint autentikasi
    from app.auth import auth
    app.register_blueprint(auth)

    # Blueprint dompet
    from app.wallets import wallets
    app.register_blueprint(wallets)

    # Blueprint kategori
    from app.categories import categories
    app.register_blueprint(categories)

    # Blueprint transaksi
    from app.transactions import transactions
    app.register_blueprint(transactions)

    # User loader Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        return db.session.get(User, int(user_id))

    # Halaman utama
    @app.route("/")
    def index():
        return render_template("index.html")

    # Dashboard keuangan
    @app.route("/dashboard")
    @login_required
    def dashboard():
        today = date.today()
        month_start = today.replace(day=1)

        if today.month == 12:
            next_month = today.replace(
                year=today.year + 1,
                month=1,
                day=1
            )
        else:
            next_month = today.replace(
                month=today.month + 1,
                day=1
            )

        # Total saldo seluruh dompet
        from app.models import Account, Transaction

        accounts = Account.query.filter_by(
            user_id=current_user.id
        ).all()

        total_balance = sum(
            account.current_balance for account in accounts
        )

        # Total pemasukan bulan ini
        total_income = db.session.query(
            func.coalesce(func.sum(Transaction.amount), 0)
        ).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == "income",
            Transaction.transaction_date >= month_start,
            Transaction.transaction_date < next_month
        ).scalar()

        # Total pengeluaran bulan ini
        total_expense = db.session.query(
            func.coalesce(func.sum(Transaction.amount), 0)
        ).filter(
            Transaction.user_id == current_user.id,
            Transaction.type == "expense",
            Transaction.transaction_date >= month_start,
            Transaction.transaction_date < next_month
        ).scalar()

        monthly_balance = total_income - total_expense

        # Lima transaksi terbaru
        recent_transactions = Transaction.query.filter_by(
            user_id=current_user.id
        ).order_by(
            Transaction.transaction_date.desc(),
            Transaction.id.desc()
        ).limit(5).all()

        return render_template(
            "dashboard.html",
            total_balance=total_balance,
            total_income=total_income,
            total_expense=total_expense,
            monthly_balance=monthly_balance,
            recent_transactions=recent_transactions,
            accounts=accounts,
            month_name=today.strftime("%B %Y")
        )

    # Membuat tabel database jika belum tersedia
    from app import models

    with app.app_context():
        db.create_all()

    return app
