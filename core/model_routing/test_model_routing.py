from core.model_routing import RoutingEngine


router = RoutingEngine()


result = router.route(

    None,

    "اعمل تطبيق دردشة كامل بواجهة"
)

print("\n🧠 Routing Result\n")

print(result)