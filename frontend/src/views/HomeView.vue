<template>
  <div class="home">
    <section class="hero">
      <h1 class="hero-title">LOL数字教练系统</h1>
      <p class="hero-subtitle">基于大数据的BP预测与阵容推荐</p>
      <div class="hero-stats">
        <div class="stat-card">
          <span class="stat-number">{{ championsCount }}</span>
          <span class="stat-label">英雄数据</span>
        </div>
        <div class="stat-card">
          <span class="stat-number">5,000+</span>
          <span class="stat-label">模拟对局</span>
        </div>
        <div class="stat-card">
          <span class="stat-number">RF</span>
          <span class="stat-label">ML模型</span>
        </div>
      </div>
      <router-link to="/predict" class="cta-button">
        开始BP预测 →
      </router-link>
    </section>

    <section class="features">
      <div class="feature-card">
        <div class="feature-icon">🎯</div>
        <h3>单英雄预测</h3>
        <p>根据当前BP阶段和已有选择，预测每个Ban/Pick位置最可能的英雄选择</p>
      </div>
      <div class="feature-card">
        <div class="feature-icon">🧩</div>
        <h3>阵容推荐</h3>
        <p>基于协同效应、伤害平衡和团战能力，推荐最优的5人阵容组合</p>
      </div>
      <div class="feature-card">
        <div class="feature-icon">📊</div>
        <h3>数据分析</h3>
        <p>英雄胜率、选取率、禁用率、对位克制关系、协同效应等全方位数据</p>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getChampions } from '../api/index.js'

const championsCount = ref(0)

onMounted(async () => {
  try {
    const res = await getChampions()
    championsCount.value = res.data.length
  } catch (e) {
    championsCount.value = '156+'
  }
})
</script>

<style scoped>
.home {
  display: flex;
  flex-direction: column;
  gap: 48px;
}

.hero {
  text-align: center;
  padding: 60px 20px;
  background: linear-gradient(135deg, rgba(200, 170, 100, 0.08) 0%, rgba(10, 14, 39, 0) 100%);
  border-radius: 16px;
  border: 1px solid rgba(200, 170, 100, 0.15);
}

.hero-title {
  font-size: 48px;
  background: linear-gradient(135deg, #c8aa64, #f0d78c);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: 12px;
}

.hero-subtitle {
  font-size: 18px;
  color: #889;
  margin-bottom: 36px;
}

.hero-stats {
  display: flex;
  justify-content: center;
  gap: 40px;
  margin-bottom: 40px;
}

.stat-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.stat-number {
  font-size: 32px;
  font-weight: bold;
  color: #f0d78c;
}

.stat-label {
  font-size: 13px;
  color: #667;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.cta-button {
  display: inline-block;
  padding: 14px 40px;
  background: linear-gradient(135deg, #c8aa64, #8b6914);
  color: #fff;
  text-decoration: none;
  border-radius: 8px;
  font-size: 18px;
  font-weight: bold;
  transition: all 0.3s;
  border: none;
  cursor: pointer;
}

.cta-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 24px rgba(200, 170, 100, 0.3);
}

.features {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 24px;
}

.feature-card {
  background: rgba(20, 24, 50, 0.8);
  border: 1px solid rgba(200, 170, 100, 0.12);
  border-radius: 12px;
  padding: 32px;
  text-align: center;
  transition: all 0.3s;
}

.feature-card:hover {
  border-color: rgba(200, 170, 100, 0.3);
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
}

.feature-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.feature-card h3 {
  font-size: 20px;
  color: #f0d78c;
  margin-bottom: 12px;
}

.feature-card p {
  font-size: 14px;
  color: #889;
  line-height: 1.6;
}
</style>
