"""Exercise the same local provider as the GUI, using only a bundled synthetic example."""
import json
import sys
from pathlib import Path

app = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(app), str(app / "src")]
from config.settings import settings
from ai_core.providers.local_qwen import LocalQwenAnalyzer, training_compatible_payload
from ai_core.input import validate_ai_input
from ai_core.egress import validate_capture_egress
from knowledge_base.retriever import retrieve_knowledge

provider = LocalQwenAnalyzer.from_environment()
sample = json.loads((app / "examples/ai_handoff/synthetic_transition_input.json").read_text(encoding="utf-8"))
evidence = sample["evidence"]
assert evidence["provenance"] == "synthetic"
knowledge = retrieve_knowledge(evidence)
validate_ai_input(dict(evidence=evidence, knowledge=knowledge), require_context=True)
validate_capture_egress(evidence)
training_compatible_payload(evidence, knowledge)
print("Synthetic example OK", flush=True)
import torch
print("PyTorch", torch.__version__, torch.cuda.get_device_name() if torch.cuda.is_available() else "CPU", flush=True)
provider._load()
print("Loaded", provider.base_model, "and", provider.adapter, flush=True)
from peft import get_peft_model_state_dict
from safetensors.torch import load_file
model = provider._model
weights = get_peft_model_state_dict(model, save_embedding_layers=False)
stored = load_file(str(Path(provider.adapter) / "adapter_model.safetensors"))
if not weights or weights.keys() != stored.keys() or any(
        not torch.equal(tensor.cpu(), stored[key].to(tensor.dtype)) for key, tensor in weights.items()):
    raise RuntimeError("Trọng số LoRA trong mô hình không khớp tệp đã chọn.")
probe = provider._tokenizer("Describe the advertised configuration.", return_tensors="pt").to(model.device)
with torch.inference_mode():
    def predict():
        return model(**probe, logits_to_keep=1).logits.float()
    active = predict()
    with model.disable_adapter():
        base = predict()
    restored = predict()
    if torch.allclose(active, base) or not torch.allclose(active, restored):
        raise RuntimeError("Không xác nhận được tác dụng của LoRA.")
print("LoRA OK", len(weights), "tensors,", provider.adapter_layers, "layers,", provider.device_label, flush=True)
result = provider.analyze(evidence, knowledge)
print("Generated tokens:", provider.last_output_tokens)
print("Status:", result.get("analysis_status"), "JSON valid:", provider.last_json_valid, "Contract valid:", provider.last_contract_valid)
if result.get("analysis_status") != "completed" or not (provider.last_json_valid and provider.last_contract_valid):
    raise SystemExit("Mô hình chưa trả về kết quả hợp lệ.")
