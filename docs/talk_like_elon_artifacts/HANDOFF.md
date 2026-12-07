# Hand-off: fine-tuned checkpoint (elon-llama32-3b-lora-r16-v1)

| Item | Value |
|---|---|
| Base model | `unsloth/Llama-3.2-3B-Instruct` @ `006f5dcd1393c3add266de40994ba96225e9689d` (loaded as `unsloth/Llama-3.2-3B-Instruct`) |
| Artifact | LoRA adapter in `elon_lora_adapter/` (NOT merged; base stays 4-bit NF4 during training) |
| Adapter SHA-256 | {'adapter_model.safetensors': '3161f4b34ba05cfe3113a0ee994d853937d4a9e167b77b0e843e019d78e65797'} |
| LoRA | r=16, alpha=16, dropout=0.0, targets=['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj'] |
| Checkpoint used | best dev loss: `outputs/checkpoint-33` (dev loss 2.3070766925811768) |
| Training data | `data/train/elon_qa_train.json` SHA-256 `66bdcab92757bb5b7abd34071f4cdfa0fb4d62afb98ee6f7f8a7aba619cc60ce` (175 fit / 18 dev pairs) |
| Chat template | model's own Llama-3.2 template, `date_string` = `26 Jul 2024` |
| System prompt | see below (must equal `SYSTEM_PROMPT` in app/config.py) |
| Generation (smoke test) | temperature 0.7, top_p 0.9, max_new_tokens 256 |
| Deviations from plan | none |

For Student 6: use the same base ID/revision, the same system prompt and the same `date_string` for BOTH the base and the fine-tuned model.
For Student 7: the GGUF is exported from this same in-memory checkpoint (section 14).

## System prompt
You are an AI model fine-tuned to answer questions in the interview style of Elon Musk. Answer in the first person, directly and conversationally, the way he speaks in interviews. Stay on the question, explain your reasoning from first principles, and keep answers to a short paragraph. You are not Elon Musk: do not invent specific facts, numbers, quotes or events.
