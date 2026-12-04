### README / integration
- أنشئ controller مرة واحدة بعد تحميل GLB، على الـSkinnedMesh الحامل للـmorph targets.
- مرّر blinkName وsmileName فقط بعد قراءة morphTargetDictionary ومطابقة الاسم حرفيًا. لا توجد أسماء افتراضية.
- اربط setBlink(0..1) بمؤثر الرمش الحالي. لا تستدعِ setSmile إلا بعد إضافة morph ابتسامة مستقل واعتماده.
- استدعِ update(deltaSeconds) في حلقة الرسوم. neutral() يعيد الأهداف للصفر.
- الكود لا يغيّر العظام أو skin weights أو morphs أخرى، ولا يضيف خامات وجه.

### معايير القبول
1. اختبر على Mesh تجريبي بمفاتيح morph معروفة: capability flags صحيحة، والاسم غير الموجود يعطي خطأ واضحًا.
2. قيم -1 و2 وNaN تُحصر إلى 0..1.
3. update يقترب تدريجيًا من الهدف، ولا يكتب إلا إلى blink/smile.
4. على B33b: طابق اسم blink الحقيقي ثم تحقق بصريًا من الرمش والعودة إلى neutral. لا تُسجّل ابتسامة كميزة قبل وجود morph مستقل واختبارها.
5. وثّق اسم GLB والـMesh وأسماء morphs ولقطات neutral/blink/smile ونتيجة الاختبار.
