# PeacockAI Studio

تطبيق سطح مكتب بـ PyQt5 مع باك إند FastAPI، وواجهة ويب في `frontend/`.

## التشغيل

```bash
pip install -r requirements.txt

# الباك إند
uvicorn backend.app:app --reload --port 8000

# تطبيق سطح المكتب
python main.py
```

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

## حالة معروفة

تطبيق سطح المكتب لسه مش بيفتح كامل: `ui/main_window.py` بينادي `Memory.ensure_session` و `list_sessions` و `delete_session`، والدوال دي مش موجودة في `core/memory/memory.py` ولا في أي نسخة تانية من الكود. الباك إند بيعمل import ويشتغل عادي.

## السجلات

لو `main.py` وقع، بيكتب الاستثناء كامل في `log.txt` جنبه.
