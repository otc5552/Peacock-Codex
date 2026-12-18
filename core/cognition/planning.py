class PlanningEngine:

    def create_plan(self, intent):

        if intent == "coding":

            return [
                "تحليل المشروع",
                "تجهيز البرومبت",
                "توليد الكود",
                "مراجعة الكود",
                "تنفيذ المشروع"
            ]

        return [
            "تحليل",
            "رد"
        ]