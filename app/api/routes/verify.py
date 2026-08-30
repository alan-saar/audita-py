from fastapi import APIRouter, HTTPException, status
from app.core.hasher import calculate_digest, calculate_digest_hex
from app.schemas.document import VerifyRequest, VerifyResponse
from app.services.blockchain import blockchain_service

router = APIRouter(prefix="/verify", tags=["Verification"])


@router.post("/", response_model=VerifyResponse)
async def verify_log_integrity(request: VerifyRequest):
    """Verifica a integridade de um log comparando seus dados/hash com o estado imutável da blockchain."""
    if not blockchain_service.exists(request.id):
        return VerifyResponse(
            id=request.id,
            is_valid=False,
            blockchain_hash=None,
            calculated_hash=None,
            proof_result=False,
            message="O identificador não foi encontrado na blockchain.",
        )

    blockchain_hash = blockchain_service.get_hash(request.id)

    # Determina os bytes de hash a serem comprovados
    if request.document is not None:
        doc_data = request.document
        if hasattr(doc_data, "model_dump"):
            doc_data = doc_data.model_dump(mode="json")
        digest_bytes = calculate_digest(doc_data)
        calculated_hash = calculate_digest_hex(doc_data)
    elif request.hash is not None:
        try:
            calculated_hash = request.hash.replace("0x", "")
            digest_bytes = bytes.fromhex(calculated_hash)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Formato de hash hexadecimal inválido.",
            )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="É necessário fornecer o campo 'document' ou o campo 'hash' para verificação.",
        )

    # Executa a prova formal através do smart contract
    proof_result = blockchain_service.proof(request.id, digest_bytes)
    is_valid = proof_result and (blockchain_hash.lower() == calculated_hash.lower())

    message = (
        "Log íntegro e autêntico! O hash confere com o registro imutável da blockchain."
        if is_valid
        else "Alerta de violação de integridade! Os dados não conferem com o registro da blockchain."
    )

    return VerifyResponse(
        id=request.id,
        is_valid=is_valid,
        blockchain_hash=blockchain_hash,
        calculated_hash=calculated_hash,
        proof_result=proof_result,
        message=message,
    )
