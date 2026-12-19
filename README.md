# IshTop - ish qidirish platformasi

Flask + SQLite asosidagi veb-ilova: vakansiyalar qidiruvi, ro'yxatdan o'tish/kirish, ariza yuborish, AI tavsiya va ochiq API.

## Papkalar
- `app.py` - sahifalar (routes), autentifikatsiya, API
- `database.py` - SQLite bazasi bilan ishlash
- `seed.py` - 18 ta namunaviy vakansiya
- `ai.py` - sun'iy intellekt tavsiyasi (Claude API)
- `templates/`, `static/` - interfeys

## Ishga tushirish
```
pip install -r requirements.txt
python app.py
```
Brauzerda http://localhost:5000 ni oching. Baza (`jobs.db`) birinchi ishga tushishda o'zi yaratiladi.

## Sun'iy intellekt
`ANTHROPIC_API_KEY` muhit o'zgaruvchisini qo'ysangiz, tavsiyani Claude beradi. Kalit bo'lmasa, ko'nikmalar mosligi bo'yicha oddiy hisob ishlaydi, ilova xatosiz ishlayveradi.

## API (boshqa dasturdan chaqirish)
- `GET /api/jobs` - barcha vakansiyalar (`?q=python&city=Toshkent&category=IT`)
- `GET /api/jobs/<id>` - bitta vakansiya

Misol: `curl https://SIZNING-MANZIL/api/jobs?q=python`

## GitHub'ga yuklash
```
git init && git add . && git commit -m "IshTop"
git branch -M main
git remote add origin https://github.com/LOGIN/ish-qidiruv.git
git push -u origin main
```

## Serverga joylash (Render.com)
1. GitHub'dagi repozitoriyani Render'da "New Web Service" orqali ulang.
2. Build: `pip install -r requirements.txt`, Start: `gunicorn app:app`
3. Environment: `SECRET_KEY` (tasodifiy satr), ixtiyoriy `ANTHROPIC_API_KEY`.
4. Eslatma: bepul rejada SQLite fayl qayta ishga tushganda tozalanadi. Doimiy saqlash uchun Render Disk yoki PostgreSQL ulang.

## Telefonga ilova sifatida o'rnatish (PWA)
Sayt HTTPS manzilda (Render beradi) ochilgach: Chrome menyusi, "Ilovani o'rnatish" (iPhone'da Safari, "Bosh ekranga qo'shish"). Ilova ikonkasi telefon ekranida paydo bo'ladi va to'liq ekranda ochiladi.
