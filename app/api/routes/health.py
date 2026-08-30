from fastapi import APIRouter
from web3 import Web3
from app.config import settings

router = APIRouter(tags=["Health"])


@router.get("/ping")
async def ping():
    return "pong"


@router.get("/health")
async def health():
    w3 = Web3(Web3.HTTPProvider(settings.ETHEREUM_URL))
    is_connected = w3.is_connected()
    block_number = None
    if is_connected:
        try:
            block_number = w3.eth.block_number
        except Exception:
            pass

    return {
        "status": "ok",
        "blockchain": {
            "connected": is_connected,
            "url": settings.ETHEREUM_URL,
            "block_number": block_number,
        },
    }
