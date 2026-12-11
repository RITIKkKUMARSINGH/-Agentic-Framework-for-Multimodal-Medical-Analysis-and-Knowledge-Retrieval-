"""LangGraph orchestrator for coordinating agents."""

from typing import Dict, Any, TypedDict
from langgraph.graph import StateGraph, END
from src.agents.rag_agent import rag_agent
from src.guardrails.input_guard import input_guardrail
from src.guardrails.output_guard import output_guardrail
from src.utils.logger import logger
from src.config import settings


class AgentState(TypedDict):
    """State for agent graph."""
    query: str
    user_id: str
    validated_query: str
    input_validation_result: Dict[str, Any]
    rag_result: Dict[str, Any]
    output_validation_result: Dict[str, Any]
    final_answer: str
    sources: list
    confidence_score: float
    processing_notes: list


class MedicalAssistantOrchestrator:
    """Orchestrate agents using LangGraph."""
    
    def __init__(self):
        """Initialize orchestrator."""
        self.graph = self._build_graph()
        logger.info("Initialized MedicalAssistantOrchestrator")
    
    def _build_graph(self) -> StateGraph:
        """Build the agent workflow graph."""
        
        # Define workflow
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("input_validation", self._input_validation_node)
        workflow.add_node("rag_retrieval", self._rag_node)
        workflow.add_node("output_validation", self._output_validation_node)
        
        # Define edges
        workflow.set_entry_point("input_validation")
        workflow.add_edge("input_validation", "rag_retrieval")
        workflow.add_edge("rag_retrieval", "output_validation")
        workflow.add_edge("output_validation", END)
        
        return workflow.compile()
    
    def _input_validation_node(self, state: AgentState) -> AgentState:
        """Validate input query."""
        logger.info("Executing: Input Validation")
        
        validation = input_guardrail.validate(state["query"])
        
        state["input_validation_result"] = validation
        state["validated_query"] = validation["sanitized_query"]
        state["processing_notes"] = []
        
        if validation["warnings"]:
            state["processing_notes"].extend(validation["warnings"])
        
        return state
    
    def _rag_node(self, state: AgentState) -> AgentState:
        """Execute RAG retrieval and generation."""
        logger.info("Executing: RAG Agent")
        
        if not state["input_validation_result"]["is_valid"]:
            state["rag_result"] = {
                "answer": "Your query could not be processed due to validation errors.",
                "sources": [],
                "confidence_score": 0.0
            }
            return state
        
        result = rag_agent.retrieve_and_generate(state["validated_query"])
        state["rag_result"] = result
        state["confidence_score"] = result["confidence_score"]
        
        # Check if confidence is too low
        if result["confidence_score"] < settings.CONFIDENCE_THRESHOLD:
            state["processing_notes"].append(
                f"Low confidence score ({result['confidence_score']:.2f}). "
                "Consider consulting additional sources or a healthcare professional."
            )
        
        return state
    
    def _output_validation_node(self, state: AgentState) -> AgentState:
        """Validate and enhance output."""
        logger.info("Executing: Output Validation")
        
        output_result = output_guardrail.validate_and_enhance(
            answer=state["rag_result"]["answer"],
            query=state["query"]
        )
        
        state["output_validation_result"] = output_result
        state["final_answer"] = output_result["enhanced_answer"]
        state["sources"] = state["rag_result"]["sources"]
        
        if output_result["warnings"]:
            state["processing_notes"].extend(output_result["warnings"])
        
        return state
    
    def process_query(self, query: str, user_id: str = "anonymous") -> Dict[str, Any]:
        """Process a query through the agent pipeline."""
        try:
            logger.info(f"Processing query from user: {user_id}")
            
            # Initialize state
            initial_state = {
                "query": query,
                "user_id": user_id,
                "validated_query": "",
                "input_validation_result": {},
                "rag_result": {},
                "output_validation_result": {},
                "final_answer": "",
                "sources": [],
                "confidence_score": 0.0,
                "processing_notes": []
            }
            
            # Execute graph
            final_state = self.graph.invoke(initial_state)
            
            # Format response
            response = {
                "answer": final_state["final_answer"],
                "sources": final_state["sources"],
                "confidence_score": final_state["confidence_score"],
                "processing_notes": final_state["processing_notes"],
                "input_validated": final_state["input_validation_result"]["is_valid"],
                "output_safe": final_state["output_validation_result"]["is_safe"]
            }
            
            logger.info("Query processing completed successfully")
            return response
        
        except Exception as e:
            logger.error(f"Error in orchestrator: {e}")
            return {
                "answer": "An error occurred while processing your query. Please try again.",
                "sources": [],
                "confidence_score": 0.0,
                "processing_notes": [f"Error: {str(e)}"],
                "input_validated": False,
                "output_safe": False
            }


# Global instance
orchestrator = MedicalAssistantOrchestrator()
