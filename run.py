# run.py
import yaml
from pathlib import Path
from src.core.pipeline import PDFParsingPipeline
import time

def load_config():
    with open("config/settings.yaml", "r") as f:
        return yaml.safe_load(f)

def main():
    config = load_config()
    pipeline = PDFParsingPipeline(config)

    input_dir = Path(config["input_dir"])
    begin_time = time.time()
    for pdf_file in input_dir.glob("*.png"):
        print(f"🔍 Parsing: {pdf_file.name}")
        pipeline.run(str(pdf_file))

    end_time = time.time()
    cost_time = end_time - begin_time
    print(f"✅ ALL Done, Using time: {cost_time}")

if __name__ == "__main__":
    main()
