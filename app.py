"""IshTop - ish qidirish platformasi. Asosiy Flask ilovasi."""
import os
from functools import wraps

from flask import (Flask, abort, flash, jsonify, redirect, render_template,
                   request, send_from_directory, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

from ai import recommend
from database import init_db, query, run
from seed import seed_jobs

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-kalit-almashtiring")

# Ilova ishga tushganda baza va namunaviy ma'lumotlar tayyorlanadi
init_db()
seed_jobs()


def login_required(view):
    """Sahifani faqat tizimga kirgan foydalanuvchilarga ochadi."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Avval tizimga kiring.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def search_jobs(q="", city="", category=""):
    """Qidiruv so'zi va filtrlar bo'yicha vakansiyalarni qaytaradi."""
    sql, args = "SELECT * FROM jobs WHERE 1=1", []
    if q:
        sql += " AND (title LIKE ? OR company LIKE ? OR skills LIKE ?)"
        args += [f"%{q}%"] * 3
    if city:
        sql += " AND city = ?"
        args.append(city)
    if category:
        sql += " AND category = ?"
        args.append(category)
    return query(sql + " ORDER BY id DESC", args)


@app.route("/")
def index():
    """Bosh sahifa: vakansiyalar ro'yxati, qidiruv va filtrlar."""
    q = request.args.get("q", "").strip()
    city = request.args.get("city", "")
    category = request.args.get("category", "")
    cities = [r["city"] for r in query("SELECT DISTINCT city FROM jobs ORDER BY city")]
    cats = [r["category"] for r in query("SELECT DISTINCT category FROM jobs ORDER BY category")]
    return render_template("index.html", jobs=search_jobs(q, city, category),
                           cities=cities, cats=cats, q=q, city=city, category=category)


@app.route("/job/<int:job_id>")
def job_detail(job_id):
    """Bitta vakansiya sahifasi."""
    job = query("SELECT * FROM jobs WHERE id=?", (job_id,), one=True)
    if not job:
        abort(404)
    applied = False
    if "user_id" in session:
        applied = bool(query("SELECT 1 FROM applications WHERE user_id=? AND job_id=?",
                             (session["user_id"], job_id), one=True))
    return render_template("job.html", job=job, applied=applied)


@app.route("/register", methods=["GET", "POST"])
def register():
    """Ro'yxatdan o'tish: ma'lumotlarni tekshiradi va yangi foydalanuvchi yaratadi."""
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or "@" not in email or len(password) < 6:
            flash("Ism, to'g'ri email va kamida 6 belgili parol kiriting.", "error")
        elif query("SELECT 1 FROM users WHERE email=?", (email,), one=True):
            flash("Bu email allaqachon ro'yxatdan o'tgan. Kirish sahifasidan foydalaning.", "error")
        else:
            uid = run("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                      (name, email, generate_password_hash(password)))
            session.update(user_id=uid, user_name=name)
            return redirect(url_for("profile"))
    return render_template("auth.html", mode="register")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Tizimga kirish: email va parolni tekshiradi."""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = query("SELECT * FROM users WHERE email=?", (email,), one=True)
        if user and check_password_hash(user["password"], request.form.get("password", "")):
            session.update(user_id=user["id"], user_name=user["name"])
            return redirect(url_for("index"))
        flash("Email yoki parol noto'g'ri.", "error")
    return render_template("auth.html", mode="login")


@app.route("/logout")
def logout():
    """Tizimdan chiqish."""
    session.clear()
    return redirect(url_for("index"))


@app.route("/apply/<int:job_id>", methods=["POST"])
@login_required
def apply(job_id):
    """Foydalanuvchi nomidan vakansiyaga ariza yuboradi (takroriy ariza qo'shilmaydi)."""
    if not query("SELECT 1 FROM jobs WHERE id=?", (job_id,), one=True):
        abort(404)
    run("INSERT OR IGNORE INTO applications(user_id,job_id) VALUES(?,?)", (session["user_id"], job_id))
    flash("Ariza yuborildi.", "ok")
    return redirect(url_for("job_detail", job_id=job_id))


def render_profile(ai_text=None):
    """Profil sahifasini tayyorlaydi: ko'nikmalar, arizalar va AI natijasi."""
    uid = session["user_id"]
    user = query("SELECT * FROM users WHERE id=?", (uid,), one=True)
    if not user:  # baza yangilangan bo'lsa, eski sessiya tozalanadi
        session.clear()
        return redirect(url_for("login"))
    apps = query("SELECT j.id, j.title, j.company, a.created FROM applications a "
                 "JOIN jobs j ON j.id=a.job_id WHERE a.user_id=? ORDER BY a.id DESC", (uid,))
    return render_template("profile.html", user=user, apps=apps, ai_text=ai_text)


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """Profil: ko'nikmalarni ko'rish va saqlash."""
    if request.method == "POST":
        run("UPDATE users SET skills=? WHERE id=?",
            (request.form.get("skills", "").strip(), session["user_id"]))
        flash("Ko'nikmalar saqlandi.", "ok")
    return render_profile()


@app.route("/ai", methods=["POST"])
@login_required
def ai_match():
    """Sun'iy intellekt yordamida foydalanuvchiga mos ishlarni topadi."""
    user = query("SELECT skills FROM users WHERE id=?", (session["user_id"],), one=True)
    if not user or not user["skills"]:
        flash("Avval ko'nikmalaringizni yozib saqlang.", "error")
        return redirect(url_for("profile"))
    return render_profile(ai_text=recommend(user["skills"], query("SELECT * FROM jobs")))


@app.route("/api/jobs")
def api_jobs():
    """API: vakansiyalar ro'yxati (?q=, ?city=, ?category= filtrlari bilan)."""
    jobs = search_jobs(request.args.get("q", ""), request.args.get("city", ""),
                       request.args.get("category", ""))
    return jsonify([dict(j) for j in jobs])


@app.route("/api/jobs/<int:job_id>")
def api_job(job_id):
    """API: bitta vakansiya ma'lumoti."""
    job = query("SELECT * FROM jobs WHERE id=?", (job_id,), one=True)
    if not job:
        return jsonify(error="Vakansiya topilmadi"), 404
    return jsonify(dict(job))


@app.route("/sw.js")
def service_worker():
    """Service worker faylini ildiz manzildan beradi (PWA uchun shart)."""
    return send_from_directory(app.static_folder, "sw.js", mimetype="application/javascript")


@app.route("/offline")
def offline():
    """Internet uzilganda ko'rsatiladigan sahifa."""
    return render_template("error.html", code="Aloqa yo'q", text="Internetga ulanib, qayta urinib ko'ring.")


@app.after_request
def allow_api_calls(resp):
    """Boshqa dasturlar /api manzillarini chaqira olishi uchun CORS ruxsati beradi."""
    if request.path.startswith("/api/"):
        resp.headers["Access-Control-Allow-Origin"] = "*"
    return resp


@app.errorhandler(404)
def not_found(_):
    """404 xatolik sahifasi."""
    return render_template("error.html", code=404, text="Bunday sahifa topilmadi."), 404


@app.errorhandler(500)
def server_error(_):
    """500 xatolik sahifasi."""
    return render_template("error.html", code=500, text="Serverda xatolik. Keyinroq urinib ko'ring."), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
