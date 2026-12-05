# Karma Hair (ذيلين + ضفاير جانبية)
شعر كارما حسب مرجع المالك: بني غامق مموّج، ذيلين عاليين، ضفيرة جانبية على كل جنب، أطراف مموّجة، ومشبكين وردي صغيرين. ملف واحد: karma_loose_hair.py. تأليف: كلود 3، مراجعة: كلود (بدون Blender). نسخة الذيلين: كلود، مكتوبة بدون تشغيل.

## التشغيل
blender -b HEAD.blend -P karma_loose_hair.py
الناتج: karma_loose_hair.glb جنب الـ blend (لازم الـ blend يكون متسيّف، لأن المسار "//" نسبي).

## الكائنات في الـGLB
- KarmaHair: غطا الفروة + الذيلين + الضفيرتين (مش سيت مفصول).
- Karma_Clip_PosX و Karma_Clip_NegX: مشبكين placeholder (صندوق صغير وردي)، منفصلين. التسمية بالمحور مش يمين/شمال، لأن اتجاه الشخصية لسه مش متأكد منه.

## الافتراضات (لازم تتراجع)
- HEAD_OBJ="Head" محجوز ومش مستخدم. BONE="Head": اسم العظمة. ARMATURE=None.
- CENTER=(0,0,1.62) وR=0.095 بالمتر، بإحداثيات العالم. الجمجمة مفروضة كورة؛ الرأس والودان الحقيقيين مش كورة.
- وش الشخصية ناحية -Y (الخصل الأمامية السفلية متتولدش، والضفيرة بتتحط قدام شوية: BR_Y=-0.6).
- نقطة ربط الذيل على ±X بزاوية ANCH_E=0.75 راد من المحور Z. "عالي" هنا تخمين من وصف المرجع.
- الضفيرة بتبدأ عند الصدغ (BR_E=1.15) وتنزل جنب الودن. موضعها وطولها تخمين.
- المشبكين أول الضفيرة. مكانهم الحقيقي في المرجع لسه محتاج تأكيد.
- HEAD_TRIS=9172 من B33b؛ الميزانية 60000، وسقف الشعر (شامل المشبكين) 15000.

## الميزانية (حساب يدوي، مش مقاس)
غطا الفروة ≤ 180×6×2 = 2160. الذيلين 2×36×12×2 = 1728. الضفيرتين 2×3×16×2 = 192. المشبكين 2×12 = 24. الحد الأقصى ≈ 4104 مثلث، والمجموع ≤ ≈ 13276 من 60000. الفعلي يتطبع (HAIR_TRIS وCLIP_TRIS وTOTAL) والـassert يوقف السكربت لو اتعدت الميزانية.

## الخامة
خامتين Principled: HairMat بني (Base Color + Roughness 0.6) وClipMat وردي. الشرايط وجهين (backface culling مقفول، الافتراضي)، فالـGLB المفروض يطلع doubleSided. ده متراجعش.

## معايير الاختبار
1. يشتغل بدون أخطاء ويعدي الـassert، ويتطبع HAIR_TRIS وCLIP_TRIS والمجموع.
2. GLB يتفتح، واللونين طالعين صح (مش أبيض).
3. الذيلين فوق وعلى الجنبين، مش داخلين في الراس أو الودان. اضبط ANCH_E وPT_OUT وCENTER.
4. الضفيرة بتبان ضفيرة، مش شريط مبعثر. اضبط BR_AMP وBR_TURNS وBR_W.
5. الأطراف مموّجة بشكل معقول. اضبط WAVE_AMP وWAVE_START.

6. المشبكين في مكانهم، كائنين منفصلين.
7. لو ARMATURE متحدد: الكل في مكانه ويتحرك مع العظمة.
8. صورتين معاينة (أمامي وجانبي) من Workbench في karma/hair/.

## لسه متجرّبش (محدش شغّل أي حاجة)
- تشغيل السكربت في Blender 3.x و4.x (ولا حتى فحص syntax).
- الـassert وأرقام الـtris الفعلية.
- فتح الـGLB، لون الخامتين، وdoubleSided في التصدير.
- شكل الضفيرة والتموّج والذيلين بصريا، ومقارنتهم بمرجع المالك.
- الاختراق مع الراس والودان والرقبة، وتداخل الضفيرة مع الذيل.
- وضع الـ3 كائنات على الـARMATURE (الـparent inverse)، وهل الـexporter مع use_selection بيحافظ على الأب.
- اتجاه الـnormals، وشكل الشرايط قرب قمة الراس.
- مسار "//" لو الـblend مش متسيّف.
- صور المعاينة.

## ملاحظات
محدش يعتبره ناجح قبل التشغيل والقياس. بدون دمج أو نشر.
What is untested
Execution: the script has never been run in Blender 3.x or 4.x, and I haven’t checked its syntax.
Triangle counts: the figures (≤ about 4104 hair and clip triangles, ≤ about 13,276 total) are hand arithmetic. The real numbers and the assert are unverified.
Look: I haven’t checked whether it reads as two high pigtails with wavy ends and side braids, or how it compares with the owner’s reference. The braid is a three-ribbon weave approximation, and the waves are sine offsets.
Placement guesses: these come from your description rather than the reference image and need insta’s eyes:
the pigtail anchor height (ANCH_E)
the braid start and front offset (BR_E, BR_Y)
the clip position at the braid start
Fit: the spherical skull assumption means clipping through the real head, ears and neck is likely. Pigtail and braid overlap is also unchecked.
Export: I haven’t verified the GLB opens, the two Principled colors survive export, or that ribbons come out double-sided.
Armature: the three-object bone parenting (matrix_parent_inverse) is unverified, as is whether use_selection keeps the parent in the export.
Preview images: none exist.
