<template>
  <div class="match-context">
    <div class="context-section">
      <h3 class="section-title">⚙️ BP上下文配置</h3>
      <div class="config-row">
        <div class="config-group">
          <label>预测方</label>
          <div class="toggle-group">
            <button
              class="toggle-btn"
              :class="{ active: side === 'blue' }"
              @click="$emit('update:side', 'blue')"
            >🔵 蓝方</button>
            <button
              class="toggle-btn"
              :class="{ active: side === 'red' }"
              @click="$emit('update:side', 'red')"
            >🔴 红方</button>
          </div>
        </div>
        <div class="config-group">
          <label>BP阶段</label>
          <select class="phase-select" :value="currentPhase" @change="$emit('update:currentPhase', $event.target.value)">
            <option v-for="(label, val) in phases" :key="val" :value="val">{{ label }}</option>
          </select>
        </div>
      </div>
    </div>

    <div class="teams-container">
      <div class="team blue-team">
        <h4 class="team-title">🔵 蓝方</h4>
        <div class="bp-group">
          <div class="bp-label">BAN</div>
          <div class="champion-slots">
            <div
              v-for="(slot, idx) in 5"
              :key="'blue-ban-' + idx"
              class="champion-slot ban-slot"
              @click="openSelector('blueBans', idx)"
            >
              <span v-if="blueBans[idx]" class="champ-name">{{ getChampionName(blueBans[idx]) }}</span>
              <span v-else class="empty-slot">+</span>
              <button v-if="blueBans[idx]" class="remove-btn" @click.stop="removeChampion('blueBans', idx)">×</button>
            </div>
          </div>
        </div>
        <div class="bp-group">
          <div class="bp-label">PICK</div>
          <div class="champion-slots">
            <div
              v-for="(slot, idx) in 5"
              :key="'blue-pick-' + idx"
              class="champion-slot pick-slot"
              @click="openSelector('bluePicks', idx)"
            >
              <span v-if="bluePicks[idx]" class="champ-name">{{ getChampionName(bluePicks[idx]) }}</span>
              <span v-else class="empty-slot">+</span>
              <button v-if="bluePicks[idx]" class="remove-btn" @click.stop="removeChampion('bluePicks', idx)">×</button>
            </div>
          </div>
        </div>
      </div>

      <div class="team red-team">
        <h4 class="team-title">🔴 红方</h4>
        <div class="bp-group">
          <div class="bp-label">BAN</div>
          <div class="champion-slots">
            <div
              v-for="(slot, idx) in 5"
              :key="'red-ban-' + idx"
              class="champion-slot ban-slot"
              @click="openSelector('redBans', idx)"
            >
              <span v-if="redBans[idx]" class="champ-name">{{ getChampionName(redBans[idx]) }}</span>
              <span v-else class="empty-slot">+</span>
              <button v-if="redBans[idx]" class="remove-btn" @click.stop="removeChampion('redBans', idx)">×</button>
            </div>
          </div>
        </div>
        <div class="bp-group">
          <div class="bp-label">PICK</div>
          <div class="champion-slots">
            <div
              v-for="(slot, idx) in 5"
              :key="'red-pick-' + idx"
              class="champion-slot pick-slot"
              @click="openSelector('redPicks', idx)"
            >
              <span v-if="redPicks[idx]" class="champ-name">{{ getChampionName(redPicks[idx]) }}</span>
              <span v-else class="empty-slot">+</span>
              <button v-if="redPicks[idx]" class="remove-btn" @click.stop="removeChampion('redPicks', idx)">×</button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="predict-buttons">
      <button class="predict-btn" @click="$emit('predict')">🔮 预测当前</button>
    </div>

    <div v-if="showSelector" class="selector-overlay" @click.self="showSelector = false">
      <div class="selector-dialog">
        <div class="selector-header">
          <h4>选择英雄</h4>
          <button class="close-btn" @click="showSelector = false">✕</button>
        </div>
        <div class="selector-search">
          <input
            v-model="searchQuery"
            type="text"
            placeholder="搜索英雄名称..."
            class="search-input"
            autofocus
          />
        </div>
        <div class="role-filters">
          <button
            v-for="role in roles"
            :key="role.value"
            class="role-filter-btn"
            :class="{ active: roleFilter === role.value }"
            @click="roleFilter = roleFilter === role.value ? '' : role.value"
          >{{ role.label }}</button>
        </div>
        <div class="selector-list">
          <div
            v-for="champ in filteredChampions"
            :key="champ.id"
            class="selector-item"
            @click="selectChampion(champ.id)"
          >
            <span class="champ-name">{{ champ.name }}</span>
            <span class="champ-role">{{ roleLabel(champ.roles[0]) }}</span>
          </div>
          <div v-if="filteredChampions.length === 0" class="no-results">无匹配英雄</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'

const props = defineProps({
  side: String,
  blueBans: Array,
  redBans: Array,
  bluePicks: Array,
  redPicks: Array,
  currentPhase: String,
  champions: Array,
})

const emit = defineEmits([
  'update:side',
  'update:blueBans',
  'update:redBans',
  'update:bluePicks',
  'update:redPicks',
  'update:currentPhase',
  'predict',
])

const phases = {
  ban1: 'BAN1 - 蓝方首BAN',
  ban2: 'BAN2 - 红方首BAN',
  ban3: 'BAN3 - 蓝方二BAN',
  ban4: 'BAN4 - 红方二BAN',
  ban5: 'BAN5 - 蓝方三BAN',
  pick1: 'PICK1 - 蓝方首Pick',
  pick2: 'PICK2 - 红方首Pick',
  pick3: 'PICK3 - 红方二Pick',
  pick4: 'PICK4 - 蓝方二Pick',
  pick5: 'PICK5 - 蓝方三Pick',
}

const roles = [
  { value: 'top', label: '上单' },
  { value: 'jungle', label: '打野' },
  { value: 'mid', label: '中单' },
  { value: 'adc', label: 'ADC' },
  { value: 'support', label: '辅助' },
]

const roleLabels = { top: '上单', jungle: '打野', mid: '中单', adc: 'ADC', support: '辅助' }

function roleLabel(role) {
  return roleLabels[role] || role
}

function getChampionName(id) {
  if (!props.champions) return id
  const found = props.champions.find(c => c.id === id)
  return found ? found.name : id
}

const showSelector = ref(false)
const selectorTarget = ref({ group: '', index: 0 })
const searchQuery = ref('')
const roleFilter = ref('')

const filteredChampions = computed(() => {
  if (!props.champions) return []
  let result = props.champions

  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase()
    result = result.filter(c => c.name.includes(q) || c.id.includes(q) || c.title.includes(q))
  }

  if (roleFilter.value) {
    result = result.filter(c => c.roles.includes(roleFilter.value))
  }

  const allUsed = new Set([
    ...props.blueBans.filter(Boolean),
    ...props.redBans.filter(Boolean),
    ...props.bluePicks.filter(Boolean),
    ...props.redPicks.filter(Boolean),
  ])
  result = result.filter(c => !allUsed.has(c.id))

  return result.slice(0, 30)
})

function openSelector(group, index) {
  selectorTarget.value = { group, index }
  searchQuery.value = ''
  roleFilter.value = ''
  showSelector.value = true
}

function selectChampion(championId) {
  const { group, index } = selectorTarget.value
  const current = [...props[group]]
  current[index] = championId
  emit('update:' + group, current)
  showSelector.value = false
}

function removeChampion(group, index) {
  const current = [...props[group]]
  current[index] = ''
  emit('update:' + group, current)
}
</script>

<style scoped>
.match-context {
  background: rgba(20, 24, 50, 0.8);
  border: 1px solid rgba(200, 170, 100, 0.12);
  border-radius: 12px;
  padding: 20px;
}

.section-title {
  font-size: 18px;
  color: #f0d78c;
  margin-bottom: 16px;
}

.config-row {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.config-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.config-group label {
  font-size: 12px;
  color: #889;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.toggle-group {
  display: flex;
  border-radius: 6px;
  overflow: hidden;
  border: 1px solid rgba(200, 170, 100, 0.2);
}

.toggle-btn {
  padding: 8px 16px;
  border: none;
  background: transparent;
  color: #889;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.2s;
}

.toggle-btn.active {
  background: rgba(200, 170, 100, 0.15);
  color: #f0d78c;
}

.phase-select {
  padding: 8px 12px;
  border-radius: 6px;
  border: 1px solid rgba(200, 170, 100, 0.2);
  background: rgba(30, 34, 60, 0.8);
  color: #e0e0e0;
  font-size: 13px;
  cursor: pointer;
  outline: none;
}

.phase-select:focus {
  border-color: rgba(200, 170, 100, 0.5);
}

.teams-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 20px;
}

.team-title {
  font-size: 15px;
  margin-bottom: 12px;
}

.blue-team .team-title { color: #6af; }
.red-team .team-title { color: #f66; }

.bp-group {
  margin-bottom: 12px;
}

.bp-label {
  font-size: 11px;
  color: #667;
  letter-spacing: 2px;
  margin-bottom: 6px;
}

.champion-slots {
  display: flex;
  gap: 6px;
}

.champion-slot {
  width: 80px;
  height: 34px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  position: relative;
  transition: all 0.2s;
  font-size: 12px;
}

.ban-slot {
  background: rgba(220, 50, 50, 0.08);
  border: 1px dashed rgba(220, 50, 50, 0.2);
  color: #f88;
}

.pick-slot {
  background: rgba(70, 130, 220, 0.08);
  border: 1px dashed rgba(70, 130, 220, 0.2);
  color: #8cf;
}

.champion-slot:hover {
  border-style: solid;
}

.empty-slot {
  font-size: 18px;
  opacity: 0.4;
}

.champ-name {
  font-size: 11px;
  text-align: center;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 60px;
}

.remove-btn {
  position: absolute;
  top: -6px;
  right: -6px;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: rgba(220, 50, 50, 0.8);
  color: #fff;
  border: none;
  font-size: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.2s;
}

.champion-slot:hover .remove-btn {
  opacity: 1;
}

.predict-buttons {
  display: flex;
  gap: 12px;
}

.predict-btn {
  flex: 1;
  padding: 12px 24px;
  background: linear-gradient(135deg, #c8aa64, #8b6914);
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: bold;
  cursor: pointer;
  transition: all 0.3s;
}

.predict-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(200, 170, 100, 0.3);
}

.selector-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.selector-dialog {
  background: #1a1f3e;
  border: 1px solid rgba(200, 170, 100, 0.3);
  border-radius: 12px;
  width: 90%;
  max-width: 500px;
  max-height: 70vh;
  display: flex;
  flex-direction: column;
}

.selector-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid rgba(200, 170, 100, 0.1);
}

.selector-header h4 {
  color: #f0d78c;
  font-size: 16px;
}

.close-btn {
  background: none;
  border: none;
  color: #889;
  font-size: 20px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
}

.close-btn:hover {
  color: #fff;
  background: rgba(255, 255, 255, 0.1);
}

.selector-search {
  padding: 12px 20px;
}

.search-input {
  width: 100%;
  padding: 8px 14px;
  border-radius: 6px;
  border: 1px solid rgba(200, 170, 100, 0.2);
  background: rgba(30, 34, 60, 0.8);
  color: #e0e0e0;
  font-size: 14px;
  outline: none;
}

.search-input:focus {
  border-color: rgba(200, 170, 100, 0.5);
}

.role-filters {
  display: flex;
  gap: 6px;
  padding: 0 20px 12px;
}

.role-filter-btn {
  padding: 4px 10px;
  border-radius: 4px;
  border: 1px solid rgba(200, 170, 100, 0.15);
  background: transparent;
  color: #889;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.role-filter-btn.active {
  background: rgba(200, 170, 100, 0.15);
  color: #f0d78c;
  border-color: rgba(200, 170, 100, 0.4);
}

.selector-list {
  flex: 1;
  overflow-y: auto;
  padding: 0 20px 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.selector-item {
  display: flex;
  justify-content: space-between;
  padding: 10px 14px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
}

.selector-item:hover {
  background: rgba(200, 170, 100, 0.1);
}

.selector-item .champ-name {
  color: #e0e0e0;
  font-size: 14px;
}

.selector-item .champ-role {
  color: #778;
  font-size: 12px;
}

.no-results {
  text-align: center;
  color: #556;
  padding: 24px;
}
</style>
