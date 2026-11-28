
from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app.categories import categories
from app.extensions import db
from app.models import Category


# Menampilkan semua kategori milik pengguna
@categories.route("/")
@login_required
def index():
    category_list = Category.query.filter_by(
        user_id=current_user.id
    ).order_by(Category.type, Category.name).all()

    return render_template(
        "categories/index.html",
        categories=category_list
    )


# Menambahkan kategori
@categories.route("/add", methods=["GET", "POST"])
@login_required
def add():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_type = request.form.get("type", "").strip()

        if not name:
            flash("Nama kategori wajib diisi.", "danger")
            return redirect(url_for("categories.add"))

        if category_type not in ["income", "expense"]:
            flash("Jenis kategori tidak valid.", "danger")
            return redirect(url_for("categories.add"))

        existing_category = Category.query.filter_by(
            user_id=current_user.id,
            name=name,
            type=category_type
        ).first()

        if existing_category:
            flash("Kategori dengan nama dan jenis tersebut sudah ada.", "danger")
            return redirect(url_for("categories.add"))

        category = Category(
            user_id=current_user.id,
            name=name,
            type=category_type
        )

        db.session.add(category)
        db.session.commit()

        flash("Kategori berhasil ditambahkan.", "success")
        return redirect(url_for("categories.index"))

    return render_template("categories/add.html")


# Mengedit kategori
@categories.route("/edit/<int:category_id>", methods=["GET", "POST"])
@login_required
def edit(category_id):
    category = Category.query.filter_by(
        id=category_id,
        user_id=current_user.id
    ).first_or_404()

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        category_type = request.form.get("type", "").strip()

        if not name:
            flash("Nama kategori wajib diisi.", "danger")
            return redirect(
                url_for("categories.edit", category_id=category.id)
            )

        if category_type not in ["income", "expense"]:
            flash("Jenis kategori tidak valid.", "danger")
            return redirect(
                url_for("categories.edit", category_id=category.id)
            )

        # Kategori yang sudah digunakan transaksi tidak boleh
        # diubah jenisnya agar riwayat transaksi tetap konsisten.
        if category.transactions and category_type != category.type:
            flash(
                "Jenis kategori tidak bisa diubah karena sudah digunakan dalam transaksi.",
                "danger"
            )
            return redirect(
                url_for("categories.edit", category_id=category.id)
            )

        existing_category = Category.query.filter(
            Category.user_id == current_user.id,
            Category.name == name,
            Category.type == category_type,
            Category.id != category.id
        ).first()

        if existing_category:
            flash("Kategori dengan nama dan jenis tersebut sudah ada.", "danger")
            return redirect(
                url_for("categories.edit", category_id=category.id)
            )

        category.name = name
        category.type = category_type

        db.session.commit()

        flash("Kategori berhasil diperbarui.", "success")
        return redirect(url_for("categories.index"))

    return render_template(
        "categories/edit.html",
        category=category
    )


# Menghapus kategori
@categories.route("/delete/<int:category_id>", methods=["POST"])
@login_required
def delete(category_id):
    category = Category.query.filter_by(
        id=category_id,
        user_id=current_user.id
    ).first_or_404()

    if category.transactions:
        flash(
            "Kategori tidak bisa dihapus karena masih digunakan dalam transaksi.",
            "danger"
        )
        return redirect(url_for("categories.index"))

    db.session.delete(category)
    db.session.commit()

    flash("Kategori berhasil dihapus.", "success")
    return redirect(url_for("categories.index"))
