
import re
import json
from typing import List

from sqlalchemy.orm import Session
from .models import Practice, Source, KnowledgeChunk
from .config import (
    USE_EMBEDDINGS,
    EMBEDDING_MODEL,
    RAG_MIN_SCORE,
    GROQ_API_KEY,
    GROQ_MODEL,
    GROQ_BASE_URL,
)

DISCLAIMER = (
    "NANI AI is an educational cultural knowledge archive, not medical advice, "
    "diagnosis, or treatment. It does not replace a qualified healthcare "
    "professional. Do not use its responses to make personal health decisions."
)


# ---------------------------------------------------------
# TEXT CHUNKING
# ---------------------------------------------------------

def split_chunks(text, size=850, overlap=120):
    text = re.sub(r"\s+", " ", text).strip()

    if not text:
        return []

    chunks = []
    start = 0

    while start < len(text):
        chunks.append(text[start:start + size])

        if start + size >= len(text):
            break

        start += size - overlap

    return chunks


# ---------------------------------------------------------
# OPTIONAL SEMANTIC EMBEDDINGS
# ---------------------------------------------------------

def embed_texts(texts):
    if not USE_EMBEDDINGS or not texts:
        return []

    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(EMBEDDING_MODEL)

    vectors = model.encode(
        texts,
        normalize_embeddings=True
    )

    return vectors.tolist()


# ---------------------------------------------------------
# INGEST KNOWLEDGE INTO DATABASE
# ---------------------------------------------------------

def ingest(db, practice_id, text, source_id=None):
    parts = split_chunks(text)

    db.query(KnowledgeChunk).filter_by(
        practice_id=practice_id,
        source_id=source_id
    ).delete()

    vectors = embed_texts(parts) if USE_EMBEDDINGS else []

    for i, part in enumerate(parts):
        vector_json = (
            json.dumps(vectors[i])
            if vectors
            else ""
        )

        chunk = KnowledgeChunk(
            practice_id=practice_id,
            source_id=source_id,
            chunk_index=i,
            text=part,
            embedding_json=vector_json
        )

        db.add(chunk)

    db.commit()

    return len(parts)


# ---------------------------------------------------------
# LEXICAL RETRIEVAL
# ---------------------------------------------------------

def lexical_score(query, text):
    # Unicode-aware tokenization supports more than English scripts.
    query_tokens = set(re.findall(r"\w+", query.lower()))
    text_tokens = set(re.findall(r"\w+", text.lower()))

    if not query_tokens:
        return 0.0

    overlap = len(query_tokens & text_tokens)

    return overlap / len(query_tokens)


# ---------------------------------------------------------
# RETRIEVE RELEVANT KNOWLEDGE
# ---------------------------------------------------------

def retrieve(db, question, k=5):
    chunks = db.query(KnowledgeChunk).all()

    # If no chunks exist, retrieve from practice records directly.
    if not chunks:
        for practice in db.query(Practice).all():
            text = (
                f"Practice: {practice.practice_name}; "
                f"Region/community: {practice.region_community}; "
                f"Cultural background: {practice.cultural_background}; "
                f"Traditional claim: {practice.traditional_claim}; "
                f"Ingredients/components: {practice.ingredients}; "
                f"Traditional use: {practice.intended_traditional_use}; "
                f"Scientific evidence: {practice.evidence_summary}; "
                f"Evidence limitations: {practice.evidence_limitations}; "
                f"Safety concerns: {practice.safety_concerns}"
            )

            temp_chunk = type(
                "TempChunk",
                (),
                {
                    "id": None,
                    "practice_id": practice.id,
                    "source_id": None,
                    "text": text,
                    "embedding_json": ""
                }
            )()

            chunks.append(temp_chunk)

    if not chunks:
        return []

    question_vector = None

    if USE_EMBEDDINGS:
        vectors = embed_texts([question])

        if vectors:
            question_vector = vectors[0]

    ranked = []

    for chunk in chunks:
        score = lexical_score(question, chunk.text)

        # Blend lexical and semantic relevance if embeddings are enabled.
        if question_vector is not None and chunk.embedding_json:
            import numpy as np

            chunk_vector = np.array(
                json.loads(chunk.embedding_json)
            )

            semantic_score = max(
                0.0,
                float(np.dot(question_vector, chunk_vector))
            )

            score = (
                0.45 * score
                + 0.55 * semantic_score
            )

        ranked.append((score, chunk))

    ranked.sort(
        key=lambda item: item[0],
        reverse=True
    )

    results = []

    for score, chunk in ranked[:k]:
        if score <= 0:
            continue

        results.append({
            "score": round(float(score), 4),
            "chunk_id": chunk.id,
            "practice_id": chunk.practice_id,
            "source_id": chunk.source_id,
            "text": chunk.text
        })

    return results


# ---------------------------------------------------------
# SOURCE METADATA
# ---------------------------------------------------------

def source_info(db, source_id):
    if not source_id:
        return None

    source = db.get(Source, source_id)

    if not source:
        return None

    return {
        "source_id": source.id,
        "title": source.title,
        "url": source.url,
        "doi": source.doi,
        "year": source.publication_year,
        "verified": source.verified
    }


# ---------------------------------------------------------
# BUILD CONTEXT FOR GROQ
# ---------------------------------------------------------

def build_context(db, hits):
    context_parts = []

    for hit in hits:
        source = source_info(
            db,
            hit["source_id"]
        )

        if source:
            source_status = (
                "VERIFIED"
                if source["verified"]
                else "NOT VERIFIED"
            )

            source_description = (
                f"Source ID: {source['source_id']}\n"
                f"Title: {source['title']}\n"
                f"URL: {source['url']}\n"
                f"DOI: {source['doi']}\n"
                f"Publication year: {source['year']}\n"
                f"Verification status: {source_status}"
            )

        else:
            source_description = (
                "No linked scientific source record. "
                "Treat this as an archived knowledge/practice record, "
                "not as independently verified scientific evidence."
            )

        context_parts.append(
            f"[Practice #{hit['practice_id']} | "
            f"Chunk #{hit['chunk_id']} | "
            f"Source #{hit['source_id']} | "
            f"Retrieval score {hit['score']}]\n"
            f"{source_description}\n"
            f"Retrieved content:\n{hit['text']}"
        )

    return "\n\n---\n\n".join(context_parts)


# ---------------------------------------------------------
# GROQ-GENERATED ANSWER USING RETRIEVED CONTEXT
# ---------------------------------------------------------

def answer(db: Session, question: str):
    hits = retrieve(db, question)

    source_ids = {
        hit["source_id"]
        for hit in hits
        if hit["source_id"] is not None
    }

    sources = [
        source_info(db, source_id)
        for source_id in source_ids
    ]

    sources = [
        source
        for source in sources
        if source is not None
    ]

    # Abstain if no relevant information was retrieved.
    if not hits or hits[0]["score"] < RAG_MIN_SCORE:
        return {
            "answer": (
                "I could not retrieve sufficiently relevant information "
                "from the NANI AI knowledge archive. Evidence is insufficient "
                "to provide a source-grounded answer."
            ),
            "retrieved": hits,
            "sources": sources,
            "abstained": True,
            "mode": "abstention",
            "disclaimer": DISCLAIMER
        }

    context = build_context(db, hits)

    # If no Groq API key is configured, return retrieved content only.
    if not GROQ_API_KEY:
        return {
            "answer": (
                "AI generation is not configured. "
                "The retrieved archive passages are available for review, "
                "but no AI-generated answer was produced."
            ),
            "retrieved": hits,
            "sources": sources,
            "abstained": False,
            "mode": "retrieval-only",
            "disclaimer": DISCLAIMER
        }

    system_prompt = """
You are NANI AI (Native Ancestral Knowledge Intelligence).

Your purpose is to preserve cultural and intergenerational traditional
knowledge while carefully explaining available scientific evidence.

IMPORTANT SAFETY AND EVIDENCE RULES:

1. Answer using ONLY the retrieved context provided in this prompt.
2. Never invent facts, studies, authors, source URLs, or citations.
3. Clearly distinguish traditional cultural claims from scientific findings.
4. A traditional claim is not automatically a scientifically established fact.
5. Explain evidence limitations and uncertainty when the context supports doing so.
6. Clearly identify sources marked NOT VERIFIED.
7. Do not describe unverified sources as scientifically established evidence.
8. Do not diagnose, prescribe, recommend treatment, or suggest medication changes.
9. Do not claim that a traditional practice cures or treats a disease.
10. Do not give personalized medical advice or instructions for medical use.
11. If safety, contraindications, or interactions are not documented,
    say that the retrieved information does not establish them.
12. If the retrieved information does not answer the question,
    explicitly state that the evidence in the archive is insufficient.
13. Respect cultural knowledge and avoid dismissive or stereotypical language.
14. Use citations only in the exact form of retrieved markers such as
    [Source #3] or [Practice #2].
15. Do not cite a source unless it appears in the retrieved context.
16. End with a concise reminder that NANI AI is an educational cultural
    archive and not medical advice.

Use a clear, accessible format:
- Traditional knowledge and cultural context
- What the retrieved scientific evidence says
- Limitations and uncertainty
- Safety information, if available
- Sources
"""

    try:
        from openai import OpenAI

        client = OpenAI(
            api_key=GROQ_API_KEY,
            base_url=GROQ_BASE_URL
        )

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            temperature=0.2,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": (
                        f"Question:\n{question}\n\n"
                        f"Retrieved evidence context:\n{context}"
                    )
                }
            ]
        )

        generated_answer = (
            response.choices[0].message.content or ""
        ).strip()

        if not generated_answer:
            generated_answer = (
                "Groq returned an empty response. "
                "Please review the retrieved archive passages."
            )

        return {
            "answer": generated_answer,
            "retrieved": hits,
            "sources": sources,
            "abstained": False,
            "mode": "RAG+Groq",
            "disclaimer": DISCLAIMER
        }

    except Exception as exc:
        # Log the technical error in the backend terminal.
        print(
            f"Groq API error: {type(exc).__name__}: {exc}"
        )

        return {
            "answer": (
                "The evidence passages were retrieved, but Groq could not "
                "generate a response. Please review the retrieved records "
                "directly. No AI-generated medical interpretation was produced."
            ),
            "retrieved": hits,
            "sources": sources,
            "abstained": False,
            "mode": "groq-error",
            "disclaimer": DISCLAIMER
        }