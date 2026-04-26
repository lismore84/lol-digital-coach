from pydantic import BaseModel
from typing import List, Optional
from enum import Enum
from datetime import datetime


class Side(str, Enum):
    BLUE = "blue"
    RED = "red"


class PickPhase(str, Enum):
    BAN1 = "ban1"
    BAN2 = "ban2"
    BAN3 = "ban3"
    PICK1 = "pick1"
    PICK2 = "pick2"
    PICK3 = "pick3"
    BAN4 = "ban4"
    BAN5 = "ban5"
    PICK4 = "pick4"
    PICK5 = "pick5"


class BPMatchData(BaseModel):
    match_id: str
    patch: str
    blue_team_bans: List[str]
    red_team_bans: List[str]
    blue_team_picks: List[str]
    red_team_picks: List[str]
    winner: Side
    timestamp: datetime


class BPContext(BaseModel):
    current_phase: PickPhase
    blue_bans: List[str] = []
    red_bans: List[str] = []
    blue_picks: List[str] = []
    red_picks: List[str] = []
    side_to_predict: Side
    target_patch: Optional[str] = None


class BPPrediction(BaseModel):
    champion_id: str
    champion_name: str
    probability: float
    role: str
    damage_type: str
    reasons: List[str] = []


class SlotPrediction(BaseModel):
    phase: PickPhase
    side: Side
    predictions: List[BPPrediction]


class TeamComposition(BaseModel):
    top: str
    jungle: str
    mid: str
    adc: str
    support: str
    synergy_score: float
    damage_balance: float
    teamfight_score: float
    overall_score: float
    win_probability: float
