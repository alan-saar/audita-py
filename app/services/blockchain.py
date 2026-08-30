import json
import logging
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
from eth_account import Account
from eth_account.signers.local import LocalAccount
from web3 import Web3
from app.config import settings

logger = logging.getLogger(__name__)

# Caminho para o artefato compilado do contrato
CONTRACTS_PATH = Path(__file__).resolve().parent.parent.parent / "contracts" / "Auditability.json"


class BlockchainService:
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(settings.ETHEREUM_URL))
        self.account: LocalAccount = Account.from_key(settings.ETHEREUM_PRIVATE_KEY)
        self.abi, self.bytecode = self._load_contract_artifact()
        self.contract_address = settings.CONTRACT_ADDRESS.strip()
        self.contract = None

        if self.contract_address:
            self.contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(self.contract_address),
                abi=self.abi,
            )

    def _load_contract_artifact(self) -> Tuple[list, str]:
        with open(CONTRACTS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data["abi"], data["bytecode"]

    def is_connected(self) -> bool:
        return self.w3.is_connected()

    def get_block_number(self) -> int:
        return self.w3.eth.block_number

    def deploy_contract(self) -> str:
        """Faz o deploy do contrato Auditability na rede Besu."""
        if not self.is_connected():
            raise ConnectionError(f"Não foi possível conectar ao nó Besu em {settings.ETHEREUM_URL}")

        factory = self.w3.eth.contract(abi=self.abi, bytecode=self.bytecode)
        nonce = self.w3.eth.get_transaction_count(self.account.address, "pending")

        tx = factory.constructor().build_transaction(
            {
                "from": self.account.address,
                "nonce": nonce,
                "gas": 3000000,
                "gasPrice": 0,
            }
        )

        signed_tx = self.account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)

        self.contract_address = receipt.contractAddress
        self.contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(self.contract_address),
            abi=self.abi,
        )
        logger.info(f"Contrato Auditability implantado em: {self.contract_address}")
        return self.contract_address

    def ensure_contract(self) -> str:
        """Garante que há um contrato implantado. Se não houver, faz o deploy."""
        if not self.contract:
            return self.deploy_contract()
        return self.contract_address

    def store(self, id_str: str, digest_bytes: bytes) -> Dict[str, Any]:
        """Chama a função store(string index, bytes32 hash) do contrato."""
        self.ensure_contract()

        if len(digest_bytes) != 32:
            raise ValueError(f"O digest deve ter exatamente 32 bytes. Recebido: {len(digest_bytes)}")

        nonce = self.w3.eth.get_transaction_count(self.account.address, "pending")

        tx = self.contract.functions.store(id_str, digest_bytes).build_transaction(
            {
                "from": self.account.address,
                "nonce": nonce,
                "gas": 200000,
                "gasPrice": 0,
            }
        )

        signed_tx = self.account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash)

        return {
            "tx_hash": tx_hash.hex(),
            "block_number": receipt.blockNumber,
            "contract_address": self.contract_address,
            "status": "success" if receipt.status == 1 else "failed",
        }

    def exists(self, id_str: str) -> bool:
        """Verifica se um ID já foi registrado na blockchain."""
        self.ensure_contract()
        return self.contract.functions.exists(id_str).call()

    def get_hash(self, id_str: str) -> Optional[str]:
        """Consulta o hash armazenado para o ID informado."""
        self.ensure_contract()
        if not self.exists(id_str):
            return None
        hash_bytes = self.contract.functions.hash(id_str).call()
        return hash_bytes.hex()

    def proof(self, id_str: str, digest_bytes: bytes) -> bool:
        """Invoca a função proof(index, hash) do contrato inteligente."""
        self.ensure_contract()
        if not self.exists(id_str):
            return False
        return self.contract.functions.proof(id_str, digest_bytes).call()


# Singleton do serviço
blockchain_service = BlockchainService()
