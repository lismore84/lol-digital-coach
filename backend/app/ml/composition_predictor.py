import numpy as np
from typing import List, Dict, Tuple, Optional
from itertools import product
from ..models.match import BPContext, Side, TeamComposition
from ..models.champion import Role
from .feature_engineering import FeatureEngineer


class CompositionPredictor:
    def __init__(self, data_generator):
        self.dg = data_generator
        self.fe = FeatureEngineer(data_generator)

    def predict_compositions(self, context: BPContext, top_k: int = 10) -> List[TeamComposition]:
        own_picks = context.blue_picks if context.side_to_predict == Side.BLUE else context.red_picks
        enemy_picks = context.red_picks if context.side_to_predict == Side.BLUE else context.blue_picks
        own_bans = context.blue_bans if context.side_to_predict == Side.BLUE else context.red_bans
        enemy_bans = context.red_bans if context.side_to_predict == Side.BLUE else context.blue_bans

        all_banned_picked = set(own_bans + enemy_bans + own_picks + enemy_picks)

        role_candidates: Dict[Role, List[str]] = {}
        for role in [Role.TOP, Role.JUNGLE, Role.MID, Role.ADC, Role.SUPPORT]:
            candidates = [c.id for c in self.dg.champions
                          if role in c.roles and c.id not in all_banned_picked]
            if not candidates:
                candidates = [c.id for c in self.dg.champions if role in c.roles]
            stats_sorted = sorted(candidates, key=lambda cid: self._champion_score(cid), reverse=True)
            role_candidates[role] = stats_sorted[:8]

        all_compositions = []
        for top, jg, mid, adc, sup in product(
            role_candidates[Role.TOP][:4],
            role_candidates[Role.JUNGLE][:4],
            role_candidates[Role.MID][:4],
            role_candidates[Role.ADC][:4],
            role_candidates[Role.SUPPORT][:4],
        ):
            comp = [top, jg, mid, adc, sup]
            if len(set(comp)) < 5:
                continue
            score = self._evaluate_composition(comp, enemy_picks)
            all_compositions.append((comp, score))

        all_compositions.sort(key=lambda x: x[1]["overall_score"], reverse=True)
        results = []
        for comp, scores in all_compositions[:top_k]:
            results.append(TeamComposition(
                top=comp[0],
                jungle=comp[1],
                mid=comp[2],
                adc=comp[3],
                support=comp[4],
                synergy_score=round(scores["synergy"], 4),
                damage_balance=round(scores["damage_balance"], 4),
                teamfight_score=round(scores["teamfight"], 4),
                overall_score=round(scores["overall_score"], 4),
                win_probability=round(self._win_probability(scores["overall_score"]), 4),
            ))
        return results

    def _champion_score(self, champion_id: str) -> float:
        stats = self.dg.get_champion_stats(champion_id)
        if not stats:
            return 0.3
        tier_mult = {"S": 1.2, "A": 1.0, "B": 0.8, "C": 0.5}
        return stats.win_rate * tier_mult.get(stats.tier, 0.8)

    def _evaluate_composition(self, comp: List[str], enemy_picks: List[str]) -> Dict[str, float]:
        synergy_score = self._calc_synergy(comp)
        damage_balance = self._calc_damage_balance(comp)
        teamfight_score = self._calc_teamfight(comp)
        counter_score = self._calc_counter_score(comp, enemy_picks)
        champion_quality = self._calc_champion_quality(comp)

        overall = (
            synergy_score * 0.30 +
            damage_balance * 0.15 +
            teamfight_score * 0.25 +
            counter_score * 0.15 +
            champion_quality * 0.15
        )
        return {
            "synergy": synergy_score,
            "damage_balance": damage_balance,
            "teamfight": teamfight_score,
            "overall_score": overall,
        }

    def _calc_synergy(self, comp: List[str]) -> float:
        total_synergy = 0.0
        count = 0
        for i, c1 in enumerate(comp):
            for j, c2 in enumerate(comp):
                if i < j:
                    syn = self.dg.get_synergy(c1, c2)
                    if syn:
                        total_synergy += syn.win_rate_together
                    else:
                        total_synergy += 0.5
                    count += 1
        return total_synergy / max(1, count)

    def _calc_damage_balance(self, comp: List[str]) -> float:
        ad_count = 0
        ap_count = 0
        mixed_count = 0
        for cid in comp:
            champ = next((c for c in self.dg.champions if c.id == cid), None)
            if champ:
                if champ.damage_type.value == "AD":
                    ad_count += 1
                elif champ.damage_type.value == "AP":
                    ap_count += 1
                else:
                    mixed_count += 1

        if ad_count >= 2 and ap_count >= 2:
            return 1.0
        elif ad_count >= 1 and ap_count >= 1:
            return 0.7
        else:
            return 0.3

    def _calc_teamfight(self, comp: List[str]) -> float:
        teamfight_champs = {
            "orianna", "malphite", "amumu", "jarvan", "leona",
            "nautilus", "rell", "rakan", "sejuani", "maokai",
            "gnar", "zac", "alistar", "braum", "ornn",
            "azir", "kennen", "rumble", "neeko", "seraphine",
            "wukong", "diana", "fiddlesticks", "lillia", "missfortune",
            "jhin", "varus", "ashe", "seraphine", "sona",
        }
        score = 0.0
        for cid in comp:
            if cid in teamfight_champs:
                score += 1.0
        return min(1.0, score / 3.0)

    def _calc_counter_score(self, comp: List[str], enemy_picks: List[str]) -> float:
        if not enemy_picks:
            return 0.5
        total_wr = 0.0
        count = 0
        for my_champ in comp:
            for enemy_champ in enemy_picks:
                mu = self.dg.get_matchup(my_champ, enemy_champ)
                if mu:
                    total_wr += mu.win_rate_against
                    count += 1
        return total_wr / max(1, count) if count > 0 else 0.5

    def _calc_champion_quality(self, comp: List[str]) -> float:
        total_score = 0.0
        for cid in comp:
            total_score += self._champion_score(cid)
        return total_score / 5.0

    def _win_probability(self, overall_score: float) -> float:
        return min(0.65, max(0.35, overall_score))
