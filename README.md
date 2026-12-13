# صياد الشارت

بوت استقبال تنبيهات TradingView وإرسالها إلى تيليجرام. هذه نسخة أولية؛ لا تتصل بحساب Pocket Option ولا تنفذ صفقات.

## التشغيل
1. ثبّت Python 3.10 أو أحدث.
2. نفّذ: `pip install -r requirements.txt`
3. انسخ `.env.example` إلى `.env` وأدخل بيانات بوت تيليجرام ومعرّف المحادثة.
4. شغّل: `python app.py`

## مسار التنبيه
`POST /alert?key=YOUR_WEBHOOK_SECRET`

مثال JSON:
```json
{
  "symbol": "EURUSD",
  "direction": "UP",
  "timeframe": "5m",
  "price": "1.0850",
  "reason": "EMA trend + RSI confirmation"
}
```

## تنبيه مهم
هذا المشروع يمرر تنبيهات يحددها TradingView أو مصدر خارجي فقط. لا يستخرج أسعار Pocket Option مباشرة، ولا يضمن دقة الإشارات أو الأرباح. اختبره على حساب تجريبي أولاً، ولا تضع أسرار البوت في مستودع عام.
