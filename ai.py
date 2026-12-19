"""Sun'iy intellekt moduli: ko'nikmalarga mos vakansiyalarni tavsiya qiladi."""
import os
import requests

API_URL = "https://api.anthropic.com/v1/messages"
MODEL = os.environ.get("AI_MODEL", "claude-sonnet-5-5")


def _tokens(text):
    """Vergul bilan ajratilgan matnni kichik harfli ko'nikmalar to'plamiga aylantiradi."""
    return {s.strip().lower() for s in text.replace(";", ",").split(",") if s.strip()}


def _score(skills, job):
    """Foydalanuvchi ko'nikmalari bilan vakansiya talablari mosligini sanaydi."""
    return len(_tokens(skills) & _tokens(job["skills"]))


def _fallback(skills, jobs):
    """AI kaliti bo'lmasa yoki xato chiqsa: oddiy moslik hisobi bilan tavsiya beradi."""
    top = sorted(jobs, key=lambda j: _score(skills, j), reverse=True)[:3]
    lines = [f"{j['title']} ({j['company']}): {_score(skills, j)} ta ko'nikma mos" for j in top]
    return "Sizga eng mos vakansiyalar:\n" + "\n".join(lines)


def recommend(skills, jobs):
    """Claude API orqali eng mos 3 ta vakansiyani tanlaydi. Xatoda _fallback ishlaydi."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return _fallback(skills, jobs)
    catalog = "\n".join(
        f"#{j['id']} {j['title']} - {j['company']}, {j['city']}. Talab: {j['skills']}" for j in jobs)
    prompt = (f"Nomzod ko'nikmalari: {skills}\n\nVakansiyalar:\n{catalog}\n\n"
              "Eng mos 3 ta vakansiyani tanla. Har biri uchun nima uchun mosligini "
              "bitta jumlada o'zbek tilida yoz. Qisqa bo'l.")
    try:
        r = requests.post(
            API_URL, timeout=30,
            headers={"x-api-key": key, "anthropic-version": "2023-06-01",
                     "content-type": "application/json"},
            json={"model": MODEL, "max_tokens": 500,
                  "messages": [{"role": "user", "content": prompt}]})
        r.raise_for_status()
        return r.json()["content"][0]["text"]
    except Exception:
        return _fallback(skills, jobs)
