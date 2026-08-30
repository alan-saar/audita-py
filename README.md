# Gravação e verificação de logs em blockchain (Besu local)

## Exemplos de Uso da API e Respostas

### 🟢 Cenário 1: Submeter e Gravar um Log na Blockchain
A API recebe o log, calcula o hash SHA-256 no mesmo padrão do Audita (`app/core/hasher.py`), assina a transação e chama a função `store(id, hash)` do contrato inteligente.

**Requisição (`POST http://localhost:8000/api/document/`):**
```bash
curl -X POST http://localhost:8000/api/document/ \
  -H "Content-Type: application/json" \
  -d '{
    "document": {
      "dst_ip": "192.168.1.100",
      "dst_port": 443,
      "src_ip": "10.0.0.15",
      "src_port": 52341,
      "timestamp": "2026-08-30T16:00:00Z"
    }
  }'
```

**Resposta:**
```json
{
  "id": "dcc858be-4d15-4caa-bb2c-7253dbe9db9b",
  "hash": "dfa8b84ab46ef953b3533d14e67a778492092f25dc570ae9097526a9d7226ec9",
  "tx_hash": "a170590673869d8204c99bc71ce96b11af8186d0f9adb1c73d9292eac6d006ff",
  "block_number": 984,
  "contract_address": "0x42699A7612A82f1d9C36148af9C77354759b210b",
  "status": "success"
}
```

---

### 🔍 Cenário 2: Consultar o Hash Registrado na Blockchain (Signer)
Lê diretamente o estado da blockchain chamando o método `hash(id)` do contrato sem custo de gas.

**Requisição (`GET http://localhost:8000/api/signer/hash/{id}`):**
```bash
curl http://localhost:8000/api/signer/hash/dcc858be-4d15-4caa-bb2c-7253dbe9db9b
```

**Resposta:**
```json
{
  "id": "dcc858be-4d15-4caa-bb2c-7253dbe9db9b",
  "hash": "dfa8b84ab46ef953b3533d14e67a778492092f25dc570ae9097526a9d7226ec9"
}
```

---

### 🛡️ Cenário 3: Validar a Integridade de um Log

#### A. Log Autêntico (Intacto)
**Requisição (`POST http://localhost:8000/api/verify/`):**
```bash
curl -X POST http://localhost:8000/api/verify/ \
  -H "Content-Type: application/json" \
  -d '{
    "id": "dcc858be-4d15-4caa-bb2c-7253dbe9db9b",
    "document": {
      "dst_ip": "192.168.1.100",
      "dst_port": 443,
      "src_ip": "10.0.0.15",
      "src_port": 52341,
      "timestamp": "2026-08-30T16:00:00Z"
    }
  }'
```

**Resposta:**
```json
{
  "id": "dcc858be-4d15-4caa-bb2c-7253dbe9db9b",
  "is_valid": true,
  "blockchain_hash": "dfa8b84ab46ef953b3533d14e67a778492092f25dc570ae9097526a9d7226ec9",
  "calculated_hash": "dfa8b84ab46ef953b3533d14e67a778492092f25dc570ae9097526a9d7226ec9",
  "proof_result": true,
  "message": "Log íntegro e autêntico! O hash confere com o registro imutável da blockchain."
}
```

#### B. Log Adulterado (Ex: Alguém alterou `dst_ip` para `192.168.1.200`)
**Requisição (`POST http://localhost:8000/api/verify/`):**
```bash
curl -X POST http://localhost:8000/api/verify/ \
  -H "Content-Type: application/json" \
  -d '{
    "id": "dcc858be-4d15-4caa-bb2c-7253dbe9db9b",
    "document": {
      "dst_ip": "192.168.1.200",
      "dst_port": 443,
      "src_ip": "10.0.0.15",
      "src_port": 52341,
      "timestamp": "2026-08-30T16:00:00Z"
    }
  }'
```

**Resposta:**
```json
{
  "id": "dcc858be-4d15-4caa-bb2c-7253dbe9db9b",
  "is_valid": false,
  "blockchain_hash": "dfa8b84ab46ef953b3533d14e67a778492092f25dc570ae9097526a9d7226ec9",
  "calculated_hash": "6340748bb39ed9c1d56f9e03a5c75c9d35571c47874b91db1330d7dfd3f0b209",
  "proof_result": false,
  "message": "Alerta de violação de integridade! Os dados não conferem com o registro da blockchain."
}
```
