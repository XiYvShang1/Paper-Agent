<template>
  <div
    class="sidebar"
    :class="{ collapsed, mobile: isMobile }"
  >
    <div class="sidebar-header">
      <div class="logo" v-if="!collapsed">
        <span class="logo-icon">PA</span>
        <div>
          <span class="logo-text">Paper Agent</span>
          <span class="logo-subtitle">Multi-Agent Lab</span>
        </div>
      </div>
      <button
        class="toggle-btn"
        @click="$emit('toggle')"
        :title="collapsed ? '展开侧边栏' : '收起侧边栏'"
      >
        {{ collapsed ? '>' : '<' }}
      </button>
    </div>

    <nav class="sidebar-nav">
      <div v-for="group in menuGroups" :key="group.label" class="nav-group">
        <div class="group-label" v-if="!collapsed">{{ group.label }}</div>
        <div
          v-for="item in group.items"
          :key="item.path"
          class="nav-item"
          :class="{ active: isActive(item.path), premium: item.premium }"
          @click="navigate(item.path)"
        >
          <span class="nav-icon">{{ item.icon }}</span>
          <span class="nav-text" v-if="!collapsed">{{ item.title }}</span>
          <span class="nav-badge" v-if="item.badge && !collapsed">{{ item.badge }}</span>
        </div>
      </div>
    </nav>

    <div class="sidebar-footer" v-if="!collapsed">
      <div class="agent-status">
        <span class="pulse"></span>
        <div>
          <strong>Agent Runtime</strong>
          <p>Planner / RAG / Writer Ready</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRoute } from 'vue-router'

defineProps({
  collapsed: {
    type: Boolean,
    default: false
  },
  isMobile: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['toggle', 'navigate'])
const route = useRoute()

const menuGroups = ref([
  {
    label: 'Research',
    items: [
      { title: '新建报告', path: '/', icon: '+', badge: 'Flow' },
      { title: '历史报告', path: '/history', icon: 'H', badge: 'Memory' },
      { title: '知识库管理', path: '/knowledge', icon: 'K', badge: 'RAG' }
    ]
  },
  {
    label: 'Agent Studio',
    items: [
      { title: '多 Agent 编排', path: '/showcase/agents', icon: 'A', badge: 'Graph', premium: true },
      { title: '检索实验室', path: '/showcase/lab', icon: 'R', badge: 'Lab' },
      { title: '引用溯源', path: '/showcase/citations', icon: 'C', badge: 'Trace' }
    ]
  },
  {
    label: 'Operations',
    items: [
      { title: '成果导出中心', path: '/showcase/exports', icon: 'E', badge: 'Pack' },
      { title: '运行观测', path: '/showcase/monitor', icon: 'O', badge: 'SSE' }
    ]
  }
])

const isActive = (path) => {
  if (path === '/') return route.path === '/'
  return route.path === path || route.path.startsWith(path + '/')
}

const navigate = (path) => {
  emit('navigate', path)
}
</script>

<style scoped>
.sidebar {
  width: 260px;
  min-width: 260px;
  height: 100%;
  background:
    linear-gradient(180deg, rgba(24, 42, 62, 0.98), rgba(39, 67, 92, 0.98));
  display: flex;
  flex-direction: column;
  transition: all 0.3s ease;
  box-shadow: 2px 0 18px rgba(10, 26, 42, 0.18);
  position: relative;
  z-index: 1000;
}

.sidebar.collapsed {
  width: 74px;
  min-width: 74px;
}

.sidebar.mobile {
  position: fixed;
  left: 0;
  top: 0;
  z-index: 2000;
}

.sidebar.mobile.collapsed {
  transform: translateX(-100%);
}

.sidebar-header {
  min-height: 92px;
  padding: 18px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.09);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 12px;
  min-width: 0;
}

.logo-icon {
  width: 42px;
  height: 42px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 9px;
  background: linear-gradient(135deg, #5db7ff, #60d6a8);
  color: #10263c;
  font-weight: 900;
}

.logo-text,
.logo-subtitle {
  display: block;
  white-space: nowrap;
}

.logo-text {
  color: #fff;
  font-size: 20px;
  font-weight: 800;
}

.logo-subtitle {
  margin-top: 3px;
  color: rgba(255, 255, 255, 0.58);
  font-size: 12px;
  font-weight: 700;
}

.toggle-btn {
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  cursor: pointer;
  font-weight: 900;
}

.toggle-btn:hover {
  background: rgba(255, 255, 255, 0.18);
}

.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  padding: 14px 10px;
}

.nav-group {
  margin-bottom: 16px;
}

.group-label {
  padding: 8px 10px;
  color: rgba(255, 255, 255, 0.42);
  font-size: 11px;
  font-weight: 900;
  text-transform: uppercase;
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 12px;
  min-height: 46px;
  padding: 0 12px;
  border-radius: 9px;
  color: rgba(255, 255, 255, 0.76);
  cursor: pointer;
  transition: background 0.2s, color 0.2s, transform 0.2s;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.08);
  color: #fff;
}

.nav-item.active {
  background: rgba(55, 151, 217, 0.32);
  color: #fff;
  font-weight: 800;
}

.nav-item.active::before {
  content: '';
  position: absolute;
  left: -10px;
  width: 4px;
  height: 24px;
  border-radius: 0 4px 4px 0;
  background: #39b8ff;
}

.nav-item.premium {
  border: 1px solid rgba(99, 218, 171, 0.28);
}

.nav-icon {
  width: 28px;
  height: 28px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  border-radius: 7px;
  background: rgba(255, 255, 255, 0.1);
  color: #8bd0ff;
  font-weight: 900;
}

.nav-text {
  flex: 1;
  min-width: 0;
  white-space: nowrap;
}

.nav-badge {
  padding: 4px 7px;
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.12);
  color: rgba(255, 255, 255, 0.72);
  font-size: 10px;
  font-weight: 900;
}

.sidebar.collapsed .sidebar-header {
  justify-content: center;
}

.sidebar.collapsed .nav-item {
  justify-content: center;
  padding: 0;
}

.sidebar.collapsed .nav-icon {
  margin: 0;
}

.sidebar-footer {
  padding: 14px;
  border-top: 1px solid rgba(255, 255, 255, 0.09);
}

.agent-status {
  display: grid;
  grid-template-columns: 12px minmax(0, 1fr);
  gap: 10px;
  padding: 12px;
  border-radius: 9px;
  background: rgba(255, 255, 255, 0.08);
}

.pulse {
  width: 9px;
  height: 9px;
  margin-top: 5px;
  border-radius: 999px;
  background: #5ee0a6;
  box-shadow: 0 0 0 6px rgba(94, 224, 166, 0.14);
}

.agent-status strong {
  display: block;
  color: #fff;
  font-size: 13px;
}

.agent-status p {
  margin: 4px 0 0;
  color: rgba(255, 255, 255, 0.56);
  font-size: 11px;
  line-height: 1.4;
}

.sidebar-nav::-webkit-scrollbar {
  width: 6px;
}

.sidebar-nav::-webkit-scrollbar-track {
  background: transparent;
}

.sidebar-nav::-webkit-scrollbar-thumb {
  background: rgba(255, 255, 255, 0.18);
  border-radius: 3px;
}

@media (max-width: 768px) {
  .sidebar {
    width: 280px;
    min-width: 280px;
  }

  .sidebar.collapsed {
    transform: translateX(-100%);
  }
}
</style>
