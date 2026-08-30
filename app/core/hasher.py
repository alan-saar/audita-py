import hashlib
import json
from typing import Any, List, Union


def serialize_canonical_json(doc: Any) -> str:
    """Serializa um dicionário/objeto para JSON determinístico e compacto."""
    if isinstance(doc, str):
        return doc
    return json.dumps(doc, separators=(",", ":"), ensure_ascii=False)


def calculate_digest(docs: Union[List[Any], Any]) -> bytes:
    """Calcula o digest SHA-256 idêntico ao Sha256HasherHelper do Audita.

    Para cada documento:
      partial = hex(sha256(partial + json_str))
    digest = sha256(partial) -> 32 bytes binários
    """
    if not isinstance(docs, list):
        docs = [docs]

    partial = ""
    for doc in docs:
        json_str = serialize_canonical_json(doc)
        combined = f"{partial}{json_str}".encode("utf-8")
        partial = hashlib.sha256(combined).hexdigest()

    final_digest = hashlib.sha256(partial.encode("utf-8")).digest()
    return final_digest


def calculate_digest_hex(docs: Union[List[Any], Any]) -> str:
    """Retorna o hash em formato hexadecimal (64 caracteres sem prefixo 0x)."""
    return calculate_digest(docs).hex()
