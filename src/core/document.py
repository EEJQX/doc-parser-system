# src/core/document.py
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class Block:
    type: str  # "text", "image", "table", "formula"
    content: str
    bbox: List[float]  # [x1, y1, x2, y2]
    page: int

@dataclass
class Document:
    filename: str
    blocks: List[Block] = field(default_factory=list)
    metadata: dict = field(default_factory=dict)