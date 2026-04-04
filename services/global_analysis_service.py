from services.ai_service import AIService


class GlobalAnalysisService:
    def __init__(self):
        self.ai_service = AIService()

    def build_global_analysis(
        self,
        demand_supply_summary: str,
        demand_supply_ai: str,
        news_summary: str,
        news_ai: str,
    ) -> str:
        return self.ai_service.get_global_futures_analysis(
            demand_supply_summary=demand_supply_summary,
            demand_supply_ai=demand_supply_ai,
            news_summary=news_summary,
            news_ai=news_ai,
        )