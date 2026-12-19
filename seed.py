"""Bazani namunaviy vakansiyalar bilan to'ldirish."""
from database import get_db, query

JOBS = [
    ("Python dasturchi", "Texnopark Soft", "Toshkent", "IT", "8 000 000 - 14 000 000 so'm", "Python, Flask, SQL", "Veb-xizmatlar uchun backend yozish, API yaratish va bazalar bilan ishlash."),
    ("Frontend dasturchi", "Silk Road Digital", "Toshkent", "IT", "7 000 000 - 12 000 000 so'm", "JavaScript, React, CSS", "Mijozlar uchun zamonaviy va tez veb-interfeyslar yaratish."),
    ("Mobil ilova dasturchisi", "Chilonzor Apps", "Toshkent", "IT", "9 000 000 - 15 000 000 so'm", "Flutter, Dart, API", "Android va iOS uchun yagona kodda ilovalar ishlab chiqish."),
    ("Ma'lumotlar tahlilchisi", "Data Vodiy", "Masofaviy", "IT", "6 000 000 - 10 000 000 so'm", "Excel, SQL, Power BI", "Savdo ma'lumotlarini tahlil qilib, haftalik hisobotlar tayyorlash."),
    ("UI/UX dizayner", "Pixel Bog'", "Toshkent", "Dizayn", "6 000 000 - 11 000 000 so'm", "Figma, UI, Prototip", "Mobil ilova va saytlar uchun ekranlar va foydalanuvchi yo'li dizayni."),
    ("Grafik dizayner", "Registon Media", "Samarqand", "Dizayn", "4 000 000 - 7 000 000 so'm", "Photoshop, Illustrator, Logotip", "Reklama banner, logotip va ijtimoiy tarmoq materiallarini tayyorlash."),
    ("SMM mutaxassisi", "Lola Brend", "Toshkent", "Marketing", "4 500 000 - 8 000 000 so'm", "Instagram, Kontent, Telegram", "Brend sahifalarini yuritish, kontent reja tuzish va natijani o'lchash."),
    ("Marketing menejeri", "Zarafshon Savdo", "Samarqand", "Marketing", "7 000 000 - 12 000 000 so'm", "Reklama, Tahlil, Byudjet", "Reklama kampaniyalarini rejalashtirish va byudjetni boshqarish."),
    ("Kontent-menejer", "Ilm Portal", "Masofaviy", "Marketing", "4 000 000 - 7 000 000 so'm", "Yozuvchilik, SEO, Kontent", "Sayt uchun maqolalar tayyorlash va tahrir qilish."),
    ("Sotuv menejeri", "Baraka Market", "Andijon", "Savdo", "3 500 000 - 9 000 000 so'm", "Muloqot, CRM, Mijozlar bazasi", "Yangi mijozlar topish, kelishuvlar tuzish va sotuv rejasini bajarish."),
    ("Do'kon sotuvchi-maslahatchi", "Oila Savdo", "Namangan", "Savdo", "3 000 000 - 5 000 000 so'm", "Muloqot, Kassa, Hisob", "Xaridorlarga maslahat berish va tovarlarni javonga joylash."),
    ("Buxgalter", "Amal Audit", "Toshkent", "Moliya", "6 000 000 - 10 000 000 so'm", "1C, Soliq, Excel", "Birlamchi hujjatlar, soliq hisoboti va oylik hisobotlarni yuritish."),
    ("Moliyaviy tahlilchi", "Kapital Maslahat", "Toshkent", "Moliya", "8 000 000 - 13 000 000 so'm", "Excel, Moliya, Tahlil", "Kompaniya daromad va xarajatlarini tahlil qilib, tavsiyalar berish."),
    ("Ingliz tili o'qituvchisi", "Bilim Maskani", "Buxoro", "Ta'lim", "4 000 000 - 8 000 000 so'm", "Ingliz tili, IELTS, Muloqot", "Kattalar va o'smirlar guruhlariga IELTS tayyorlov darslarini o'tish."),
    ("Matematika o'qituvchisi", "Kelajak Maktabi", "Farg'ona", "Ta'lim", "4 500 000 - 7 500 000 so'm", "Matematika, Pedagogika, Olimpiada", "5-9 sinf o'quvchilari bilan dars o'tish va olimpiadaga tayyorlash."),
    ("Logist-dispetcher", "Yo'l Kargo", "Toshkent", "Logistika", "5 000 000 - 9 000 000 so'm", "Logistika, Excel, Muloqot", "Yuk tashish marshrutlarini tuzish va haydovchilar bilan aloqani yuritish."),
    ("Ombor mudiri", "Navoiy Ombor", "Navoiy", "Logistika", "4 500 000 - 7 000 000 so'm", "Inventarizatsiya, 1C, Jamoa", "Tovar qabul qilish, hisobini yuritish va ombor tartibini nazorat qilish."),
    ("Hamshira", "Shifo Klinikasi", "Samarqand", "Tibbiyot", "4 000 000 - 6 500 000 so'm", "Hamshiralik, Birinchi yordam, Hujjat", "Bemorlarni parvarish qilish va shifokorga yordam berish."),
]


def seed_jobs():
    """Jadval bo'sh bo'lsagina namunaviy vakansiyalarni qo'shadi."""
    if query("SELECT 1 FROM jobs LIMIT 1", one=True):
        return
    conn = get_db()
    conn.executemany(
        "INSERT INTO jobs(title,company,city,category,salary,skills,description) VALUES(?,?,?,?,?,?,?)", JOBS)
    conn.commit()
    conn.close()
