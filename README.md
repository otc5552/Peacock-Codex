# Peacock Codex V2

**الإصدار:** 2.0.0 — تطبيق واحد فيه كل أدوات الذكاء الاصطناعي اللي كانت متفرقة في ريبوهات المستخدم.

تطبيق سطح مكتب بـ PyQt5 مع باك إند FastAPI، وواجهة ويب في `frontend/`.

## التشغيل

```bash
pip install -r requirements.txt

# الباك إند
uvicorn backend.app:app --reload --port 8000

# تطبيق سطح المكتب
python main.py
```

## أدوات الذكاء الاصطناعي جوه التطبيق

| الأداة | المكان | مصدرها |
| --- | --- | --- |
| وكيل ينفّذ المهام بالأدوات (tool calling) | `core/agent/loop.py` | كود جديد |
| حلقة تصحيح: يكتب، يشغّل، يقرا الخطأ، يصلح | `core/agent/coding.py` | كود جديد |
| بناء مشروع كامل بالاختبارات | `core/agent/project.py` | كود جديد |
| قرار التوجيه: نية الطلب → إزاي يتنفّذ | `core/decision/` | من ريبو AI-Agent-System |
| ذاكرة قصيرة وطويلة المدى | `core/decision/short_term.py`, `long_term.py` | من ريبو AI-Agent-System |
| ترجمة بين اللغات | `core/i18n/translation.py` | من `translation_layer.py` في peacockAI_Studio |
| تحليل وشرح وإصلاح وكتابة كود | `core/ai/` | من أرشيف المشروع |
| مزودو النماذج: NVIDIA و OpenRouter و OpenCode | `core/providers/` | كود جديد |
| RAG وسياق ومحادثة متعددة الوكلاء | `core/rag_real/`, `core/context/`, `core/multi_agent/` | من أرشيف المشروع |

## أتمتة الجهاز

`core/automation/` بيتحكم في الجهاز الحقيقي:

| الحاجة | الملف |
| --- | --- |
| ماوس وكيبورد (تحريك، ضغط، كتابة، اختصارات، سكرول) | `input.py` |
| صور الشاشة | `screen.py` |
| فتح أي برنامج والتركيز على نافذته وقفلها | `apps.py` |
| PowerShell على ويندوز و bash على لينكس | `shell.py` |
| جلسة متعددة الخطوات الوكيل بيديرها من اللي شايفه | `session.py` |
| تصنيف الخطورة + سجل تدقيق لكل حركة | `policy.py` |

القاعدة: **الحذف بس هو اللي بيستنى موافقة** (حذف ملف، حذف مجلد، تفريغ سلة المحذوفات).
كل خطوة تانية بتشتغل على طول، وكل حركة بتتسجل في `.automation/audit.jsonl` جوه مجلد العمل.

## الهوية

`assets/branding/` فيه أيقونة التطبيق (`peacock-codex.ico` بكل المقاسات من 16 لـ 256، و PNG)
وخلفية النافذة. الأيقونة مربوطة بالنافذة وشريط المهام، والخلفية بترسم في `ui/background.py`.

## وضع المساعد الشخصي

تاب "المساعد" جوه التطبيق شخصية مستقلة عن وكيل البرمجة، وكل حاجة بتتخزن محليًا
في `~/.peacock-codex/` (قابل للتغيير بـ `PEACOCK_HOME`).

| الحاجة | الملف |
| --- | --- |
| ذاكرة دائمة: حقائق وتفضيلات ومشاريع وطلبات سابقة، واسترجاع تلقائي بالكلمات | `core/assistant/memory.py` |
| تذكيرات ومهام مجدولة بتشتغل من ثريد مستقل، والتطبيق في شريط النظام | `core/assistant/reminders.py` |
| مشاريع ومهام ومتابعة المتأخر منها | `core/assistant/projects.py` |
| تفكيك الطلبات الكبيرة لخطوات وتنفيذها | `core/assistant/planner.py` |
| شخصية المساعد | `core/assistant/persona.py` |
| قراءة الإيميل (IMAP) والتقويم (ICS/CalDAV) | `core/assistant/sources.py` |

مفيش بيانات بتطلع من الجهاز غير نص نداءات الموديل.

## سطر الأوامر

`pip install .` بيسطّب أمر `peacock` (وكمان `python -m peacock_cli` كبديل). نفس المحرك،
ونفس الإعدادات والمفاتيح وقاعدة بيانات المساعد بتاعة التطبيق — اللي تقوله هنا تلاقيه هناك.

```bash
peacock ask "اشرحلي الفرق بين list و tuple"     # سؤال واحد ورد واحد
peacock agent "اعمل ملف stats.txt بعدد ملفات المجلد" --yes
peacock files ls | cat notes.txt | write x.txt "نص" | rm x.txt --yes
peacock project "مشروع فواتير بالاختبارات" --name bills
peacock export pdf out.pdf --title "تقرير" --paragraph "سطر"
peacock auto screenshot | windows | selfcheck
peacock memory add "بحب الردود القصيرة" --kind preference
peacock memory search --query "الردود"
peacock remind add "أراجع التقرير" --in-minutes 15
peacock assistant ask "اسمي ايه؟"
peacock chat                                    # محادثة تفاعلية بتاريخ محفوظ
peacock config show --json
```

أكواد الخروج: `0` نجاح، `1` فشل، `2` استخدام غلط، `3` محتاج تأكيد (`--yes`)، `4` الموديل فشل.
الأوامر اللي بتستخدمها في السكربتات بتدعم `--json`.

### على ويندوز

المثبّت (`PeacockCodex-Setup.exe`) بيسطّب `peacock.exe` جنب `PeacockCodex.exe` في نفس المجلد،
وبيضيف المجلد ده لـ PATH بتاع المستخدم، فبعد التثبيت افتح Command Prompt أو PowerShell جديد واكتب:

```
peacock --help
peacock config show
peacock files ls
```

المكان الافتراضي للتثبيت للمستخدم الواحد: `%LOCALAPPDATA%\Programs\Peacock Codex\peacock.exe`.
لو PATH ما اتحدّثش (أو بتستخدم النسخة المحمولة من الـ zip)، شغّله بمساره:

```
"%LOCALAPPDATA%\Programs\Peacock Codex\peacock.exe" --help
```

أو من قائمة ابدأ: **Peacock Codex — سطر الأوامر**، اللي بتفتح نافذة أوامر جاهزة.
إلغاء التثبيت بيشيل المجلد من PATH تاني، وبيسيب `%USERPROFILE%\.peacock-codex` زي ما هو.

## الهيكل

| المسار | إيه اللي فيه |
| --- | --- |
| `main.py` | نقطة تشغيل تطبيق سطح المكتب |
| `ui/` | نوافذ PyQt5: المحادثة، محرر الكود، أدوات الملفات، الإعدادات |
| `backend/` | FastAPI: راوترز الـ runtime والوكيل والذاكرة والموديلات والمشاريع والملفات والوسائط والبحث |
| `core/` | الطبقات: orchestrator، memory، tools، model_execution، providers، personality، context، intent، media، search |
| `frontend/` | واجهة Vite/React |
| `generated/` | ملفات مولّدة من أدوات المشروع |

## متغيرات البيئة

| المتغير | الاستخدام |
| --- | --- |
| `PEACOCK_ALLOWED_ORIGINS` | أصول CORS المسموحة للباك إند، مفصولة بفاصلة. الافتراضي: أصول التطوير المحلية على 5173 و3000 |
| `OPENROUTER_API_KEY` | مفتاح OpenRouter، لو بتستخدمه |
| `PEACOCK_API_TOKEN` | توكن الباك إند. من غيره الباك إند بيخدم localhost بس؛ بيه لازم كل طلب يبعت `X-Peacock-Token` |
| `PEACOCK_WORKSPACE` | مجلد عمل أدوات الملفات في الباك إند، والمسارات براه بتترفض |

## إصلاحات V2

- جلسات المحادثة كاملة في `core/memory/memory.py`: إنشاء (`ensure_session`) وقائمة (`list_sessions`) وإعادة تسمية (`rename_session`) وحذف (`delete_session`)، وتطبيق سطح المكتب بيفتح بيها عادي.
- ذاكرة المحادثات بقت بتتحفظ في `~/.peacock-codex/memory.json` (أو `$PEACOCK_HOME/memory.json`) مع باقي بيانات المستخدم، بدل `memory.json` في مجلد التشغيل الحالي، وأي ملف قديم بيتنسخ للمكان الجديد أول مرة.
- رسائل الجلسة بتتحفظ بنصها الكامل، فتاريخ المحادثة بيرجع سليم عند فتحها من جديد.
- واجهة مصلّحة: فحص التحديثات ما بيلمسش الواجهة من خيط خلفي، الرد بيتحفظ في محادثته حتى لو بدّلت أثناء التفكير، تشغيل الكود في خيط منفصل، حذف المحادثات في الويب بتأكيد، واختيار الموديل في الويب بيتبعت فعلًا للباكند.
- RAG محلي خفيف: فهرسة TF-IDF مصرّة في `~/.peacock-codex/rag/index.json` من غير sentence-transformers أو Chroma أو FAISS، والمفهرِس والباحث بيشاركوا نفس الفهرس، وإعادة الفهرسة بتشيل الملفات المحذوفة من غير تكرار.
- منع النجاح الكاذب: جلسات البرمجة والمشاريع ما بتقولش نجاح إلا بتشغيل واختبارات فعلية (اختبار واحد على الأقل)، الإصلاح ما يعدّلش ملفات الاختبار، أخطاء المزودين بقت استثناءات صريحة مش نصوص تتنفذ، وخط multi-agent التجريبي بيعلن إنه placeholder بدل نجاح وهمي.
- مرحلة الأمان الأولى: الباك إند محلي فقط افتراضيًا (أو بتوكن)، مسارات الملفات محصورة في مجلد العمل، فك الضغط آمن من Tar Slip، مزودو الميديا محميون من SSRF وتسريب الأسرار، وأوامر Shell برة قائمة قراءة ضيقة والكتابة فوق ملفات موجودة بيستنوا موافقة المستخدم.

## السجلات

لو `main.py` وقع، بيكتب الاستثناء كامل في `log.txt` جنبه.
