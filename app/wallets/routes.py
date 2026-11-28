
from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app.wallets import wallets
from app.extensions import db
from app.models import Account


@wallets.route("/")
@login_required
def index():
    accounts = Account.query.filter_by(
        user_id=current_user.id
    ).all()

    return render_template("wallets/index.html", accounts=accounts)


@wallets.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        initial_balance = request.form.get("initial_balance", "").strip()

        if not name:
            flash("Nama dompet wajib diisi.", "danger")
            return redirect(url_for("wallets.add"))

        try:
            initial_balance = int(initial_balance)
            if initial_balance < 0:
                raise ValueError
        except ValueError:
            flash("Saldo awal harus berupa angka bulat dan tidak boleh negatif.", "danger")
            return redirect(url_for("wallets.add"))

        account = Account(
            user_id=current_user.id,
            name=name,
            initial_balance=initial_balance
        )

        db.session.add(account)
        db.session.commit()

        flash("Dompet berhasil ditambahkan.", "success")
        return redirect(url_for("wallets.index"))

    return render_template("wallets/add.html")


@wallets.route("/edit/<int:account_id>", methods=["GET", "POST"])
@login_required
def edit(account_id):
    account = Account.query.filter_by(
        id=account_id,
        user_id=current_user.id
    ).first_or_404()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        initial_balance = request.form.get("initial_balance", "").strip()

        if not name:
            flash("Nama dompet wajib diisi.", "danger")
            return redirect(url_for("wallets.edit", account_id=account.id))

        try:
            initial_balance = int(initial_balance)
            if initial_balance < 0:
                raise ValueError
        except ValueError:
            flash("Saldo awal harus berupa angka bulat dan tidak boleh negatif.", "danger")
            return redirect(url_for("wallets.edit", account_id=account.id))

        account.name = name
        account.initial_balance = initial_balance

        db.session.commit()

        flash("Dompet berhasil diperbarui.", "success")
        return redirect(url_for("wallets.index"))

    return render_template("wallets/edit.html", account=account)


@wallets.route("/delete/<int:account_id>", methods=["POST"])
@login_required
def delete(account_id):
    account = Account.query.filter_by(
        id=account_id,
        user_id=current_user.id
    ).first_or_404()

    if account.transactions:
        flash(
            "Dompet tidak bisa dihapus karena masih memiliki transaksi.",
            "danger"
        )
        return redirect(url_for("wallets.index"))

    db.session.delete(account)
    db.session.commit()

    flash("Dompet berhasil dihapus.", "success")
    return redirect(url_for("wallets.index"))
