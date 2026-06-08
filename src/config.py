"""src/config.py — Central configuration for Causal Matrix LLM"""
from dataclasses import dataclass, field

@dataclass
class Config:
    plant_id:    str = "PLANT_01"
    plant_name:  str = "My Plant"
    description: str = ""
    output_dir:  str = "./output"
    llm_model:   str = "mistral"
    skip_llm:    bool = False
    max_hops:    int  = 4
    min_corr:    float = 0.25
    min_samples: int  = 30
    alpha:       float = 0.05
    llm_batch_size: int = 10
    llm_temperature: float = 0.1

ROLE_MAP = {
    "independent": "IV", "dependent": "DV",
    "manipulated": "MV", "feedforward": "FF",
    "feed forward": "FF", "feed backward": "CV_FB",
    "dependent - limiting variable": "CV_LIM",
    "mv": "MV", "cv": "DV", "dv": "DV", "iv": "IV", "ff": "FF",
}

IV_ROLES = {"IV", "MV", "FF"}
DV_ROLES = {"CV", "DV", "CV_FB", "CV_LIM"}
