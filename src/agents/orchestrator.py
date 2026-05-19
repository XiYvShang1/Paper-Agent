import sys
import os

from sqlalchemy import Null
from sqlalchemy.sql.functions import current_date

# 将项目根目录添加到Python路径
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, END, START
from langgraph.graph.message import add_messages
from src.core.state_models import PaperAgentState, ExecutionState, NodeError
from src.agents.search_agent import search_node
from src.agents.reading_agent import reading_node
from src.agents.analyse_agent import analyse_node
from src.agents.writing_agent import writing_node
from src.agents.report_agent import report_node
from typing import Dict, Any
from src.core.state_models import BackToFrontData
from src.core.state_models import State, ConfigSchema
from src.core.config import config
from src.knowledge.knowledge import knowledge_base
from src.research.research_store import complete_task, create_task, fail_task
from src.services.retrieval_tool import preview_knowledge_hits


import asyncio
from src.exports.export_models import LatestResearchResult
from src.exports.export_store import set_latest_result


def _paper_citations(search_results: list[dict]) -> list[dict]:
    citations = []
    for index, paper in enumerate(search_results[:20], start=1):
        citations.append(
            {
                "id": f"Paper-{index}",
                "source_type": "paper",
                "source": paper.get("title")
                or paper.get("paper_id")
                or f"paper-{index}",
                "url": paper.get("pdf_url") or paper.get("url"),
            }
        )
    return citations


def _hit_citations(hits) -> list[dict]:
    return [
        {
            "id": hit.id,
            "source_type": hit.source_type,
            "source": hit.source,
            "similarity": hit.similarity,
            "metadata": hit.metadata,
        }
        for hit in hits
    ]


# class State(TypedDict):
#     """LangGraph兼容的状态定义"""
#     state_queue: Queue
#     value: PaperAgentState

# class ConfigSchema(TypedDict):
#     """LangGraph兼容的配置定义"""
#     state_queue: Queue
#     value: Dict[str, Any]


class PaperAgentOrchestrator:
    def __init__(self, state_queue):
        self.state_queue = state_queue
        self.graph = self._build_graph()

    async def handle_error_node(self, state: State) -> str:
        """错误处理节点"""
        current_state = state["value"]
        current_state.current_step = ExecutionState.FAILED
        print(f"Workflow failed at {current_state.current_step}: {current_state.error}")
        return {"value": current_state}

    def condition_handler(self, state: State) -> bool:
        """条件处理函数"""
        # 如果state.get("error") is not None那么就返回到handle_error_node
        current_state = state["value"]
        err = current_state.error
        current_step = current_state.current_step
        if err.search_node_error is None and current_step == ExecutionState.SEARCHING:
            return "reading_node"
        elif err.reading_node_error is None and current_step == ExecutionState.READING:
            return "analyse_node"
        elif (
            err.analyse_node_error is None and current_step == ExecutionState.ANALYZING
        ):
            return "writing_node"
        elif err.writing_node_error is None and current_step == ExecutionState.WRITING:
            return "report_node"
        elif err.report_node_error is None and current_step == ExecutionState.REPORTING:
            return END
        else:
            return "handle_error_node"

    def _build_graph(self):
        """构建并编译LangGraph工作流"""
        builder = StateGraph(State, context_schema=ConfigSchema)

        # 添加节点
        builder.add_node("search_node", search_node)
        builder.add_node("reading_node", reading_node)
        builder.add_node("analyse_node", analyse_node)
        builder.add_node("writing_node", writing_node)
        builder.add_node("report_node", report_node)
        builder.add_node("handle_error_node", self.handle_error_node)

        builder.set_entry_point("search_node")

        # 定义工作流路径
        builder.add_edge(START, "search_node")
        builder.add_conditional_edges("search_node", self.condition_handler)
        builder.add_conditional_edges("reading_node", self.condition_handler)
        builder.add_conditional_edges("analyse_node", self.condition_handler)
        builder.add_conditional_edges("writing_node", self.condition_handler)
        builder.add_conditional_edges("report_node", self.condition_handler)
        builder.add_edge("handle_error_node", END)

        return builder.compile()

    async def run(self, user_request: str, max_papers: int = 50, db_id: str | None = None):
        """执行完整工作流"""
        # 初始化状态
        # await self.state_queue.put(BackToFrontData(step="start",state="processing",data=None))
        print("Starting workflow...")
        config.set("current_db_id", db_id)
        selected_db_name = None
        if db_id:
            database = knowledge_base.get_database_info(db_id)
            selected_db_name = database.get("name") if database else None
        history_task = create_task(
            query=user_request,
            selected_db_id=db_id,
            selected_db_name=selected_db_name,
        )
        await self.state_queue.put(
            BackToFrontData(
                step=ExecutionState.INITIALIZING,
                state="task_created",
                data={"task_id": history_task.task_id},
            )
        )
        retrieval_hits = []
        if db_id:
            try:
                retrieval_hits = await preview_knowledge_hits(user_request, db_id, top_k=5)
            except Exception as exc:
                print(f"Knowledge preview failed before workflow: {exc}")
        initial_state = PaperAgentState(
            user_request=user_request,
            max_papers=max_papers,
            error=NodeError(),
            config={
                "current_db_id": db_id,
                "selected_db_name": selected_db_name,
                "task_id": history_task.task_id,
                "retrieval_hits": [hit.model_dump() for hit in retrieval_hits],
            },  # 可以传入各种配置
        )

        # 运行图
        try:
            final_state = await self.graph.ainvoke(
                {"state_queue": self.state_queue, "value": initial_state}
            )
        except Exception as exc:
            fail_task(history_task.task_id, str(exc))
            raise
        final_value = (
            final_state.get("value", initial_state)
            if isinstance(final_state, dict)
            else initial_state
        )
        extracted_data = [
            paper.model_dump()
            for paper in (
                final_value.extracted_data.papers
                if final_value.extracted_data
                else []
            )
        ]
        citations = _paper_citations(final_value.search_results or []) + _hit_citations(
            retrieval_hits
        )
        if final_value.report_markdown:
            complete_task(
                task_id=history_task.task_id,
                report_markdown=final_value.report_markdown,
                technical_analysis=final_value.analyse_results,
                search_results=final_value.search_results or [],
                extracted_data=extracted_data,
                retrieval_hits=retrieval_hits,
                citations=citations,
            )
            set_latest_result(
                LatestResearchResult(
                    task_id=history_task.task_id,
                    query=user_request,
                    report_markdown=final_value.report_markdown,
                    selected_db_id=db_id,
                    selected_db_name=selected_db_name,
                    technical_analysis=final_value.analyse_results,
                    search_results=final_value.search_results or [],
                    extracted_data=extracted_data,
                    retrieval_hits=[hit.model_dump() for hit in retrieval_hits],
                    citations=citations,
                )
            )
        else:
            fail_task(history_task.task_id, "workflow finished without report")
        await self.state_queue.put(
            BackToFrontData(step=ExecutionState.FINISHED, state="finished", data=None)
        )


if __name__ == "__main__":
    # from IPython.display import Image, display

    # # Attempt to visualize the graph as a Mermaid diagram
    # try:
    #     display(Image(graph.get_graph().draw_mermaid_png()))
    # except Exception:
    #     # Handle cases where visualization fails (e.g., missing dependencies)
    #     pass
    orchestrator = PaperAgentOrchestrator()
    orchestrator.run("帮我写一篇有关llm在无人驾驶方面的调研报告。")
