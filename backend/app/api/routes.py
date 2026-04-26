from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from ..models.match import BPContext, BPPrediction, SlotPrediction, TeamComposition, Side, PickPhase
from ..models.champion import Champion, ChampionStats, Role
from ..services.data_generator import DataGenerator
from ..ml.champion_predictor import ChampionPredictor
from ..ml.composition_predictor import CompositionPredictor

router = APIRouter(prefix="/api/v1", tags=["bp"])

dg = DataGenerator()
champion_predictor = ChampionPredictor(dg)
composition_predictor = CompositionPredictor(dg)


@router.get("/champions", response_model=List[Champion])
async def get_all_champions():
    return dg.get_all_champions()


@router.get("/champions/role/{role}", response_model=List[Champion])
async def get_champions_by_role(role: Role):
    return dg.get_champions_by_role(role)


@router.get("/champions/{champion_id}/stats", response_model=ChampionStats)
async def get_champion_stats(champion_id: str):
    stats = dg.get_champion_stats(champion_id)
    if not stats:
        raise HTTPException(status_code=404, detail="Champion not found")
    return stats


@router.get("/stats", response_model=dict)
async def get_all_stats():
    return dg.get_all_stats()


@router.post("/predict/slot", response_model=SlotPrediction)
async def predict_slot(context: BPContext):
    predictions = champion_predictor.predict_slot(context)
    return SlotPrediction(
        phase=context.current_phase,
        side=context.side_to_predict,
        predictions=predictions,
    )


@router.post("/predict/composition", response_model=List[TeamComposition])
async def predict_composition(
    context: BPContext,
    top_k: int = Query(default=10, ge=1, le=20),
):
    return composition_predictor.predict_compositions(context, top_k=top_k)


@router.post("/predict/full-bp")
async def predict_full_bp(
    side: Side = Side.BLUE,
    blue_bans: List[str] = [],
    red_bans: List[str] = [],
    blue_picks: List[str] = [],
    red_picks: List[str] = [],
):
    bp_sequence = [
        ("blue", "ban", PickPhase.BAN1), ("red", "ban", PickPhase.BAN2),
        ("blue", "ban", PickPhase.BAN3), ("red", "ban", PickPhase.BAN4),
        ("blue", "ban", PickPhase.BAN5), ("red", "ban", PickPhase.BAN5),
        ("blue", "pick", PickPhase.PICK1),
        ("red", "pick", PickPhase.PICK2), ("red", "pick", PickPhase.PICK3),
        ("blue", "pick", PickPhase.PICK4), ("blue", "pick", PickPhase.PICK5),
        ("red", "pick", PickPhase.PICK5),
        ("blue", "ban", PickPhase.BAN4), ("red", "ban", PickPhase.BAN5),
        ("red", "pick", PickPhase.PICK5),
        ("blue", "pick", PickPhase.PICK5),
    ]

    steps = []
    all_blue_bans = list(blue_bans)
    all_red_bans = list(red_bans)
    all_blue_picks = list(blue_picks)
    all_red_picks = list(red_picks)

    for phase_side, phase_type, phase in bp_sequence:
        context = BPContext(
            current_phase=phase,
            blue_bans=list(all_blue_bans),
            red_bans=list(all_red_bans),
            blue_picks=list(all_blue_picks),
            red_picks=list(all_red_picks),
            side_to_predict=Side(phase_side),
        )
        predictions = champion_predictor.predict_slot(context)
        top_prediction = predictions[0] if predictions else None

        if top_prediction:
            if phase_type == "ban":
                if phase_side == "blue":
                    all_blue_bans.append(top_prediction.champion_id)
                else:
                    all_red_bans.append(top_prediction.champion_id)
            else:
                if phase_side == "blue":
                    all_blue_picks.append(top_prediction.champion_id)
                else:
                    all_red_picks.append(top_prediction.champion_id)

        steps.append({
            "phase": phase.value,
            "side": phase_side,
            "type": phase_type,
            "predictions": [p.model_dump() for p in predictions],
        })

    final_context = BPContext(
        current_phase=PickPhase.PICK5,
        blue_bans=list(all_blue_bans),
        red_bans=list(all_red_bans),
        blue_picks=list(all_blue_picks),
        red_picks=list(all_red_picks),
        side_to_predict=side,
    )
    compositions = composition_predictor.predict_compositions(final_context, top_k=5)

    return {
        "steps": steps,
        "final_blue_bans": all_blue_bans,
        "final_red_bans": all_red_bans,
        "final_blue_picks": all_blue_picks,
        "final_red_picks": all_red_picks,
        "recommended_compositions": [c.model_dump() for c in compositions],
    }
