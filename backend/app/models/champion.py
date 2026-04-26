from pydantic import BaseModel
from typing import List, Optional
from enum import Enum


class Role(str, Enum):
    TOP = "top"
    JUNGLE = "jungle"
    MID = "mid"
    ADC = "adc"
    SUPPORT = "support"


class DamageType(str, Enum):
    AD = "AD"
    AP = "AP"
    MIXED = "MIXED"


class Champion(BaseModel):
    id: str
    name: str
    title: str
    roles: List[Role]
    damage_type: DamageType
    difficulty: int
    image_url: Optional[str] = None


class ChampionStats(BaseModel):
    champion_id: str
    win_rate: float
    pick_rate: float
    ban_rate: float
    games_played: int
    tier: str


class ChampionMatchup(BaseModel):
    champion_id: str
    opponent_id: str
    win_rate_against: float
    games_count: int


class ChampionSynergy(BaseModel):
    champion_id: str
    ally_id: str
    win_rate_together: float
    games_count: int
