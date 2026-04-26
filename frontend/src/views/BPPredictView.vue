<template>
  <div class="bp-predict">
    <h2 class="page-title">BP预测系统</h2>
    <p class="page-subtitle">模拟比赛BP过程，预测对手的Ban/Pick选择，获取最优阵容推荐</p>

    <div class="bp-layout">
      <div class="bp-left">
        <MatchContext
          :side="side"
          :blueBans="blueBans"
          :redBans="redBans"
          :bluePicks="bluePicks"
          :redPicks="redPicks"
          :currentPhase="currentPhase"
          :champions="champions"
          @update:side="side = $event"
          @update:blueBans="blueBans = $event"
          @update:redBans="redBans = $event"
          @update:bluePicks="bluePicks = $event"
          @update:redPicks="redPicks = $event"
          @update:currentPhase="currentPhase = $event"
          @predict="runPrediction"
        />

        <div class="section">
          <h3 class="section-title">🔮 单英雄预测结果</h3>
          <div v-if="slotPrediction" class="slot-result">
            <div class="current-info">
              当前阶段：<span class="phase-tag">{{ currentPhaseLabel }}</span>
              预测方：<span class="side-tag" :class="side">{{ side === 'blue' ? '蓝方' : '红方' }}</span>
            </div>
            <div v-if="slotPrediction.predictions.length > 0" class="prediction-list">
              <div
                v-for="(pred, idx) in slotPrediction.predictions.slice(0, 8)"
                :key="pred.champion_id"
                class="prediction-item"
                :class="{ 'top-pick': idx === 0 }"
              >
                <div class="pred-rank">#{{ idx + 1 }}</div>
                <div class="pred-info">
                  <div class="pred-name">{{ pred.champion_name }}</div>
                  <div class="pred-detail">
                    <span class="role-badge">{{ roleLabel(pred.role) }}</span>
                    <span class="damage-badge" :class="pred.damage_type">{{ pred.damage_type }}</span>
                  </div>
                  <div v-if="pred.reasons.length" class="pred-reasons">
                    <span v-for="r in pred.reasons.slice(0, 2)" :key="r" class="reason">{{ r }}</span>
                  </div>
                </div>
                <div class="pred-prob">
                  <div class="prob-bar">
                    <div class="prob-fill" :style="{ width: (pred.probability * 100).toFixed(1) + '%' }"></div>
                  </div>
                  <span class="prob-text">{{ (pred.probability * 100).toFixed(1) }}%</span>
                </div>
              </div>
            </div>
            <div v-else class="empty-state">点击"预测当前"查看结果</div>
          </div>
          <div v-else class="empty-state">请配置BP上下文后点击"预测当前"</div>
        </div>
      </div>

      <div class="bp-right">
        <div class="section">
          <h3 class="section-title">🧩 阵容推荐（基于当前BP）</h3>
          <div v-if="compositions.length > 0" class="composition-list">
            <div
              v-for="(comp, idx) in compositions"
              :key="idx"
              class="composition-card"
              :class="{ 'top-comp': idx === 0 }"
            >
              <div class="comp-header">
                <span class="comp-rank">推荐 #{{ idx + 1 }}</span>
                <span class="comp-score">{{ (comp.overall_score * 100).toFixed(0) }}分</span>
              </div>
              <div class="comp-roles">
                <div class="comp-role" v-for="role in ['top', 'jungle', 'mid', 'adc', 'support']" :key="role">
                  <span class="role-label">{{ roleLabel(role) }}</span>
                  <span class="role-champ">{{ getChampionName(comp[role]) }}</span>
                </div>
              </div>
              <div class="comp-metrics">
                <div class="metric">
                  <span class="metric-label">协同</span>
                  <span class="metric-value">{{ (comp.synergy_score * 100).toFixed(0) }}%</span>
                </div>
                <div class="metric">
                  <span class="metric-label">伤害平衡</span>
                  <span class="metric-value">{{ (comp.damage_balance * 100).toFixed(0) }}%</span>
                </div>
                <div class="metric">
                  <span class="metric-label">团战</span>
                  <span class="metric-value">{{ (comp.teamfight_score * 100).toFixed(0) }}%</span>
                </div>
                <div class="metric">
                  <span class="metric-label">预估胜率</span>
                  <span class="metric-value gold">{{ (comp.win_probability * 100).toFixed(1) }}%</span>
                </div>
              </div>
            </div>
          </div>
          <div v-else class="empty-state">
            点击"预测阵容"查看推荐
          </div>
        </div>

        <div class="section">
          <h3 class="section-title">📊 完整BP模拟</h3>
          <button class="action-btn btn-outline" @click="runFullBP" :disabled="fullBPLoading">
            {{ fullBPLoading ? '模拟中...' : '运行完整BP模拟' }}
          </button>
          <div v-if="fullBPResult" class="full-bp-result">
            <div class="bp-sequence">
              <div v-for="(step, idx) in fullBPResult.steps" :key="idx" class="bp-step">
                <span class="step-phase">{{ step.phase }}</span>
                <span class="step-side" :class="step.side">{{ step.side === 'blue' ? '蓝' : '红' }}</span>
                <span class="step-type">{{ step.type === 'ban' ? 'BAN' : 'PICK' }}</span>
                <span class="step-champ">{{ step.predictions[0]?.champion_name || '---' }}</span>
              </div>
            </div>
            <div class="final-result">
              <div class="final-team blue">
                <h4>蓝方阵容</h4>
                <div class="final-picks" v-if="fullBPResult.final_blue_picks">
                  <span v-for="cid in fullBPResult.final_blue_picks" :key="cid" class="champ-tag blue-tag">{{ getChampionName(cid) }}</span>
                </div>
              </div>
              <div class="final-team red">
                <h4>红方阵容</h4>
                <div class="final-picks" v-if="fullBPResult.final_red_picks">
                  <span v-for="cid in fullBPResult.final_red_picks" :key="cid" class="champ-tag red-tag">{{ getChampionName(cid) }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getChampions, predictSlot, predictComposition, predictFullBP } from '../api/index.js'
import MatchContext from '../components/MatchContext.vue'

const champions = ref([])
const championMap = ref({})

const side = ref('blue')
const blueBans = ref([])
const redBans = ref([])
const bluePicks = ref([])
const redPicks = ref([])
const currentPhase = ref('ban1')

const slotPrediction = ref(null)
const compositions = ref([])
const fullBPResult = ref(null)
const fullBPLoading = ref(false)

const phaseLabels = {
  ban1: '第一轮Ban',
  ban2: '第二轮Ban',
  ban3: '第三轮Ban',
  ban4: '第四轮Ban',
  ban5: '第五轮Ban',
  pick1: '第一Pick',
  pick2: '第二Pick',
  pick3: '第三Pick',
  pick4: '第四Pick',
  pick5: '第五Pick',
}

const currentPhaseLabel = computed(() => phaseLabels[currentPhase.value] || currentPhase.value)

const roleLabels = {
  top: '上单',
  jungle: '打野',
  mid: '中单',
  adc: 'ADC',
  support: '辅助',
}

function roleLabel(role) {
  return roleLabels[role] || role
}

function getChampionName(id) {
  return championMap.value[id] || id
}

onMounted(async () => {
  try {
    const res = await getChampions()
    champions.value = res.data
    championMap.value = {}
    for (const c of res.data) {
      championMap.value[c.id] = c.name
    }
  } catch (e) {
    console.error('Failed to load champions:', e)
  }
})

async function runPrediction() {
  const context = {
    current_phase: currentPhase.value,
    blue_bans: blueBans.value,
    red_bans: redBans.value,
    blue_picks: bluePicks.value,
    red_picks: redPicks.value,
    side_to_predict: side.value,
  }
  try {
    const res = await predictSlot(context)
    slotPrediction.value = res.data

    const compRes = await predictComposition(context)
    compositions.value = compRes.data
  } catch (e) {
    console.error('Prediction failed:', e)
  }
}

async function runFullBP() {
  fullBPLoading.value = true
  try {
    const res = await predictFullBP({
      side: side.value,
      blue_bans: blueBans.value,
      red_bans: redBans.value,
      blue_picks: bluePicks.value,
      red_picks: redPicks.value,
    })
    fullBPResult.value = res.data
  } catch (e) {
    console.error('Full BP prediction failed:', e)
  } finally {
    fullBPLoading.value = false
  }
}
</script>

<style scoped>
.bp-predict {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.page-title {
  font-size: 28px;
  color: #f0d78c;
}

.page-subtitle {
  color: #889;
  font-size: 14px;
}

.bp-layout {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

@media (max-width: 1000px) {
  .bp-layout {
    grid-template-columns: 1fr;
  }
}

.bp-left,
.bp-right {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.section {
  background: rgba(20, 24, 50, 0.8);
  border: 1px solid rgba(200, 170, 100, 0.12);
  border-radius: 12px;
  padding: 24px;
}

.section-title {
  font-size: 18px;
  color: #f0d78c;
  margin-bottom: 16px;
}

.slot-result .current-info {
  font-size: 14px;
  color: #889;
  margin-bottom: 16px;
}

.phase-tag,
.side-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 4px;
  font-size: 13px;
}

.phase-tag {
  background: rgba(200, 170, 100, 0.15);
  color: #c8aa64;
}

.side-tag.blue {
  background: rgba(70, 130, 220, 0.2);
  color: #6af;
}

.side-tag.red {
  background: rgba(220, 70, 70, 0.2);
  color: #f66;
}

.prediction-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.prediction-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 14px;
  background: rgba(30, 34, 60, 0.6);
  border-radius: 8px;
  border: 1px solid transparent;
  transition: all 0.2s;
}

.prediction-item:hover {
  border-color: rgba(200, 170, 100, 0.2);
}

.prediction-item.top-pick {
  background: rgba(200, 170, 100, 0.08);
  border-color: rgba(200, 170, 100, 0.3);
}

.pred-rank {
  font-size: 14px;
  font-weight: bold;
  color: #c8aa64;
  width: 28px;
}

.top-pick .pred-rank {
  color: #f0d78c;
  font-size: 16px;
}

.pred-info {
  flex: 1;
  min-width: 0;
}

.pred-name {
  font-size: 15px;
  font-weight: bold;
  color: #e0e0e0;
  margin-bottom: 4px;
}

.pred-detail {
  display: flex;
  gap: 6px;
  margin-bottom: 4px;
}

.role-badge {
  font-size: 11px;
  padding: 1px 6px;
  border-radius: 3px;
  background: rgba(120, 120, 160, 0.2);
  color: #aab;
}

.damage-badge {
  font-size: 11px;
  padding: 1px 6px;
  border-radius: 3px;
}

.damage-badge.AD {
  background: rgba(220, 70, 70, 0.15);
  color: #f66;
}

.damage-badge.AP {
  background: rgba(70, 130, 220, 0.15);
  color: #6af;
}

.damage-badge.MIXED {
  background: rgba(160, 100, 200, 0.15);
  color: #c9f;
}

.pred-reasons {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.reason {
  font-size: 11px;
  color: #778;
  background: rgba(100, 100, 120, 0.1);
  padding: 1px 6px;
  border-radius: 3px;
}

.pred-prob {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 100px;
}

.prob-bar {
  width: 60px;
  height: 6px;
  background: rgba(255, 255, 255, 0.08);
  border-radius: 3px;
  overflow: hidden;
}

.prob-fill {
  height: 100%;
  background: linear-gradient(90deg, #c8aa64, #f0d78c);
  border-radius: 3px;
  transition: width 0.5s;
}

.prob-text {
  font-size: 13px;
  font-weight: bold;
  color: #f0d78c;
  width: 48px;
  text-align: right;
}

.action-btn {
  padding: 10px 24px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s;
  background: linear-gradient(135deg, #c8aa64, #8b6914);
  color: #fff;
}

.action-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(200, 170, 100, 0.3);
}

.action-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-outline {
  background: transparent;
  border: 1px solid rgba(200, 170, 100, 0.4);
  color: #c8aa64;
}

.btn-outline:hover:not(:disabled) {
  background: rgba(200, 170, 100, 0.1);
}

.empty-state {
  text-align: center;
  color: #556;
  padding: 32px;
  font-size: 14px;
}

.composition-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.composition-card {
  background: rgba(30, 34, 60, 0.6);
  border: 1px solid rgba(200, 170, 100, 0.08);
  border-radius: 10px;
  padding: 16px;
}

.composition-card.top-comp {
  border-color: rgba(200, 170, 100, 0.3);
  background: rgba(200, 170, 100, 0.05);
}

.comp-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 12px;
}

.comp-rank {
  font-size: 14px;
  font-weight: bold;
  color: #c8aa64;
}

.comp-score {
  font-size: 14px;
  font-weight: bold;
  color: #f0d78c;
}

.comp-roles {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
}

.comp-role {
  flex: 1;
  text-align: center;
}

.role-label {
  display: block;
  font-size: 10px;
  color: #667;
  text-transform: uppercase;
  margin-bottom: 4px;
}

.role-champ {
  font-size: 13px;
  color: #e0e0e0;
  font-weight: bold;
}

.comp-metrics {
  display: flex;
  gap: 16px;
}

.metric {
  text-align: center;
}

.metric-label {
  display: block;
  font-size: 11px;
  color: #667;
  margin-bottom: 2px;
}

.metric-value {
  font-size: 13px;
  font-weight: bold;
  color: #aab;
}

.metric-value.gold {
  color: #f0d78c;
}

.full-bp-result {
  margin-top: 16px;
}

.bp-sequence {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 4px;
  margin-bottom: 16px;
}

.bp-step {
  background: rgba(30, 34, 60, 0.6);
  border-radius: 6px;
  padding: 6px;
  text-align: center;
  font-size: 11px;
}

.step-phase { color: #889; }
.step-type { color: #f0d78c; font-weight: bold; }
.step-side.blue { color: #6af; }
.step-side.red { color: #f66; }
.step-champ { color: #e0e0e0; display: block; margin-top: 2px; font-size: 12px; }

.final-result {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.final-team h4 {
  color: #c8aa64;
  font-size: 14px;
  margin-bottom: 8px;
}

.final-picks {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.champ-tag {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.blue-tag {
  background: rgba(70, 130, 220, 0.15);
  color: #8cf;
}

.red-tag {
  background: rgba(220, 70, 70, 0.15);
  color: #f88;
}
</style>
