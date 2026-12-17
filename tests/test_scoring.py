"""Tests for the transparent recall relevance scorer."""

import unicodedata

from hydramind.db import HydraDBConfig
from hydramind.tools import MemoryService, keyword_overlap_score


def test_keyword_overlap_is_transparent_and_bounded() -> None:
    assert keyword_overlap_score("HydraDB trust graph", "HydraDB graph memory") == 2 / 3
    assert keyword_overlap_score("unrelated tokens", "HydraDB graph memory") == 0.0
    assert keyword_overlap_score("", "anything") == 0.0
    content = "The production routing policy requires direct traffic."
    assert keyword_overlap_score("How should production route?", content) == 1.0
    assert keyword_overlap_score("Who owns the production routing policy?", content) == 0.75


def test_exact_non_latin_matches_score_positively() -> None:
    assert keyword_overlap_score("部署需要批准", "部署需要批准") == 1.0
    assert keyword_overlap_score("политика развёртывания", "политика развёртывания") == 1.0
    assert keyword_overlap_score("प्रबंधन नीति", "प्रबंधन नीति लागू है") == 1.0
    assert keyword_overlap_score("Ελληνικά δεδομένα", "δεδομένα Ελληνικά") == 1.0
    assert keyword_overlap_score("นโยบายการปรับใช้", "นโยบายการปรับใช้ ต้องได้รับอนุมัติ") == 1.0


def test_unsegmented_scripts_match_words_inside_sentences() -> None:
    assert keyword_overlap_score("部署", "生产部署需要批准") == 1.0
    assert keyword_overlap_score("デプロイ", "本番のデプロイには承認が必要") == 1.0


def test_unrelated_non_latin_text_still_abstains() -> None:
    assert keyword_overlap_score("数据库备份", "部署需要批准") == 0.0
    assert keyword_overlap_score("резервная копия", "политика развёртывания") == 0.0
    assert keyword_overlap_score("बैकअप", "प्रबंधन नीति") == 0.0
    assert keyword_overlap_score("、。！？", "部署需要批准") == 0.0


def test_combining_marks_do_not_split_words() -> None:
    # Devanagari vowel signs are combining marks; splitting on them would create
    # meaningless one-letter fragments that match unrelated text.
    assert keyword_overlap_score("नीति", "नमस्ते") == 0.0


def test_normalization_and_case() -> None:
    composed = unicodedata.normalize("NFC", "café déploiement")
    decomposed = unicodedata.normalize("NFD", "Café Déploiement")
    assert composed != decomposed
    assert keyword_overlap_score(decomposed, composed) == 1.0
    assert keyword_overlap_score("ＨｙｄｒａＤＢ", "HydraDB graph") == 1.0
    assert keyword_overlap_score("STRASSE", "straße") == 1.0
    # Accents are significant, and accented words are no longer truncated at the accent.
    assert keyword_overlap_score("cafe", "café") == 0.0
    assert keyword_overlap_score("café", "caf") == 0.0


def test_mixed_scripts() -> None:
    assert keyword_overlap_score("HydraDB 部署策略", "部署策略 uses HydraDB") == 1.0
    assert keyword_overlap_score("HydraDB политика", "HydraDB deployment") == 0.5
    assert keyword_overlap_score("Python3部署", "使用Python3部署") == 1.0


class _CandidateDB:
    """Return fixed recall candidates without a live HydraDB."""

    config = HydraDBConfig()

    def __init__(self, rows: list[dict[str, object]]) -> None:
        self._rows = rows

    def query(self, *_: object, **__: object) -> list[dict[str, object]]:
        return self._rows

    def execute_write(self, *_: object, **__: object) -> list[object]:
        raise AssertionError("recall must not write")


def _candidate(memory_id: int, content: str, trust: float = 1.0) -> dict[str, object]:
    return {
        "id": memory_id,
        "content": content,
        "trust_score": trust,
        "status": "active",
        "created_at": f"2026-12-0{memory_id}T00:00:00.000000Z",
    }


def test_recall_returns_non_latin_matches_and_abstains_otherwise() -> None:
    service = MemoryService(
        _CandidateDB(  # type: ignore[arg-type]
            [
                _candidate(1, "部署需要批准"),
                _candidate(2, "политика развёртывания требует одобрения", trust=0.6),
                _candidate(3, "The deployment policy requires approval."),
            ]
        )
    )

    assert [memory["id"] for memory in service.recall("部署需要批准", "acme")] == ["1"]
    assert [memory["id"] for memory in service.recall("политика развёртывания", "acme")] == ["2"]
    assert [memory["id"] for memory in service.recall("deployment policy", "acme")] == ["3"]
    assert service.recall("数据库备份", "acme") == []
    assert service.recall("резервная копия", "acme") == []
