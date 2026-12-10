# گزارش اصلاحات نسخه امن RBC

## اصلاحات انجام‌شده

- دسترسی عمومی `.read: true` و `.write: true` از Realtime Database حذف شد.
- قوانین Realtime Database به Firebase Auth و Custom Claims وابسته شد.
- برای دسترسی معتبر، Claimهای `role` و `team` لازم هستند.
- ورود Firebase با Web API و `signInWithPassword` اضافه شد.
- رمز عبور در `localStorage` ذخیره نمی‌شود و فقط در حافظه فرم استفاده می‌شود.
- درخواست‌های Sync با ID Token ارسال می‌شوند.
- قبل از Sync، انطباق کد تیم محلی با Claim تیم بررسی می‌شود.
- وضعیت HTTP، Timeout و خطاهای شبکه بررسی می‌شوند.
- برای جلوگیری از بازنویسی هم‌زمان، ETag و `if-match` اضافه شد و در صورت تعارض یک بار Merge و تلاش مجدد انجام می‌شود.
- اعتبارسنجی Backup برای همه مجموعه‌ها و مقادیر عددی کامل‌تر شد.
- سیاست تولید HTML جدول محدودتر شد و تگ‌ها و Event Handlerهای خطرناک رد می‌شوند.
- اسکریپت واقعی `npm run build` برای بررسی JavaScript و JSON اضافه شد.
- مستندات به فایل واقعی `.github/workflows/main.yml` اصلاح شد.
- راهنمای راه‌اندازی Custom Claims به README اضافه شد.

## پیش‌نیاز راه‌اندازی Firebase

برای هر کاربر در Firebase Authentication حساب بسازید و با Admin SDK این Custom Claims را تنظیم کنید:

```json
{
  "role": "admin",
  "team": "RBC-TEAM-10"
}
```

برای کارمند مقدار `role` را `staff` قرار دهید. مقدار `team` باید دقیقاً با کد تیم داخل برنامه برابر باشد.

پس از آن در تنظیمات برنامه این موارد را وارد کنید:

1. Firebase Realtime Database URL
2. Firebase Web API Key
3. ایمیل کاربر
4. رمز عبور کاربر
5. کد تیم مطابق Claim

## تست انجام‌شده

- `npm run build` موفق شد.
- JavaScript داخلی با `node --check` معتبر است.
- `database.rules.json` معتبر است.
- قوانین عمومی خواندن و نوشتن وجود ندارند.

## محدودیت مهم

کنترل دسترسی Firebase امن شده است، اما اطلاعات محلی آفلاین همچنان در `localStorage` دستگاه ذخیره می‌شود. برای اطلاعات بسیار حساس، استفاده از رمزگذاری محلی یا secure storage سیستم‌عامل نیز توصیه می‌شود.
