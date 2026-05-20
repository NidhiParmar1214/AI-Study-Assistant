from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import random
import os
import json
from datetime import datetime

# Store multiple documents by id: {file_id: {"filename": ..., "documents": [...], "full_text": ..., "created": ...}}
documents_store = {}

# persist minimal file index
_INDEX_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "uploads", "index.json"))
os.makedirs(os.path.dirname(_INDEX_PATH), exist_ok=True)


def _load_index():
    try:
        if os.path.exists(_INDEX_PATH):
            with open(_INDEX_PATH, "r", encoding="utf-8") as fh:
                return json.load(fh)
    except Exception:
        pass
    return {}


def _save_index(meta):
    try:
        with open(_INDEX_PATH, "w", encoding="utf-8") as fh:
            json.dump(meta, fh)
    except Exception:
        pass


# On-import: load minimal persisted index so uploaded files survive server restarts
try:
    _meta = _load_index()
    for fid, fname in (_meta or {}).items():
        if fid not in documents_store:
            upload_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "uploads"))
            candidate = os.path.join(upload_dir, fname) if fname else None
            created = datetime.utcnow().isoformat()
            size = None
            try:
                if candidate and os.path.exists(candidate):
                    size = os.path.getsize(candidate)
                    created = datetime.utcfromtimestamp(os.path.getmtime(candidate)).isoformat()
            except Exception:
                pass
            documents_store[fid] = {
                "filename": fname or fid,
                "documents": [],
                "full_text": "",
                "created": created,
                "size": size,
                "owner": None,
            }
except Exception:
    pass


def _ensure_store_entry(file_id, filename=None):
    if file_id not in documents_store:
        documents_store[file_id] = {
            "filename": filename or file_id,
            "documents": [],
            "full_text": "",
            "created": datetime.utcnow().isoformat(),
            "size": None,
            "owner": None,
        }


def list_files(owner: str | None = None):
    items = []
    for fid, v in documents_store.items():
        if owner is not None and v.get("owner") != owner:
            continue
        items.append({"id": fid, "filename": v.get("filename"), "created": v.get("created"), "size": v.get("size")})
    try:
        items.sort(key=lambda x: x.get("created") or "", reverse=True)
    except Exception:
        pass
    return items


def _split_sentences(text: str):
    # naive sentence splitter keeping punctuation
    parts = [s.strip() for s in text.replace("\n", " ").split(".")]
    return [p for p in parts if p]


def add_text(text: str):
    """Append text to the in-memory store and create chunks for search.

    Additive behavior is not used by the current Flask routes.
    """
    if not text:
        return
    fid = "default"
    _ensure_store_entry(fid, filename="default")
    replace_text_for(fid, text)


def replace_text_for(file_id: str, text: str, filename: str | None = None, owner: str | None = None):
    """Replace the content for a specific file id (single-document mode per file)."""
    _ensure_store_entry(file_id, filename)
    entry = documents_store[file_id]

    entry["full_text"] = text or ""
    entry["documents"] = []

    if owner:
        entry["owner"] = owner
    if filename:
        entry["filename"] = filename

    words = (text or "").split()
    for i in range(0, len(words), 250):
        chunk = " ".join(words[i : i + 250])
        if chunk.strip():
            entry["documents"].append(chunk)

    try:
        meta = _load_index()
        meta[file_id] = entry.get("filename")
        _save_index(meta)
    except Exception:
        pass


def set_file_size(file_id: str, size: int):
    _ensure_store_entry(file_id)
    documents_store[file_id]["size"] = size


def delete_file(file_id: str, owner: str | None = None):
    try:
        if file_id in documents_store:
            if owner and documents_store[file_id].get("owner") != owner:
                return False
            del documents_store[file_id]

        meta = _load_index()
        if file_id in meta:
            del meta[file_id]
            _save_index(meta)
        return True
    except Exception:
        return False


def replace_text(text: str):
    """Clear existing index and replace with new text (single-document mode)."""
    fid = "default"
    replace_text_for(fid, text)


def _ensure_documents(file_id=None):
    if file_id:
        return file_id in documents_store and bool(documents_store[file_id].get("documents"))
    return bool(documents_store)


def _latest_file_for_owner(owner: str | None):
    candidates = [(fid, v) for fid, v in documents_store.items() if owner is None or v.get("owner") == owner]
    if not candidates:
        return None
    candidates.sort(key=lambda it: it[1].get("created") or "", reverse=True)
    return candidates[0][0]


def search(query, top_k=2, file_id: str | None = None, owner: str | None = None):
    """Return the top-k most relevant document chunks concatenated as an answer."""
    fid = file_id or _latest_file_for_owner(owner)
    if not fid or not _ensure_documents(fid):
        return "Please upload PDF first."

    documents = documents_store[fid]["documents"]
    vectorizer = TfidfVectorizer(stop_words="english")
    vectors = vectorizer.fit_transform(documents + [query])
    sims = cosine_similarity(vectors[-1], vectors[:-1]).flatten()
    if sims.size == 0:
        return "Not enough content to search."

    top_idxs = sims.argsort()[::-1][:top_k]
    results = [documents[i] for i in top_idxs]
    return "\n\n".join(results)


def answer_question(query, top_k=3, max_sentences=3, file_id: str | None = None, owner: str | None = None):
    """Retrieval + extractive answer."""
    if not _ensure_documents():
        return "Please upload PDF first."

    retrieved = search(query, top_k=top_k, file_id=file_id, owner=owner).split("\n\n")
    all_sents = []
    for chunk in retrieved:
        all_sents.extend(_split_sentences(chunk))

    if not all_sents:
        return "No helpful information found."

    try:
        vectorizer = TfidfVectorizer(stop_words="english")
        vecs = vectorizer.fit_transform(all_sents + [query])
        sims = cosine_similarity(vecs[-1], vecs[:-1]).flatten()
    except Exception:
        q_tokens = set([t.lower() for t in query.split() if t.isalpha()])
        sims = []
        for s in all_sents:
            s_tokens = set([t.strip(".,()[]{}:;").lower() for t in s.split() if t.isalpha()])
            sims.append(len(q_tokens & s_tokens))
        sims = np.asarray(sims)

    if sims.size == 0 or np.all(sims == 0):
        first_chunk = retrieved[0] if retrieved else ""
        s = _split_sentences(first_chunk)
        return (". ".join(s[:max_sentences]) + ".") if s else "No helpful information found."

    top_idx = sims.argsort()[::-1][:max_sentences]
    top_idx_sorted = sorted(top_idx)
    selected = [all_sents[i] for i in top_idx_sorted]
    return ". ".join(selected) + "."


def get_summary(num_sentences=5, file_id: str | None = None, owner: str | None = None):
    fid = file_id or _latest_file_for_owner(owner)
    if not fid or not _ensure_documents(fid):
        return "Please upload PDF first."

    full_text = documents_store[fid].get("full_text", "")
    sentences = _split_sentences(full_text)
    if len(sentences) <= num_sentences:
        return ". ".join(sentences) + ("." if sentences else "")

    vectorizer = TfidfVectorizer(stop_words="english")
    sent_vecs = vectorizer.fit_transform(sentences)
    centroid = sent_vecs.mean(axis=0)
    sims = cosine_similarity(sent_vecs, np.asarray(centroid)).flatten()

    top_idx = sims.argsort()[::-1][:num_sentences]
    top_idx_sorted = sorted(top_idx)
    summary_sentences = [sentences[i] for i in top_idx_sorted]
    return ". ".join(summary_sentences) + "."


def get_mcqs(num_questions=5, file_id: str | None = None, owner: str | None = None):
    """Generate MCQs from actual uploaded text (cloze-style).

    Output format matches the frontend expectations used by this project.
    """
    fid = file_id or _latest_file_for_owner(owner)
    if not fid or not _ensure_documents(fid):
        return "Please upload PDF first."

    full_text = documents_store[fid].get("full_text", "")
    sentences = _split_sentences(full_text)
    if not sentences:
        return "Not enough content to generate MCQs."

    # Sentence importance
    vectorizer = TfidfVectorizer(stop_words="english", max_features=800)
    try:
        sent_vecs = vectorizer.fit_transform(sentences)
    except Exception:
        sent_vecs = None

    if sent_vecs is None or sent_vecs.shape[0] == 0:
        ranked = list(range(min(num_questions, len(sentences))))
    else:
        centroid = np.asarray(sent_vecs.mean(axis=0))
        scores = cosine_similarity(sent_vecs, centroid).flatten()
        ranked = list(np.argsort(scores)[::-1])

    # Keyword candidates from the same TF-IDF vocabulary
    features = vectorizer.get_feature_names_out().tolist()
    candidates = [f for f in features if len(f) > 3]
    if len(candidates) < 4:
        candidates = features[:200] if features else candidates
    if not candidates:
        return "Not enough content to generate MCQs."

    import re

    def _blank_sentence(sentence: str, keyword: str):
        pattern = re.compile(r"\\b" + re.escape(keyword) + r"\\b", flags=re.IGNORECASE)
        return pattern.sub("____", sentence, count=1)

    mcqs = []
    used_stems = set()
    q_num = 1

    for si in ranked:
        if q_num > num_questions:
            break

        stem = sentences[si].strip()
        if not stem or stem in used_stems:
            continue

        # pick a keyword that actually appears in this sentence
        keyword = None
        stem_lower = stem.lower()
        for kw in candidates:
            if kw.lower() in stem_lower:
                keyword = kw
                break
        if keyword is None:
            continue

        distractors = [c for c in candidates if c.lower() != keyword.lower()]
        random.shuffle(distractors)
        opts = [keyword] + distractors[:3]
        opts = list(dict.fromkeys([o for o in opts if o]))
        while len(opts) < 4 and distractors:
            nxt = distractors.pop()
            if nxt not in opts:
                opts.append(nxt)
        random.shuffle(opts)

        correct_letter = chr(65 + opts.index(keyword))
        blanked = _blank_sentence(stem, keyword)

        q = f"Q{q_num}. {blanked}\n"
        for j, opt in enumerate(opts):
            q += f"{chr(65 + j)}. {opt}\n"
        q += f"\nAnswer: {correct_letter}. {keyword}\n\n"

        mcqs.append(q)
        used_stems.add(stem)
        q_num += 1

    if not mcqs:
        return "Not enough content to generate MCQs."
    return "\n".join(mcqs)


def get_answer_by_marks(marks, file_id: str | None = None, owner: str | None = None):
    """Return marks-based Q&A (without showing the word 'marks').

    Output:
      - Question: <extractable question from the most relevant sentence>
      - Answer: <short description from the top relevant sentences>

    The frontend buttons call this with inputs like '1 Mark', '2 Marks',
    '4 Marks', '5 Mark', '7 Marks'.
    """

    fid = file_id or _latest_file_for_owner(owner)
    if not fid or not _ensure_documents(fid):
        return "Please upload PDF first."

    full_text = documents_store[fid].get("full_text", "")
    sentences = _split_sentences(full_text)
    if not sentences:
        return "Not enough content."

    mapping = {
        "1 Mark": 1,
        "1 Marks": 1,
        "2 Mark": 2,
        "2 Marks": 2,
        "4 Mark": 4,
        "4 Marks": 4,
        "5 Mark": 5,
        "5 Marks": 5,
        "7 Mark": 7,
        "7 Marks": 7,
    }
    count = mapping.get(marks, 3)

    vectorizer = TfidfVectorizer(stop_words="english")
    try:
        sent_vecs = vectorizer.fit_transform(sentences)
    except Exception:
        q = sentences[0]
        a = ". ".join(sentences[:count]) + "."
        return f"Question: {q}\nAnswer: {a}"

    centroid = sent_vecs.mean(axis=0)
    sims = cosine_similarity(sent_vecs, np.asarray(centroid)).flatten()

    top_idx = sims.argsort()[::-1][: max(1, count)]
    top_idx_sorted = sorted(top_idx)

    question_sentence = sentences[top_idx_sorted[0]] if top_idx_sorted else sentences[0]
    answer_sentences = [sentences[i] for i in top_idx_sorted]
    answer_text = ". ".join(answer_sentences) + "."

    return f"Question: {question_sentence}\nAnswer: {answer_text}"


