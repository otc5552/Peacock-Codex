"""
وضع المساعد الشخصي: ذاكرة محلية، تذكيرات مجدولة، مشاريع ومهام، تفكيك الطلبات،
وقراءة الإيميل والتقويم — كله على جهاز المستخدم.

مفيش بيانات بتطلع من الجهاز غير نص نداءات الموديل.
"""
from .assistant import Assistant
from .memory import Memory
from .projects import Projects
from .reminders import Reminders
from .sources import CalendarSource, EmailSource
from .store import home

__all__ = ["Assistant", "Memory", "Projects", "Reminders", "EmailSource", "CalendarSource", "home"]
