# src/core/pipeline.py （修正版）
from pathlib import Path
from .document import Document
from ..engines.mineru_engine import MinerUEngine
from ..engines.dotsocr_engine import DotsOCREngine
import subprocess


class PDFParsingPipeline:
    def __init__(self, config: dict):
        self.config = config

        if config["method"] == "mineru":
            self.ocr_engine = MinerUEngine(
                device=config["mineru"].get("device", "0"),
                method=config["mineru"].get("method", "auto"),
                backend=config["mineru"].get("backend", "hybrid-auto-engine"),
                source=config["mineru"].get("source", "local")
            )
        elif config["method"] == "dots-ocr":
            self.ocr_engine = DotsOCREngine(
                device=config["dots-ocr"].get("device", "0"),
                model_path=config["dots-ocr"].get("model_path", "/home/NAS/XJQ/LLM-OCR/pdf-parser-system/dots.ocr/weights/DotsOCR")
            )
        else:
            raise ValueError(f"Unsupported method: {config['method']}")

    def run(self, pdf_path: str) -> dict:
        pdf_name = Path(pdf_path).stem
        output_dir = Path(self.config["output_dir"]) / pdf_name
        self.ocr_engine.parse(pdf_path, str(output_dir))
        
        # return meta