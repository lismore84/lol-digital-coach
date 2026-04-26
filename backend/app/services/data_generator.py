import json
import random
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
from ..models.champion import Champion, ChampionStats, ChampionMatchup, ChampionSynergy, Role

np.random.seed(42)
random.seed(42)


class DataGenerator:
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            data_dir = Path(__file__).parent.parent.parent / "data"
        self.data_dir = Path(data_dir)
        self.champions = self._load_champions()
        self.champion_stats: Dict[str, ChampionStats] = {}
        self.matchups: Dict[str, Dict[str, ChampionMatchup]] = {}
        self.synergies: Dict[str, Dict[str, ChampionSynergy]] = {}
        self.match_history: List[Dict] = []
        self._generate_all_data()

    def _load_champions(self) -> List[Champion]:
        with open(self.data_dir / "champions.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        return [Champion(**c) for c in data["champions"]]

    def _generate_champion_stats(self):
        tiers = ["S", "S", "A", "A", "A", "B", "B", "B", "C", "C"]
        for champ in self.champions:
            base_wr = random.uniform(0.46, 0.54)
            pick_rate = random.uniform(0.01, 0.15)
            ban_rate = random.uniform(0.005, 0.12)
            games = random.randint(10000, 200000)
            tier = random.choice(tiers)
            self.champion_stats[champ.id] = ChampionStats(
                champion_id=champ.id,
                win_rate=round(base_wr, 4),
                pick_rate=round(pick_rate, 4),
                ban_rate=round(ban_rate, 4),
                games_played=games,
                tier=tier,
            )

    def _generate_matchups(self):
        for champ_a in self.champions:
            self.matchups[champ_a.id] = {}
            for champ_b in self.champions:
                if champ_a.id == champ_b.id:
                    continue
                base = 0.5
                if champ_a.roles[0] == champ_b.roles[0]:
                    base += random.uniform(-0.05, 0.05)
                wr = base + random.uniform(-0.08, 0.08)
                wr = max(0.35, min(0.65, wr))
                games = random.randint(500, 5000)
                self.matchups[champ_a.id][champ_b.id] = ChampionMatchup(
                    champion_id=champ_a.id,
                    opponent_id=champ_b.id,
                    win_rate_against=round(wr, 4),
                    games_count=games,
                )

    def _generate_synergies(self):
        role_synergy_bonus = {
            ("adc", "support"): 0.03,
            ("support", "adc"): 0.03,
            ("jungle", "mid"): 0.02,
            ("mid", "jungle"): 0.02,
        }
        for champ_a in self.champions:
            self.synergies[champ_a.id] = {}
            for champ_b in self.champions:
                if champ_a.id == champ_b.id:
                    continue
                base = 0.5
                for ra in champ_a.roles:
                    for rb in champ_b.roles:
                        bonus = role_synergy_bonus.get((ra, rb), 0.0)
                        base += bonus
                wr = base + random.uniform(-0.05, 0.05)
                wr = max(0.38, min(0.62, wr))
                games = random.randint(300, 3000)
                self.synergies[champ_a.id][champ_b.id] = ChampionSynergy(
                    champion_id=champ_a.id,
                    ally_id=champ_b.id,
                    win_rate_together=round(wr, 4),
                    games_count=games,
                )

    def _generate_match_history(self, num_matches: int = 5000):
        roles = [Role.TOP, Role.JUNGLE, Role.MID, Role.ADC, Role.SUPPORT]
        role_champions: Dict[Role, List[str]] = {}
        for role in roles:
            role_champions[role] = [
                c.id for c in self.champions if role in c.roles
            ]

        patches = ["14.1", "14.2", "14.3", "14.4", "14.5", "14.6"]
        ban_phases = ["ban1", "ban2", "ban3", "ban4", "ban5"]
        pick_phases = ["pick1", "pick2", "pick3", "pick4", "pick5"]

        for i in range(num_matches):
            patch = random.choice(patches)
            all_picked = set()

            def pick_from(role_pool: List[str], exclude: set) -> str:
                available = [c for c in role_pool if c not in exclude]
                return random.choice(available) if available else random.choice(role_pool)

            blue_bans = []
            red_bans = []
            for _ in range(5):
                available = [c.id for c in self.champions if c.id not in all_picked
                             and c.id not in blue_bans and c.id not in red_bans]
                if available:
                    blue_bans.append(random.choice(available))
                available = [c.id for c in self.champions if c.id not in all_picked
                             and c.id not in blue_bans and c.id not in red_bans]
                if available:
                    red_bans.append(random.choice(available))

            blue_picks = []
            red_picks = []
            for _ in range(5):
                role = roles[_]
                blue_pick = pick_from(role_champions[role], all_picked)
                all_picked.add(blue_pick)
                blue_picks.append(blue_pick)

                red_pick = pick_from(role_champions[role], all_picked)
                all_picked.add(red_pick)
                red_picks.append(red_pick)

            winner = random.choice(["blue", "red"])
            self.match_history.append({
                "match_id": f"match_{i:05d}",
                "patch": patch,
                "blue_team_bans": blue_bans,
                "red_team_bans": red_bans,
                "blue_team_picks": blue_picks,
                "red_team_picks": red_picks,
                "winner": winner,
            })

    def _generate_all_data(self):
        self._generate_champion_stats()
        self._generate_matchups()
        self._generate_synergies()
        self._generate_match_history()

    def get_champions_by_role(self, role: Role) -> List[Champion]:
        return [c for c in self.champions if role in c.roles]

    def get_all_champions(self) -> List[Champion]:
        return self.champions

    def get_champion_stats(self, champion_id: str) -> ChampionStats:
        return self.champion_stats.get(champion_id)

    def get_all_stats(self) -> Dict[str, ChampionStats]:
        return self.champion_stats

    def get_matchup(self, champion_id: str, opponent_id: str) -> ChampionMatchup:
        return self.matchups.get(champion_id, {}).get(opponent_id)

    def get_synergy(self, champion_id: str, ally_id: str) -> ChampionSynergy:
        return self.synergies.get(champion_id, {}).get(ally_id)

    def get_match_history(self, patch: str = None, limit: int = 100) -> List[Dict]:
        matches = self.match_history
        if patch:
            matches = [m for m in matches if m["patch"] == patch]
        return matches[-limit:]
