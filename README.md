# ITALIAN PIZZA MASTER – BY ABDO RASHED

## التشغيل على الكمبيوتر
1. ثبّت Python 3.10+ من python.org.
2. افتح الطرفية داخل مجلد المشروع:
   `pip install -r requirements.txt`
3. `streamlit run app.py` ثم افتح http://localhost:8501

## التشغيل على الهاتف (خاص وآمن)
- نفس الشبكة المنزلية: `streamlit run app.py --server.address 0.0.0.0` ثم افتح من الهاتف `http://<IP-الكمبيوتر>:8501` واختر "إضافة إلى الشاشة الرئيسية".
- خارج المنزل بشكل خاص: ثبّته على VPS صغير خلف **Tailscale** أو **Cloudflare Tunnel + Access** ولا تفتح المنفذ للعامة. فعّل كلمة المرور من الإعدادات.

## البيانات
كلها في ملف `pizza.db` وصورك في `images/` على جهازك فقط. خذ نسخة احتياطية من الإعدادات.
## إضافة وصفات
عدّل `data.py` (قائمة PIZZAS) أو استخدم صفحة "وصفاتي".
