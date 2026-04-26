import numpy as np
from typing import List, Dict, Tuple, Optional
from ..models.match import BPContext, BPContext, Side
from ..models.champion import Role


class FeatureEngineer:
    def __init__(self, data_generator):
        self.dg = data_generator
        self.champion_to_idx: Dict[str, int] = {}
        self.idx_to_champion: Dict[int, str] = {}
        self._build_mappings()

    def _build_mappings(self):
        for i, champ in enumerate(self.dg.champions):
            self.champion_to_idx[champ.id] = i
            self.idx_to_champion[i] = champ.id

    def extract_features_for_slot(self, context: BPContext, champion_id: str) -> np.ndarray:
        features = []
        champ_stats = self.dg.get_champion_stats(champion_id)
        champ = next((c for c in self.dg.champions if c.id == champion_id), None)

        if champ_stats:
            features.extend([
                champ_stats.win_rate,
                champ_stats.pick_rate,
                champ_stats.ban_rate,
                champ_stats.games_played / 200000.0,
            ])
        else:
            features.extend([0.5, 0.05, 0.03, 0.1])

        own_picks = context.blue_picks if context.side_to_predict == Side.BLUE else context.red_picks
        enemy_picks = context.red_picks if context.side_to_predict == Side.BLUE else context.blue_picks
        own_bans = context.blue_bans if context.side_to_predict == Side.BLUE else context.red_bans
        enemy_bans = context.red_bans if context.side_to_predict == Side.BLUE else context.blue_bans

        synergy_sum = 0.0
        synergy_count = 0
        for ally_id in own_picks:
            if ally_id and ally_id != champion_id:
                synergy = self.dg.get_synergy(champion_id, ally_id)
                if synergy:
                    synergy_sum += synergy.win_rate_together
                    synergy_count += 1
        features.append(synergy_sum / max(1, synergy_count))

        counter_sum = 0.0
        counter_count = 0
        for enemy_id in enemy_picks:
            if enemy_id:
                matchup = self.dg.get_matchup(champion_id, enemy_id)
                if matchup:
                    counter_sum += matchup.win_rate_against
                    counter_count += 1
        features.append(counter_sum / max(1, counter_count))

        banned_by_enemy = 1.0 if champion_id in enemy_bans else 0.0
        banned_by_own = 1.0 if champion_id in own_bans else 0.0
        features.append(banned_by_enemy)
        features.append(banned_by_own)

        already_picked = 1.0 if champion_id in own_picks else 0.0
        already_picked_enemy = 1.0 if champion_id in enemy_picks else 0.0
        features.append(already_picked)
        features.append(already_picked_enemy)

        role_priorities = {r: 0.0 for r in [Role.TOP, Role.JUNGLE, Role.MID, Role.ADC, Role.SUPPORT]}
        if champ:
            for r in champ.roles:
                role_priorities[r] = 1.0
        features.extend(role_priorities.values())

        missing_roles = self._get_missing_roles(own_picks)
        if champ:
            role_match = any(r in missing_roles for r in champ.roles)
            features.append(1.0 if role_match else 0.0)
        else:
            features.append(0.0)

        tier_score = {"S": 1.0, "A": 0.75, "B": 0.5, "C": 0.25}
        features.append(tier_score.get(champ_stats.tier if champ_stats else "C", 0.25))

        return np.array(features, dtype=np.float32)

    def _get_missing_roles(self, picked_ids: List[str]) -> List[Role]:
        assigned_roles = set()
        for pid in picked_ids:
            champ = next((c for c in self.dg.champions if c.id == pid), None)
            if champ:
                for r in champ.roles:
                    assigned_roles.add(r)
        return [r for r in [Role.TOP, Role.JUNGLE, Role.MID, Role.ADC, Role.SUPPORT]
                if r not in assigned_roles]

    def get_available_champions(self, context: BPContext) -> List[str]:
        all_picked_banned = set(context.blue_bans + context.red_bans +
                                context.blue_picks + context.red_picks)
        return [c.id for c in self.dg.champions if c.id not in all_picked_banned]
