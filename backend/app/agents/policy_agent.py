from typing import Dict, Any
from app.services.rag_service import rag_service


class PolicyRAGAgent:
    """
    Specialist Agent for IRCTC Official Rules & Policies:
    - Dense vector search over official railway policy documents
    - Tatkal booking rules & timing windows
    - Ticket cancellation charges & TDR refund rules
    - Quota and senior citizen concessions
    """
    def __init__(self):
        self.agent_name = "PolicyRAGAgent"

    async def query_policy(self, query: str) -> Dict[str, Any]:
        result = await rag_service.search_policies(query)
        return {
            "card_type": "POLICY_ANSWER",
            "card_data": result,
            "api_endpoint": "vector_similarity_search"
        }


policy_agent = PolicyRAGAgent()
