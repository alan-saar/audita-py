from fastapi import APIRouter, HTTPException, status
from app.schemas.document import GetHashResponse, StoreHashRequest, StoreResponse
from app.services.blockchain import blockchain_service

router = APIRouter(prefix="/signer", tags=["Signer"])


@router.get("/hash/{id}", response_model=GetHashResponse)
async def get_hash_signer(id: str):
    """Consulta o hash registrado na blockchain para um determinado ID (idêntico ao Audita)."""
    hash_hex = blockchain_service.get_hash(id)
    if hash_hex is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nenhum registro encontrado para o ID informado.",
        )
    return GetHashResponse(id=id, hash=hash_hex)


@router.post("/store", response_model=StoreResponse)
async def store_hash(request: StoreHashRequest):
    """Grava diretamente um hash de 32 bytes associado a um ID na blockchain."""
    try:
        digest_bytes = bytes.fromhex(request.hash.replace("0x", ""))
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Hash inválido. Deve ser uma string hexadecimal de 64 caracteres (32 bytes).",
        )

    if blockchain_service.exists(request.id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Este ID já foi registrado anteriormente na blockchain.",
        )

    try:
        result = blockchain_service.store(request.id, digest_bytes)
        return StoreResponse(
            id=request.id,
            hash=request.hash.replace("0x", ""),
            tx_hash=result["tx_hash"],
            block_number=result["block_number"],
            contract_address=result["contract_address"],
            status=result["status"],
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao registrar hash na blockchain: {str(e)}",
        )


@router.post("/deploy")
async def deploy_new_contract():
    """Realiza um novo deploy do contrato Auditability na blockchain."""
    try:
        address = blockchain_service.deploy_contract()
        return {
            "message": "Contrato Auditability implantado com sucesso",
            "contract_address": address,
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao implantar contrato: {str(e)}",
        )
