import numpy as np
from typing import List, Dict, Tuple, Optional
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from ..models.match import BPContext, BPPrediction, Side, PickPhase
from ..models.champion import Role
from .feature_engineering import FeatureEngineer


class ChampionPredictor:
    def __init__(self, data_generator):
        self.dg = data_generator
        self.fe = FeatureEngineer(data_generator)
        self.models: Dict[str, RandomForestClassifier] = {}
        self.scalers: Dict[str, StandardScaler] = {}
        self._train_models()

    def _get_phase_role(self, phase: PickPhase, side: Side, pick_index: int) -> Optional[Role]:
        role_order = [Role.TOP, Role.JUNGLE, Role.MID, Role.ADC, Role.SUPPORT]

        ban_phases = [PickPhase.BAN1, PickPhase.BAN2, PickPhase.BAN3,
                      PickPhase.BAN4, PickPhase.BAN5]
        if phase in ban_phases:
            return None

        pick_phases = [PickPhase.PICK1, PickPhase.PICK2, PickPhase.PICK3,
                       PickPhase.PICK4, PickPhase.PICK5]
        if phase in pick_phases:
            idx = pick_phases.index(phase)
            if side == Side.RED and phase in [PickPhase.PICK4, PickPhase.PICK5]:
                pass
            return role_order[idx] if idx < len(role_order) else None

        return None

    def _train_models(self):
        phases = [PickPhase.BAN1, PickPhase.BAN2, PickPhase.BAN3,
                  PickPhase.BAN4, PickPhase.BAN5,
                  PickPhase.PICK1, PickPhase.PICK2, PickPhase.PICK3,
                  PickPhase.PICK4, PickPhase.PICK5]

        for phase in phases:
            X, y = self._build_training_data(phase)
            if len(X) > 0:
                scaler = StandardScaler()
                X_scaled = scaler.fit_transform(X)
                model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
                model.fit(X_scaled, y)
                self.models[phase.value] = model
                self.scalers[phase.value] = scaler

    def _build_training_data(self, phase: PickPhase) -> Tuple[np.ndarray, np.ndarray]:
        X_list = []
        y_list = []

        for match in self.dg.match_history:
            for side in [Side.BLUE, Side.RED]:
                context = self._build_context_from_match(match, side, phase)
                if context is None:
                    continue

                target_champion = self._get_target_champion(match, side, phase)
                if target_champion is None:
                    continue

                available = self.fe.get_available_champions(context)
                if target_champion in available:
                    features = self.fe.extract_features_for_slot(context, target_champion)
                    X_list.append(features)
                    y_list.append(target_champion)

        if not X_list:
            return np.array([]), np.array([])

        champion_idx = {champ.id: i for i, champ in enumerate(self.dg.champions)}
        y_encoded = np.array([champion_idx.get(y, 0) for y in y_list])

        return np.array(X_list), y_encoded

    def _build_context_from_match(self, match: Dict, side: Side, target_phase: PickPhase) -> Optional[BPContext]:
        phase_order = [
            PickPhase.BAN1, PickPhase.BAN2, PickPhase.BAN3,
            PickPhase.PICK1, PickPhase.PICK2, PickPhase.PICK3,
            PickPhase.BAN4, PickPhase.BAN5,
            PickPhase.PICK4, PickPhase.PICK5,
        ]

        blue_bans = list(match["blue_team_bans"])
        red_bans = list(match["red_team_bans"])
        blue_picks = list(match["blue_team_picks"])
        red_picks = list(match["red_team_picks"])

        current_blue_bans = []
        current_red_bans = []
        current_blue_picks = []
        current_red_picks = []
        remaining_picks = {"blue": list(blue_picks), "red": list(red_picks)}
        remaining_bans = {"blue": list(blue_bans), "red": list(red_bans)}

        bp_sequence = [
            ("blue", "ban"), ("red", "ban"), ("blue", "ban"), ("red", "ban"),
            ("blue", "ban"), ("red", "ban"),
            ("blue", "pick"), ("red", "pick"), ("red", "pick"), ("blue", "pick"),
            ("blue", "ban"), ("red", "ban"),
            ("red", "pick"), ("blue", "pick"),
            ("blue", "ban"), ("red", "ban"),
            ("red", "pick"), ("blue", "pick"),
        ]

        for s, t in bp_sequence:
            if len(phase_order) == 0 or phase_order[0] == target_phase:
                break
            if phase_order[0] == target_phase:
                break
            phase_order.pop(0)

            if t == "ban":
                if s == "blue" and remaining_bans["blue"]:
                    b = remaining_bans["blue"].pop(0)
                    current_blue_bans.append(b)
                elif s == "red" and remaining_bans["red"]:
                    b = remaining_bans["red"].pop(0)
                    current_red_bans.append(b)
            else:
                if s == "blue" and remaining_picks["blue"]:
                    p = remaining_picks["blue"].pop(0)
                    current_blue_picks.append(p)
                elif s == "red" and remaining_picks["red"]:
                    p = remaining_picks["red"].pop(0)
                    current_red_picks.append(p)

        return BPContext(
            current_phase=target_phase,
            blue_bans=current_blue_bans[-5:] if len(current_blue_bans) > 5 else current_blue_bans,
            red_bans=current_red_bans[-5:] if len(current_red_bans) > 5 else current_red_bans,
            blue_picks=current_blue_picks[-5:] if len(current_blue_picks) > 5 else current_blue_picks,
            red_picks=current_red_picks[-5:] if len(current_red_picks) > 5 else current_red_picks,
            side_to_predict=side,
        )

    def _get_target_champion(self, match: Dict, side: Side, phase: PickPhase) -> Optional[str]:
        ban_phases = [PickPhase.BAN1, PickPhase.BAN2, PickPhase.BAN3,
                      PickPhase.BAN4, PickPhase.BAN5]
        pick_phases = [PickPhase.PICK1, PickPhase.PICK2, PickPhase.PICK3,
                       PickPhase.PICK4, PickPhase.PICK5]

        if phase in ban_phases:
            bans = match["blue_team_bans"] if side == Side.BLUE else match["red_team_bans"]
            idx = ban_phases.index(phase)
            return bans[idx] if idx < len(bans) else None
        elif phase in pick_phases:
            picks = match["blue_team_picks"] if side == Side.BLUE else match["red_team_picks"]
            idx = pick_phases.index(phase)
            return picks[idx] if idx < len(picks) else None
        return None

    def predict_slot(self, context: BPContext) -> List[BPPrediction]:
        phase_key = context.current_phase.value
        if phase_key not in self.models:
            return self._fallback_predict(context)

        model = self.models[phase_key]
        scaler = self.scalers[phase_key]

        available = self.fe.get_available_champions(context)
        if not available:
            return []

        predictions = []
        for champ_id in available:
            features = self.fe.extract_features_for_slot(context, champ_id)
            features_scaled = scaler.transform(features.reshape(1, -1))
            proba = model.predict_proba(features_scaled)[0]

            champ_idx = self.fe.champion_to_idx.get(champ_id, 0)
            model_classes = model.classes_

            if champ_id in model_classes:
                idx_in_model = list(model_classes).index(champ_id)
                prob = proba[idx_in_model]
            else:
                prob = self._estimate_probability(champ_id, context)

            if prob > 0.01:
                champ = next((c for c in self.dg.champions if c.id == champ_id), None)
                stats = self.dg.get_champion_stats(champ_id)
                reasons = self._generate_reasons(champ_id, context)
                predictions.append(BPPrediction(
                    champion_id=champ_id,
                    champion_name=champ.name if champ else champ_id,
                    probability=round(float(prob), 4),
                    role=champ.roles[0].value if champ else "unknown",
                    damage_type=champ.damage_type.value if champ else "unknown",
                    reasons=reasons,
                ))

        predictions.sort(key=lambda x: x.probability, reverse=True)
        return predictions[:10]

    def _fallback_predict(self, context: BPContext) -> List[BPPrediction]:
        available = self.fe.get_available_champions(context)
        predictions = []
        for champ_id in available:
            prob = self._estimate_probability(champ_id, context)
            if prob > 0.005:
                champ = next((c for c in self.dg.champions if c.id == champ_id), None)
                predictions.append(BPPrediction(
                    champion_id=champ_id,
                    champion_name=champ.name if champ else champ_id,
                    probability=round(float(prob), 4),
                    role=champ.roles[0].value if champ else "unknown",
                    damage_type=champ.damage_type.value if champ else "unknown",
                    reasons=self._generate_reasons(champ_id, context),
                ))
        predictions.sort(key=lambda x: x.probability, reverse=True)
        return predictions[:10]

    def _estimate_probability(self, champion_id: str, context: BPContext) -> float:
        stats = self.dg.get_champion_stats(champion_id)
        if not stats:
            return 0.0

        base_prob = stats.pick_rate if "ban" not in context.current_phase.value else stats.ban_rate

        own_picks = context.blue_picks if context.side_to_predict == Side.BLUE else context.red_picks
        enemy_picks = context.red_picks if context.side_to_predict == Side.BLUE else context.blue_picks
        own_bans = context.blue_bans if context.side_to_predict == Side.BLUE else context.red_bans

        synergy_bonus = 0.0
        for ally in own_picks:
            if ally:
                syn = self.dg.get_synergy(champion_id, ally)
                if syn and syn.win_rate_together > 0.52:
                    synergy_bonus += 0.02

        counter_penalty = 0.0
        for enemy in enemy_picks:
            if enemy:
                mu = self.dg.get_matchup(champion_id, enemy)
                if mu and mu.win_rate_against < 0.47:
                    counter_penalty -= 0.03

        if champion_id in own_bans:
            return 0.0

        tier_mult = {"S": 1.3, "A": 1.1, "B": 0.9, "C": 0.6}
        tier = stats.tier

        prob = base_prob * tier_mult.get(tier, 1.0) + synergy_bonus + counter_penalty
        return max(0.0, prob)

    def _generate_reasons(self, champion_id: str, context: BPContext) -> List[str]:
        reasons = []
        stats = self.dg.get_champion_stats(champion_id)
        if stats:
            reasons.append(f"胜率: {stats.win_rate*100:.1f}%")
            reasons.append(f"pick率: {stats.pick_rate*100:.1f}%")
            if stats.tier in ["S", "A"]:
                reasons.append(f"当前版本{stats.tier}级英雄")

        own_picks = context.blue_picks if context.side_to_predict == Side.BLUE else context.red_picks
        for ally in own_picks:
            if ally:
                syn = self.dg.get_synergy(champion_id, ally)
                if syn and syn.win_rate_together > 0.53:
                    ally_name = next((c.name for c in self.dg.champions if c.id == ally), ally)
                    reasons.append(f"与{ally_name}协同胜率{syn.win_rate_together*100:.1f}%")

        enemy_picks = context.red_picks if context.side_to_predict == Side.BLUE else context.blue_picks
        for enemy in enemy_picks:
            if enemy:
                mu = self.dg.get_matchup(champion_id, enemy)
                if mu and mu.win_rate_against > 0.53:
                    enemy_name = next((c.name for c in self.dg.champions if c.id == enemy), enemy)
                    reasons.append(f"克制{enemy_name}(对位胜率{mu.win_rate_against*100:.1f}%)")

        return reasons
