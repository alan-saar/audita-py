import uuid
from fastapi import APIRouter, HTTPException, status
from app.core.hasher import calculate_digest, calculate_digest_hex
from app.schemas.document import StoreResponse, SubmitDocumentRequest
from app.services.blockchain import blockchain_service

router = APIRouter(prefix="/document", tags=["Document"])


@router.post("/", response_model=StoreResponse)
async def submit_document(request: SubmitDocumentRequest):
    """Recebe um log (ou lote de logs), calcula o hash SHA-256 no padrão Audita e grava na blockchain."""
    doc_id = request.id or str(uuid.uuid4())

    if blockchain_service.exists(doc_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"O identificador '{doc_id}' já está registrado na blockchain.",
        )

    # Converte o documento para dict/JSON se for um modelo Pydantic
    doc_data = request.document
    if hasattr(doc_data, "model_dump"):
        doc_data = doc_data.model_dump(mode="json")

    digest_bytes = calculate_digest(doc_data)
    digest_hex = calculate_digest_hex(doc_data)

    try:
        result = blockchain_service.store(doc_id, digest_bytes)
        return StoreResponse(
            id=doc_id,
            hash=digest_hex,
            tx_hash=result["tx_hash"],
            block_number=result["block_number"],
            contract_address=result["contract_address"],
            status=result["status"],
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Falha ao registrar log na blockchain: {str(e)}",
        )
