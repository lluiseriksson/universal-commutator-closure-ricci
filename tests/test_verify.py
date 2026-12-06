import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "verify"))
import verify_zero_float


def test_exact_zero_float_certificates():
    payload = verify_zero_float.main()
    assert payload["certificates"]["ast_audit"] == "ZERO_FLOAT_AST_CLEAN"
    cert_path = ROOT / "verify" / "c15_exact_certificate.json"
    disk = json.loads(cert_path.read_text(encoding="utf-8"))
    assert disk["master_sha256"] == payload["master_sha256"]
    assert disk["arr_id"] == "ARR-2026-66QFBXGVM58MPV18"
