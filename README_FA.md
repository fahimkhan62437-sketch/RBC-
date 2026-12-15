# اپلیکیشن مدیریت فروش و حسابداری RBC Company

نسخه امن‌شده و بهبودیافته (HTML + Capacitor)

## تغییرات امنیتی و معماری این نسخه

### ۱. XSS
- تابع `table()` حالا داده‌های متنی را با `esc()` امن می‌کند.
- سلول‌های حاوی HTML معتبر (دکمه‌ها و چک‌باکس) دست‌نخورده می‌مانند.

### ۲. اعتبارسنجی بکاپ
- ساختار فایل و فیلدهای ضروری قبل از بازیابی بررسی می‌شوند.
- نقش نامعتبر از فایل پشتیبان پذیرفته نمی‌شود.

### ۳. منطق Sync + Tombstone
- حذف‌ها به صورت soft-delete (`deleted: true` + `deletedAt`) انجام می‌شوند.
- تابع `mergeArraysById` tombstone را بین دستگاه‌ها منتقل می‌کند.
- نمایش و محاسبات فقط رکوردهای فعال (`activeOnly`) را در نظر می‌گیرند.

### ۴. نقش‌ها
- کنترل نقش همچنان سمت کلاینت است (برای سازگاری با نسخه فعلی).
- برای امنیت واقعی باید از **Firebase Auth + Custom Claims** استفاده شود.
- قوانین نمونه در `firestore.rules` و `database.rules.json` آماده شده‌اند.

### ۵. پوشه Dart
- پوشه ناقص `liib` حذف شد (اپ واقعی HTML است).

### ۶. ورک‌فلو APK
- `|| true` حذف شد.
- `package-lock.json` اضافه شد.
- ساختار آماده‌سازی برای امضای Release توضیح داده شده.

### ۷. ذخیره‌سازی تصاویر
- تصاویر فاکتور/رسید به‌صورت لحظه‌ای ساخته می‌شوند و در localStorage ذخیره نمی‌شوند (وضعیت مناسب).

## هشدار امنیتی مهم درباره همگام‌سازی

حالت فعلی (آدرس باز Firebase Realtime Database + کد تیم) **امن نیست**.
قوانین Realtime Database دسترسی بدون Auth، نقش معتبر و تیم منطبق را رد می‌کنند.

### مسیر پیشنهادی برای امنیت واقعی:
1. فعال‌سازی Firebase Authentication (ایمیل/رمز یا Google).
2. استفاده از Custom Claims برای نقش `admin` / `staff`.
3. تغییر قوانین `database.rules.json` به نسخه مبتنی بر `auth.uid` و عضویت در تیم.
4. ورود با Firebase Web API و ارسال ID Token در درخواست‌های sync.
5. تنظیم Custom Claims برای هر کاربر با Admin SDK؛ رمز عبور هرگز در localStorage ذخیره نمی‌شود.

قوانین نمونه در فایل‌های `database.rules.json` و `firestore.rules` موجود است.

## ساخت APK

```bash
npm install
npx cap add android   # فقط بار اول
npx cap sync android
cd android && ./gradlew assembleDebug
```

یا از GitHub Actions روی push به main استفاده کنید.

## ساختار پروژه

- `www/index.html` — اپ اصلی
- `capacitor.config.json`
- `package.json` + `package-lock.json`
- `.github/workflows/main.yml`
- `database.rules.json` — قوانین Realtime Database
- `firestore.rules` — قوانین Firestore (در صورت مهاجرت آینده)
- `assets/icon.png`



## راه‌اندازی همگام‌سازی امن

در Firebase Authentication برای کاربران حساب بسازید و با Admin SDK برای هر کاربر Custom Claims زیر را تنظیم کنید:

```json
{ "role": "admin", "team": "RBC-TEAM-10" }
```

مقادیر `role` فقط `admin` یا `staff` و مقدار `team` باید دقیقاً با کد تیم برنامه برابر باشد. سپس در تنظیمات برنامه، Firebase DB URL، Web API Key، ایمیل و رمز عبور را وارد کنید. رمز عبور فقط برای ورود استفاده می‌شود و در `localStorage` ذخیره نمی‌گردد.

## ورود امن اطلاعات Excel

با تأیید مالک پروژه، نسخهٔ فعلی دادهٔ Excel داخل بستهٔ عمومی اپ قرار گرفته است؛ این داده‌ها شامل اطلاعات حساس مشتریان و فاکتورهاست. شیت «قرض» عمداً وارد نمی‌شود. برای تبدیل محلی فایل:

```bash
python3 scripts/import-workbook.py /path/to/24.xlsx /path/to/rbc-import.json
```

سپس در صفحهٔ «پشتیبان» و با نقش مدیر، فایل JSON را در بخش «ورود اطلاعات Excel تبدیل‌شده» انتخاب کنید. برنامه قبل از افزودن پیش‌نمایش می‌دهد، رکوردهای دارای شناسهٔ تکراری را دوباره وارد نمی‌کند، و شیت مبهم `sheet 2` را عمداً وارد حساب‌ها نمی‌کند؛ آن شیت در metadata برای بررسی دستی می‌ماند. فایل Excel اصلی را commit نکنید. فایل `www/data/rbc-import-24.json` نسخهٔ بسته‌بندی‌شدهٔ داده است و فقط با تأیید صریح مالک پروژه در مخزن قرار گرفته است.
