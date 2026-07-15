"""
RequestLog - система управления заявками клиентов
Версия 1.1 - добавлено редактирование заявок
"""

import re
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_



app = Flask(__name__)
app.secret_key = "dev-secret-key"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///requestlog.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


def is_valid_email(email: str) -> bool:
    """
    Проверяет корректность email адреса

    Args:
        email: email для проверки

    Returns:
        True если email валидный, False если нет
    """
    pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
    return re.fullmatch(pattern, email) is not None


class ClientRequest(db.Model):
    """Модель заявки клиента в базе данных"""

    __tablename__ = "client_requests"

    id = db.Column(db.Integer, primary_key=True)

    client_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(50), nullable=True)

    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)

    status = db.Column(db.String(30), default="new")

    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

    STATUSES = {
        "new": "🟢 New",
        "in_progress": "🟡 In Progress",
        "completed": "🔵 Completed",
        "cancelled": "🔴 Cancelled"
    }

    def get_status_display(self):
        """Возвращает отображаемое имя статуса"""
        return self.STATUSES.get(self.status, self.status)

    def __repr__(self):
        return f"<ClientRequest {self.id}: {self.subject[:50]}>"


# ---------- МАРШРУТЫ ----------

@app.route("/")
def index():
    """
    Главная страница - список заявок
    Поддерживает фильтрацию по статусу и поиск
    """

    status = request.args.get("status", "all")
    search = request.args.get("search", "").strip()

    query = ClientRequest.query

    if status != "all":
        query = query.filter_by(status=status)

    if search:
        query = query.filter(
            or_(
                ClientRequest.client_name.ilike(f"%{search}%"),
                ClientRequest.email.ilike(f"%{search}%"),
                ClientRequest.subject.ilike(f"%{search}%"),
            )
        )

    requests_list = query.order_by(ClientRequest.id.desc()).all()

    stats = {
        "total": ClientRequest.query.count(),
        "new": ClientRequest.query.filter_by(status="new").count(),
        "in_progress": ClientRequest.query.filter_by(status="in_progress").count(),
        "completed": ClientRequest.query.filter_by(status="completed").count(),
        "cancelled": ClientRequest.query.filter_by(status="cancelled").count(),
    }

    return render_template(
        "index.html",
        requests_list=requests_list,
        status=status,
        search=search,
        stats=stats
    )


@app.route("/requests/create", methods=["GET", "POST"])
def create_request():
    """Создание новой заявки"""

    if request.method == "POST":
        client_name = request.form.get("client_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not client_name:
            flash("Client name is required.", "error")
            return redirect(url_for("create_request"))

        if not email:
            flash("Email is required.", "error")
            return redirect(url_for("create_request"))

        if not is_valid_email(email):
            flash("Please enter a valid email address (e.g., name@example.com).", "error")
            return redirect(url_for("create_request"))

        if not subject:
            flash("Subject is required.", "error")
            return redirect(url_for("create_request"))

        if not message:
            flash("Message is required.", "error")
            return redirect(url_for("create_request"))

        new_request = ClientRequest(
            client_name=client_name,
            email=email,
            phone=phone if phone else None,
            subject=subject,
            message=message
        )

        db.session.add(new_request)
        db.session.commit()

        flash(f"Request #{new_request.id} created successfully!", "success")
        return redirect(url_for("index"))

    return render_template("create_request.html")


@app.route("/requests/<int:request_id>")
def request_detail(request_id):
    """Детальная страница заявки"""

    client_request = db.session.get(ClientRequest, request_id)

    if client_request is None:
        flash("Request not found.", "error")
        return redirect(url_for("index"))

    return render_template("request_detail.html", client_request=client_request)


@app.route("/requests/<int:request_id>/edit", methods=["GET", "POST"])
def edit_request(request_id):
    """
    Редактирование заявки
    GET - показать форму редактирования
    POST - сохранить изменения
    """

    client_request = db.session.get(ClientRequest, request_id)

    if client_request is None:
        flash("Request not found.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        client_name = request.form.get("client_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not client_name:
            flash("Client name is required.", "error")
            return redirect(url_for("edit_request", request_id=request_id))

        if not email:
            flash("Email is required.", "error")
            return redirect(url_for("edit_request", request_id=request_id))

        if not is_valid_email(email):
            flash("Please enter a valid email address.", "error")
            return redirect(url_for("edit_request", request_id=request_id))

        if not subject:
            flash("Subject is required.", "error")
            return redirect(url_for("edit_request", request_id=request_id))

        if not message:
            flash("Message is required.", "error")
            return redirect(url_for("edit_request", request_id=request_id))

        client_request.client_name = client_name
        client_request.email = email
        client_request.phone = phone if phone else None
        client_request.subject = subject
        client_request.message = message

        db.session.commit()

        flash("Request updated successfully.", "success")
        return redirect(url_for("request_detail", request_id=request_id))

    return render_template("edit_request.html", client_request=client_request)


@app.route("/requests/<int:request_id>/status", methods=["POST"])
def update_status(request_id):
    """Обновление статуса заявки"""

    client_request = db.session.get(ClientRequest, request_id)

    if client_request is None:
        flash("Request not found.", "error")
        return redirect(url_for("index"))

    new_status = request.form.get("status")
    allowed_statuses = ["new", "in_progress", "completed", "cancelled"]

    if new_status not in allowed_statuses:
        flash("Invalid status.", "error")
        return redirect(url_for("request_detail", request_id=request_id))

    old_status = client_request.status
    client_request.status = new_status
    db.session.commit()

    flash(f"Status changed from {old_status} to {new_status}.", "success")
    return redirect(url_for("request_detail", request_id=request_id))


@app.route("/requests/<int:request_id>/delete", methods=["POST"])
def delete_request(request_id):
    """Удаление заявки"""

    client_request = db.session.get(ClientRequest, request_id)

    if client_request is None:
        flash("Request not found.", "error")
        return redirect(url_for("index"))

    subject = client_request.subject
    db.session.delete(client_request)
    db.session.commit()

    flash(f"Request '{subject[:50]}' deleted successfully.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("✅ Database initialized successfully!")

    print("🚀 Starting RequestLog server...")
    print("📱 Open http://127.0.0.1:5000/ in your browser")
    app.run(debug=True)