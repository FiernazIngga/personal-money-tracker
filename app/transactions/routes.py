from datetime import date

from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app.transactions import transactions
from app.extensions import db
from app.models import Transaction, Account, Category


# Menampilkan daftar transaksi
@transactions.route("/")
@login_required
def index():
    transaction_list = Transaction.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Transaction.transaction_date.desc(),
        Transaction.id.desc()
    ).all()

    return render_template(
        "transactions/index.html",
        transactions=transaction_list
    )


# Menambahkan transaksi
@transactions.route("/add", methods=["GET", "POST"])
@login_required
def add():
    accounts = Account.query.filter_by(
        user_id=current_user.id
    ).order_by(Account.name).all()

    categories = Category.query.filter_by(
        user_id=current_user.id
    ).order_by(Category.type, Category.name).all()

    if request.method == "POST":
        account_id = request.form.get("account_id", type=int)
        category_id = request.form.get("category_id", type=int)
        transaction_type = request.form.get("type", "").strip()
        amount = request.form.get("amount", "").strip()
        description = request.form.get("description", "").strip()
        transaction_date = request.form.get("transaction_date", "").strip()

        # Validasi jenis transaksi
        if transaction_type not in ["income", "expense"]:
            flash("Jenis transaksi tidak valid.", "danger")
            return redirect(url_for("transactions.add"))

        # Validasi nominal
        try:
            amount = int(amount)

            if amount <= 0:
                raise ValueError

        except (ValueError, TypeError):
            flash("Nominal harus berupa angka bulat lebih dari nol.", "danger")
            return redirect(url_for("transactions.add"))

        # Validasi tanggal
        try:
            transaction_date = date.fromisoformat(transaction_date)
        except (ValueError, TypeError):
            flash("Tanggal transaksi tidak valid.", "danger")
            return redirect(url_for("transactions.add"))

        # Pastikan dompet milik pengguna
        account = Account.query.filter_by(
            id=account_id,
            user_id=current_user.id
        ).first()

        if not account:
            flash("Dompet tidak ditemukan.", "danger")
            return redirect(url_for("transactions.add"))

        # Pastikan kategori milik pengguna dan jenisnya sesuai
        category = Category.query.filter_by(
            id=category_id,
            user_id=current_user.id,
            type=transaction_type
        ).first()

        if not category:
            flash("Kategori tidak ditemukan atau jenisnya tidak sesuai.", "danger")
            return redirect(url_for("transactions.add"))

        transaction = Transaction(
            user_id=current_user.id,
            account_id=account.id,
            category_id=category.id,
            type=transaction_type,
            amount=amount,
            description=description,
            transaction_date=transaction_date
        )

        db.session.add(transaction)
        db.session.commit()

        flash("Transaksi berhasil ditambahkan.", "success")
        return redirect(url_for("transactions.index"))

    return render_template(
        "transactions/add.html",
        accounts=accounts,
        categories=categories,
        today=date.today().isoformat()
    )


# Mengedit transaksi
@transactions.route("/edit/<int:transaction_id>", methods=["GET", "POST"])
@login_required
def edit(transaction_id):
    transaction = Transaction.query.filter_by(
        id=transaction_id,
        user_id=current_user.id
    ).first_or_404()

    accounts = Account.query.filter_by(
        user_id=current_user.id
    ).order_by(Account.name).all()

    categories = Category.query.filter_by(
        user_id=current_user.id
    ).order_by(Category.type, Category.name).all()

    if request.method == "POST":
        account_id = request.form.get("account_id", type=int)
        category_id = request.form.get("category_id", type=int)
        transaction_type = request.form.get("type", "").strip()
        amount = request.form.get("amount", "").strip()
        description = request.form.get("description", "").strip()
        transaction_date = request.form.get("transaction_date", "").strip()

        if transaction_type not in ["income", "expense"]:
            flash("Jenis transaksi tidak valid.", "danger")
            return redirect(
                url_for("transactions.edit", transaction_id=transaction.id)
            )

        try:
            amount = int(amount)

            if amount <= 0:
                raise ValueError

        except (ValueError, TypeError):
            flash("Nominal harus berupa angka bulat lebih dari nol.", "danger")
            return redirect(
                url_for("transactions.edit", transaction_id=transaction.id)
            )

        try:
            transaction_date = date.fromisoformat(transaction_date)
        except (ValueError, TypeError):
            flash("Tanggal transaksi tidak valid.", "danger")
            return redirect(
                url_for("transactions.edit", transaction_id=transaction.id)
            )

        account = Account.query.filter_by(
            id=account_id,
            user_id=current_user.id
        ).first()

        if not account:
            flash("Dompet tidak ditemukan.", "danger")
            return redirect(
                url_for("transactions.edit", transaction_id=transaction.id)
            )

        category = Category.query.filter_by(
            id=category_id,
            user_id=current_user.id,
            type=transaction_type
        ).first()

        if not category:
            flash("Kategori tidak ditemukan atau jenisnya tidak sesuai.", "danger")
            return redirect(
                url_for("transactions.edit", transaction_id=transaction.id)
            )

        transaction.account_id = account.id
        transaction.category_id = category.id
        transaction.type = transaction_type
        transaction.amount = amount
        transaction.description = description
        transaction.transaction_date = transaction_date

        db.session.commit()

        flash("Transaksi berhasil diperbarui.", "success")
        return redirect(url_for("transactions.index"))

    return render_template(
        "transactions/edit.html",
        transaction=transaction,
        accounts=accounts,
        categories=categories
    )


# Menghapus transaksi
@transactions.route("/delete/<int:transaction_id>", methods=["POST"])
@login_required
def delete(transaction_id):
    transaction = Transaction.query.filter_by(
        id=transaction_id,
        user_id=current_user.id
    ).first_or_404()

    db.session.delete(transaction)
    db.session.commit()

    flash("Transaksi berhasil dihapus.", "success")
    return redirect(url_for("transactions.index"))
