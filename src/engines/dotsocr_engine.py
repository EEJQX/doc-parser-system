# src/engines/mineru_engine.py （使用 subprocess 方式）
import subprocess
import json
from pathlib import Path
import os

import torch
from transformers import AutoModelForCausalLM, AutoProcessor, AutoTokenizer
from qwen_vl_utils import process_vision_info
from ..utils  import dict_promptmode_to_prompt

class DotsOCREngine:
    def __init__(self, device: str = "0", model_path: str = "/home/NAS/XJQ/LLM-OCR/pdf-parser-system/dots.ocr/weights/DotsOCR"):
        self.device = device
        os.environ["CUDA_VISIBLE_DEVICES"] = self.device
        self.model = AutoModelForCausalLM.from_pretrained(
                    model_path,
                    attn_implementation="flash_attention_2",
                    torch_dtype=torch.bfloat16,
                    device_map="auto",
                    trust_remote_code=True
                )
        self.processor = AutoProcessor.from_pretrained(model_path,  trust_remote_code=True)

    def parse(self, pdf_path: str, output_dir: str) -> dict:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        try:
            for prompt_mode, prompt in dict_promptmode_to_prompt.items():
                print(f"prompt: {prompt}")
                result = self.inference(pdf_path, prompt, self.model, self.processor)
                print(result)

            print("DotsOCR successed---", pdf_path)
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"DotsOCR failed: {e.stderr}")
        
    def inference(self, image_path, prompt, model, processor):
        # image_path = "demo/demo_image1.jpg"
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "image": image_path
                    },
                    {"type": "text", "text": prompt}
                ]
            }
        ]


        # Preparation for inference
        text = processor.apply_chat_template(
            messages, 
            tokenize=False, 
            add_generation_prompt=True
        )
        image_inputs, video_inputs = process_vision_info(messages)
        inputs = processor(
            text=[text],
            images=image_inputs,
            videos=video_inputs,
            padding=True,
            return_tensors="pt",
        )

        inputs = inputs.to("cuda")

        # Inference: Generation of the output
        generated_ids = model.generate(**inputs, max_new_tokens=24000)
        generated_ids_trimmed = [
            out_ids[len(in_ids) :] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        output_text = processor.batch_decode(
            generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
        )
        
        return output_text