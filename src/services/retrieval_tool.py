import json
import traceback
from typing import Any, List

from src.core.config import config
from src.knowledge.knowledge import knowledge_base
from src.research.research_models import ResearchHit
from src.utils.log_utils import setup_logger


logger = setup_logger(__name__)


def _metadata_source(metadata: dict[str, Any]) -> str:
    return (
        metadata.get("source")
        or metadata.get("file_name")
        or metadata.get("filename")
        or metadata.get("title")
        or metadata.get("url")
        or "unknown"
    )


def _hit_id(source_type: str, index: int, metadata: dict[str, Any]) -> str:
    chunk_id = metadata.get("chunk_id") or metadata.get("file_id") or index + 1
    prefix = "Paper" if source_type == "paper" else "KB"
    return f"{prefix}-{chunk_id}"


def _format_hit(hit: ResearchHit) -> str:
    score_line = (
        f"\nSimilarity: {hit.similarity:.4f}"
        if isinstance(hit.similarity, float)
        else ""
    )
    return (
        f"[{hit.id}]\n"
        f"Source type: {hit.source_type}\n"
        f"Source: {hit.source}{score_line}\n"
        f"Content:\n{hit.content}\n"
        f"Metadata:\n{json.dumps(hit.metadata, ensure_ascii=False)}"
    )


async def query_database_hits(
    *,
    db_id: str | None,
    querys: List[str],
    source_type: str,
    top_k: int,
    similarity_threshold: float,
) -> list[ResearchHit]:
    if not db_id:
        return []

    results = await knowledge_base.aquery(
        querys,
        db_id=db_id,
        top_k=top_k,
        similarity_threshold=similarity_threshold,
    )
    if not results:
        return []

    hits: list[ResearchHit] = []
    if isinstance(results, list):
        for index, item in enumerate(results):
            if not isinstance(item, dict):
                continue
            metadata = dict(item.get("metadata") or {})
            similarity = item.get("score")
            if isinstance(similarity, (int, float)):
                metadata["similarity"] = float(similarity)
            hits.append(
                ResearchHit(
                    id=_hit_id(source_type, index, metadata),
                    source_type=source_type,
                    source=_metadata_source(metadata),
                    similarity=float(similarity)
                    if isinstance(similarity, (int, float))
                    else None,
                    content=str(item.get("content", "")),
                    metadata=metadata,
                )
            )
        return hits

    documents = results.get("documents") or []
    metadatas = results.get("metadatas") or []
    distances = results.get("distances") or []

    for index, document in enumerate(documents):
        metadata = dict(metadatas[index] if index < len(metadatas) else {})
        similarity = None
        if distances and index < len(distances):
            similarity = 1 - distances[index]
            metadata["similarity"] = similarity
        hits.append(
            ResearchHit(
                id=_hit_id(source_type, index, metadata),
                source_type=source_type,
                source=_metadata_source(metadata),
                similarity=similarity,
                content=str(document),
                metadata=metadata,
            )
        )
    return hits


async def preview_knowledge_hits(
    query: str, db_id: str | None, top_k: int = 5
) -> list[ResearchHit]:
    return await query_database_hits(
        db_id=db_id,
        querys=[query],
        source_type="kb",
        top_k=top_k,
        similarity_threshold=config.get_float("similarity_threshold"),
    )


async def retrieval_tool(querys: List[str]) -> List[str]:
    """
    Retrieve related chunks from the temporary paper KB and the user-selected KB.
    Results include source metadata so the writing agent can cite provenance.
    """
    try:
        if isinstance(querys, str):
            querys = [querys]

        hits: list[ResearchHit] = []
        hits.extend(
            await query_database_hits(
                db_id=config.get("tmp_db_id"),
                querys=querys,
                source_type="paper",
                top_k=config.get_int("tmpdb_top_k"),
                similarity_threshold=config.get_float("tmpdb_similarity_threshold"),
            )
        )
        hits.extend(
            await query_database_hits(
                db_id=config.get("current_db_id", default=None),
                querys=querys,
                source_type="kb",
                top_k=config.get_int("top_k"),
                similarity_threshold=config.get_float("similarity_threshold"),
            )
        )
        return [_format_hit(hit) for hit in hits]
    except Exception as e:
        logger.error(f"Knowledge retrieval failed {e}, {traceback.format_exc()}")
        return [f"Knowledge retrieval failed: {e}"]
