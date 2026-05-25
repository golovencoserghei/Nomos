import uuid

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import (
    Distance,
    Filter,
    FieldCondition,
    MatchAny,
    MatchValue,
    PointStruct,
    VectorParams,
)

from app.core.config import settings
from app.services.embedding import embed


VECTOR_SIZE = 384  # all-MiniLM-L6-v2 output dim


def get_client() -> AsyncQdrantClient:
    return AsyncQdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)


async def ensure_collection() -> None:
    client = get_client()
    existing = await client.get_collections()
    names = [c.name for c in existing.collections]
    if settings.qdrant_collection not in names:
        await client.create_collection(
            collection_name=settings.qdrant_collection,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )


async def upsert_artifact(artifact_id: uuid.UUID, space_ids: list[uuid.UUID], text: str) -> str:
    client = get_client()
    vector = embed(text)
    point_id = str(artifact_id)
    await client.upsert(
        collection_name=settings.qdrant_collection,
        points=[
            PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "artifact_id": str(artifact_id),
                    # хранит все space_ids — поиск фильтрует по пересечению
                    "space_ids": [str(s) for s in space_ids],
                },
            )
        ],
    )
    return point_id


async def search_artifacts(
    query: str,
    allowed_space_ids: list[uuid.UUID],
    limit: int = 5,
    score_threshold: float = 0.5,
) -> list[dict]:
    """Возвращает только артефакты из пространств доступных пользователю."""
    if not allowed_space_ids:
        return []

    client = get_client()
    vector = embed(query)

    results = await client.search(
        collection_name=settings.qdrant_collection,
        query_vector=vector,
        query_filter=Filter(
            must=[
                FieldCondition(
                    key="space_ids",
                    match=MatchAny(any=[str(s) for s in allowed_space_ids]),
                )
            ]
        ),
        limit=limit,
        score_threshold=score_threshold,
        with_payload=True,
    )
    return [
        {"artifact_id": r.payload["artifact_id"], "score": r.score}
        for r in results
    ]


async def delete_artifact(artifact_id: uuid.UUID) -> None:
    client = get_client()
    await client.delete(
        collection_name=settings.qdrant_collection,
        points_selector=[str(artifact_id)],
    )
