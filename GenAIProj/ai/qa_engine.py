# ==========================================================
# ENTERPRISE LABOUR LAW QA ENGINE - FINAL VERSION
# Hybrid Search | Auto Reload | Gemini Fallback | Audit
# ==========================================================

import json
import os
import time
import faiss
import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
from datetime import datetime
from ai.genai_client import client   # your Gemini client

# ==========================================================
# CONFIG
# ==========================================================

JSON_FILE = "labour_knowledge_base.json"
AUDIT_FILE = "audit_log.json"
SIMILARITY_THRESHOLD = 0.40

# ==========================================================
# GLOBAL OBJECTS
# ==========================================================

embedder = SentenceTransformer("all-MiniLM-L6-v2")
index = None
bm25 = None
legal_texts = []
rule_metadata = []
last_modified_time = None

app = FastAPI(title="Enterprise Labour Compliance AI")

# ==========================================================
# LOAD & AUTO-RELOAD KB
# ==========================================================

def load_knowledge_base():
    global legal_texts, rule_metadata, index, bm25, last_modified_time

    if not os.path.exists(JSON_FILE):
        raise FileNotFoundError("Knowledge base JSON not found.")

    modified_time = os.path.getmtime(JSON_FILE)

    if last_modified_time == modified_time:
        return

    with open(JSON_FILE, "r", encoding="utf-8") as f:
        rules = json.load(f)

    flat_texts = []
    metadata = []

    for rule in rules:
        text = f"""
        Law: {rule.get('law')}
        Section: {rule.get('section')}
        Title: {rule.get('title')}
        Category: {rule.get('category')}
        Rule: {rule.get('rule_text')}
        Formula: {rule.get('formula_display')}
        Conditions: {rule.get('conditions')}
        Effective Year: {rule.get('effective_year')}
        Keywords: {', '.join(rule.get('keywords', []))}
        """
        flat_texts.append(text.strip())
        metadata.append(rule)

    legal_texts = flat_texts
    rule_metadata = metadata

    embeddings = embedder.encode(legal_texts, convert_to_numpy=True)
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    tokenized = [doc.split() for doc in legal_texts]
    bm25 = BM25Okapi(tokenized)

    last_modified_time = modified_time
    print("Knowledge Base Loaded / Reloaded.")

# ==========================================================
# HYBRID RETRIEVE
# ==========================================================

def hybrid_retrieve(query, top_k=3):
    load_knowledge_base()

    if not legal_texts:
        return [], []

    q_vec = embedder.encode([query], convert_to_numpy=True)
    distances, vector_indices = index.search(q_vec, top_k)

    similarity_scores = 1 / (1 + distances[0])

    if similarity_scores[0] < SIMILARITY_THRESHOLD:
        return [], []

    tokenized_query = query.split()
    bm25_scores = bm25.get_scores(tokenized_query)
    bm25_indices = np.argsort(bm25_scores)[-top_k:]

    combined = list(set(vector_indices[0].tolist() + bm25_indices.tolist()))

    results = [legal_texts[i] for i in combined]
    matched_rules = [rule_metadata[i] for i in combined]

    return results, matched_rules

# ==========================================================
# CONFLICT DETECTION
# ==========================================================

def detect_conflict(rules):
    formulas = set()
    for rule in rules:
        if rule.get("formula_display"):
            formulas.add(rule["formula_display"])
    return len(formulas) > 1

# ==========================================================
# CONFIDENCE
# ==========================================================

def compute_confidence(count):
    if count >= 5:
        return "High"
    elif count >= 3:
        return "Medium"
    return "Low"

# ==========================================================
# AUDIT LOG
# ==========================================================

def log_audit(query, answer, confidence):
    if not os.path.exists(AUDIT_FILE):
        with open(AUDIT_FILE, "w") as f:
            json.dump([], f)

    try:
        with open(AUDIT_FILE, "r") as f:
            logs = json.load(f)
    except:
        logs = []

    logs.append({
        "timestamp": datetime.utcnow().isoformat(),
        "query": query,
        "answer": answer,
        "confidence": confidence
    })

    with open(AUDIT_FILE, "w") as f:
        json.dump(logs, f, indent=2)

# ==========================================================
# GEMINI FALLBACK
# ==========================================================

def gemini_fallback(query):

    prompt = f"""
You are a Wage Law Compliance Assistant.

STRICT:
- Answer ONLY if question relates to:
  Code on Wages 2019,
  Code on Social Security 2020,
  EPF Act,
  Minimum Wage,
  PF, ESI, Gratuity, Bonus, Leave Encashment.
- If unrelated say: Out of scope.

Return JSON only:
{{
  "law": "",
  "section": "",
  "title": "",
  "category": "",
  "risk_level": "Medium",
  "transitional": false,
  "applicability": "",
  "rule_type": "Generated",
  "rule_text": "",
  "formula_machine": "",
  "formula_display": "",
  "conditions": "",
  "effective_year": "",
  "keywords": []
}}

The "explanation" field should contain a brief 1-2 sentence plain English summary of what this rule means in practice.

Question:
{query}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config={"temperature": 0.1}
    )

    return response.text.strip()

# ==========================================================
# ADD TO KB
# ==========================================================

def add_to_kb(new_rule):
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Prevent duplicate by title
    for rule in data:
        if rule.get("title") == new_rule.get("title"):
            return False

    new_rule["id"] = str(int(time.time()))
    data.append(new_rule)

    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return True

# ==========================================================
# REQUEST MODEL
# ==========================================================

class QuestionRequest(BaseModel):
    question: str

# ==========================================================
# MAIN ENDPOINT
# ==========================================================


def ask_question(query):

   
    context_list, matched_rules = hybrid_retrieve(query)

    # ======================================================
    # KB FAILED → GEMINI
    # ======================================================

    if not context_list:

        gemini_response = gemini_fallback(query)

        if "Out of scope" in gemini_response:
            return {
                "answer": "Out of scope",
                "confidence": "Low",
                "conflict_detected": False
            }

        try:
            new_rule = json.loads(gemini_response)
            inserted = add_to_kb(new_rule)

            return {
                "answer": new_rule,
                "confidence": "Medium",
                "conflict_detected": False,
                "source": "gemini_fallback",
                "added_to_kb": inserted
            }

        except:
            return {
                "answer": gemini_response,
                "confidence": "Low",
                "conflict_detected": False
            }

    # ======================================================
    # KB SUCCESS
    # ======================================================

    context = "\n".join(context_list[:5])
    conflict = detect_conflict(matched_rules)
    confidence = compute_confidence(len(context_list))

    prompt = f"""
You are an Enterprise Payroll Compliance AI.
STRICT RULES:
1. Use ONLY the provided context.
2. Do not invent laws or formulas.
3. If sufficient data exists for calculation, compute the amount.
4. If some wage breakup data is missing, treat provided Basic Pay as Wages unless Gross Salary is given.
5. If required inputs are completely missing, clearly state what is missing.
6. Keep the answer short and structured.

Return format:

Law Applied:
Formula Used:
Assumptions (if any):
Calculation:
Final Answer:

Conflict Detected: {conflict}

Context:
{context}

Question:
{query}

Short structured answer:
"""

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt,
        config={"temperature": 0.1}
    )

    answer_text = response.text.strip()
    log_audit(query, answer_text, confidence)
    print(prompt)
    return {
        "answer": answer_text,
        "confidence": confidence,
        "conflict_detected": conflict,
        "source": "knowledge_base"
    }
