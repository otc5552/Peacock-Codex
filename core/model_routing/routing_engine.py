from core.model_routing.intent_classifier import IntentClassifier

from core.model_routing.complexity_estimator import ComplexityEstimator

from core.model_routing.model_registry import ModelRegistry

from core.model_routing.routing_policy import RoutingPolicy

from core.model_routing.cost_optimizer import CostOptimizer

from core.model_routing.provider_router import ProviderRouter


class RoutingEngine:

    def __init__(self):

        self.intent = IntentClassifier()

        self.complexity = ComplexityEstimator()

        self.registry = ModelRegistry()

        self.policy = RoutingPolicy()

        self.optimizer = CostOptimizer()

        self.router = ProviderRouter()

    def route(

        self,

        provider,

        user_input
    ):

        intent = self.intent.classify(
            user_input
        )

        complexity = self.complexity.estimate(
            user_input
        )

        models = self.registry.get_models()

        selected = self.policy.select(

            intent,

            complexity,

            models
        )

        optimized = self.optimizer.optimize(

            selected,

            complexity
        )

        return {

            "intent":
            intent,

            "complexity":
            complexity,

            "model":
            optimized
        }