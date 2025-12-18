from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import List, Optional

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

import sacrebleu

# ai-forever/mGPT
# bigscience/bloom-560m

# -----------------------------
# 1) Pretrained model loading
# -----------------------------

@dataclass
class GenerationConfig:
    max_new_tokens: int = 60
    num_beams: int = 5
    no_repeat_ngram_size: int = 2
    temperature: float = 1.0
    do_sample: bool = False


class LLMRunner:
    def __init__(self, model_name: str = "distilgpt2") -> None:
        self.model_name = model_name
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name)

        # Some GPT2-style models don't have pad_token; set it safely
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.model.to(self.device)
        self.model.eval()

    @torch.inference_mode()
    def generate(self, prompt: str, cfg: GenerationConfig) -> str:
        inputs = self.tokenizer(prompt, return_tensors="pt", padding=True)
        input_ids = inputs["input_ids"].to(self.device)
        attention_mask = inputs["attention_mask"].to(self.device)

        outputs = self.model.generate(
            input_ids=input_ids,
            attention_mask=attention_mask,
            max_new_tokens=cfg.max_new_tokens,
            num_beams=cfg.num_beams,
            no_repeat_ngram_size=cfg.no_repeat_ngram_size,
            temperature=cfg.temperature,
            do_sample=cfg.do_sample,
            pad_token_id=self.tokenizer.eos_token_id,
        )

        text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        return text.strip()


# -----------------------------
# 2) BLEU evaluation
# -----------------------------

def bleu_score_single(hypothesis: str, reference: str) -> float:
    """
    sacrebleu.corpus_bleu expects:
      - hypotheses: List[str]
      - references: List[List[str]]  (list of reference sets)
    """
    score = sacrebleu.corpus_bleu([hypothesis], [[reference]])
    return float(score.score)


def evaluate_prompts(
    runner: LLMRunner,
    prompts: List[str],
    references: List[str],
    cfg: GenerationConfig,
) -> None:
    if len(prompts) != len(references):
        raise ValueError("prompts ба references ижил урттай байх ёстой.")

    outputs: List[str] = []
    scores: List[float] = []

    print("\n==============================")
    print("PROMPT EVALUATION (BLEU)")
    print("==============================\n")

    for i, prompt in enumerate(prompts):
        out = runner.generate(prompt, cfg)
        outputs.append(out)

        score = bleu_score_single(out, references[i])
        scores.append(score)

        print(f"[{i+1}] PROMPT:\n{prompt}\n")
        print(f"[{i+1}] OUTPUT:\n{out}\n")
        print(f"[{i+1}] REFERENCE:\n{references[i]}\n")
        print(f"[{i+1}] BLEU: {score:.2f}")
        print("-" * 40)

    avg = sum(scores) / max(1, len(scores))
    print(f"\nAverage BLEU: {avg:.2f}\n")

    print("BLEU тайлбар (ерөнхий):")
    print("  0.00–0.30  : Муухан таарч байгаа")
    print("  0.30–0.60  : Хангалттай таарч байгаа")
    print("  0.60–1.00+ : Маш сайн таарч байгаа (зарим тохиолдолд 100 хүртэлх шкал дээр)\n")


# -----------------------------
# 3) Simple interactive menu
# -----------------------------

def exercise_1_demo(runner: LLMRunner) -> None:
    print("\n==============================")
    print("ДАСГАЛ 1: Pretrained загвар ашиглах")
    print("==============================")
    print("Доорх prompt дээр загвар үргэлжлүүлж бичнэ.\n")

    default_prompt = "Монгол хэлний боловсруулалтын ирээдүй бол"
    prompt = input(f"Prompt оруул (Enter дарвал default ашиглана):\n> ").strip()
    if not prompt:
        prompt = default_prompt

    cfg = GenerationConfig(max_new_tokens=60, num_beams=5, no_repeat_ngram_size=2)
    out = runner.generate(prompt, cfg)
    print("\n--- OUTPUT ---")
    print(out)
    print("--------------\n")


def exercise_bleu_demo(runner: LLMRunner) -> None:
    print("\n==============================")
    print("ДАСГАЛ: Prompt сайжруулалт + BLEU харьцуулалт")
    print("==============================")
    print(
        "Зааврын дагуу prompt бүрийн output-ийг гаргаад\n"
        "хүний бичсэн reference-тай BLEU оноогоор харьцуулна.\n"
    )

    prompts = [
        "Монгол хэлний боловсруулалтын ирээдүй бол",
        "Та мэргэжлийн судлаач. Монгол хэлний боловсруулалтын ирээдүйг 2-3 өгүүлбэрээр тодорхой тайлбарла:",
    ]

    references = [
        "Монгол хэлний боловсруулалтын ирээдүй нь өгөгдөл, загвар, хэрэглээний экосистем сайжрахын хэрээр бодит бүтээгдэхүүнүүдэд өргөн ашиглагдах явдал юм.",
        "Монгол хэлний боловсруулалтын ирээдүй нь том хэлний загвар, чанартай корпус, үнэлгээний аргачлал дээр тулгуурлан боловсрол, бизнес, төрийн үйлчилгээний чанарыг сайжруулна.",
    ]

    cfg = GenerationConfig(max_new_tokens=80, num_beams=5, no_repeat_ngram_size=2)
    evaluate_prompts(runner, prompts, references, cfg)

    print("👉 prompts / references-ээ өөрийн хийсэн туршилтын өгүүлбэрээр солиод дахин ажиллуулаарай.\n")


def main() -> None:
    print("LLM Prompt Lab (named as lab8.py)\n")

    model_name = input("Model name (Enter=distilgpt2): ").strip() or "distilgpt2"
    print(f"\nLoading model: {model_name} ...")
    try:
        runner = LLMRunner(model_name=model_name)
    except Exception as e:
        print("\n❌ Загвар ачаалах үед алдаа гарлаа.")
        print("   Зөвлөмж: distilgpt2, gpt2 гэх мэт жижиг загвар ашиглаарай.")
        print(f"   Алдаа: {e}")
        sys.exit(1)

    while True:
        print("--------- MENU ---------")
        print("1) Дасгал 1: Pretrained загвар дээр текст үргэлжлүүлэх")
        print("2) Prompt-уудыг сайжруулаад BLEU харьцуулах")
        print("0) Exit")
        choice = input("> ").strip()

        if choice == "1":
            exercise_1_demo(runner)
        elif choice == "2":
            exercise_bleu_demo(runner)
        elif choice == "0":
            print("Bye!")
            return
        else:
            print("Буруу сонголт. 0,1,2-оос сонгоно уу.\n")


if __name__ == "__main__":
    main()
