from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


class FirewallLog(BaseModel):
    dst_ip: str
    dst_port: int
    dst_mapped_ip: Optional[str] = ""
    dst_mapped_port: Optional[int] = 0
    src_ip: str
    src_port: int
    src_mapped_ip: Optional[str] = ""
    src_mapped_port: Optional[int] = 0
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class DhcpLog(BaseModel):
    ip: str
    mac: str
    lease_time: int
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class RadiusLog(BaseModel):
    mac: str
    username: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SubmitDocumentRequest(BaseModel):
    id: Optional[str] = Field(
        None,
        description="Identificador único (UUID). Se não informado, será gerado automaticamente.",
    )
    document: Union[FirewallLog, DhcpLog, RadiusLog, Dict[str, Any], List[Dict[str, Any]]] = Field(
        ..., description="Conteúdo do log ou lote de logs"
    )


class StoreHashRequest(BaseModel):
    id: str = Field(..., description="Identificador único do registro (ex: UUID)")
    hash: str = Field(
        ..., description="Hash hexadecimal de 32 bytes (64 caracteres) a ser gravado"
    )


class StoreResponse(BaseModel):
    id: str
    hash: str
    tx_hash: str
    block_number: int
    contract_address: str
    status: str = "success"


class GetHashResponse(BaseModel):
    id: str
    hash: str


class VerifyRequest(BaseModel):
    id: str
    document: Optional[Union[Dict[str, Any], List[Dict[str, Any]]]] = None
    hash: Optional[str] = None


class VerifyResponse(BaseModel):
    id: str
    is_valid: bool
    blockchain_hash: Optional[str] = None
    calculated_hash: Optional[str] = None
    proof_result: bool
    message: str
