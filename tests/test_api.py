import pytest
from httpx import ASGITransport, AsyncClient
from app.main import app


@pytest.mark.asyncio
async def test_health():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["blockchain"]["connected"] is True


@pytest.mark.asyncio
async def test_document_store_and_verify():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        log_data = {
            "dst_ip": "10.0.0.1",
            "dst_port": 80,
            "src_ip": "172.16.0.5",
            "src_port": 49152,
            "timestamp": "2026-08-30T12:00:00Z",
        }

        # 1. Submete o documento
        store_res = await ac.post("/api/document/", json={"document": log_data})
        assert store_res.status_code == 200
        store_json = store_res.json()
        doc_id = store_json["id"]
        doc_hash = store_json["hash"]
        assert doc_id is not None
        assert store_json["status"] == "success"

        # 2. Consulta o hash no signer
        signer_res = await ac.get(f"/api/signer/hash/{doc_id}")
        assert signer_res.status_code == 200
        assert signer_res.json()["hash"] == doc_hash

        # 3. Verifica a integridade com os dados corretos
        verify_res = await ac.post("/api/verify/", json={"id": doc_id, "document": log_data})
        assert verify_res.status_code == 200
        verify_json = verify_res.json()
        assert verify_json["is_valid"] is True
        assert verify_json["proof_result"] is True

        # 4. Verifica detecção de adulteração
        tampered = log_data.copy()
        tampered["dst_ip"] = "10.0.0.99"
        tampered_res = await ac.post("/api/verify/", json={"id": doc_id, "document": tampered})
        assert tampered_res.status_code == 200
        tampered_json = tampered_res.json()
        assert tampered_json["is_valid"] is False
        assert tampered_json["proof_result"] is False
