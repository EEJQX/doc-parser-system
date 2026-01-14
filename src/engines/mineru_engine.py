# src/engines/mineru_engine.py （使用 subprocess 方式）
import subprocess
import json
from pathlib import Path
import os

class MinerUEngine:
    def __init__(self, device: str = "0", method: str = "auto", backend: str = "hybrid-auto-engine", source: str = "local"):
        self.device = device
        self.method = method
        self.backend = backend
        self.source = source

    def parse(self, pdf_path: str, output_dir: str) -> dict:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        # 构建命令
        os.environ["CUDA_VISIBLE_DEVICES"] = self.device
        
        cmd = [
            "mineru",
            "-p", pdf_path,
            "-o", str(output_path),
            "-m", self.method,
            # "-lang", self.ocr_lang,
            "-b", self.backend,
            "--source", self.source
        ]

        try:
            subprocess.run(cmd, text=True, check=True)
            print("MinerU successed---", pdf_path)
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"MinerU failed: {e.stderr}")