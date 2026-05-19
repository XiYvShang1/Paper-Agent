<template>
  <article
    class="database-card"
    :class="{ selected: isSelected }"
    @click="$emit('select', database)"
  >
    <div class="card-topline">
      <span class="type-badge">{{ database.kb_type || 'chroma' }}</span>
      <button
        class="btn-delete"
        @click.stop="$emit('delete', database)"
        title="删除知识库"
      >
        ×
      </button>
    </div>

    <div class="card-main">
      <h3>{{ database.name }}</h3>
      <p>{{ database.description || '暂无描述' }}</p>
    </div>

    <div class="meta-grid">
      <div>
        <span>文档</span>
        <strong>{{ database.document_count ?? 0 }}</strong>
      </div>
      <div>
        <span>向量模型</span>
        <strong>{{ database.embedding_model || '默认' }}</strong>
      </div>
    </div>

    <div class="card-footer">
      <span class="status-text">{{ isSelected ? '参与本次报告生成' : '可选知识库' }}</span>
      <button
        class="btn-select"
        :class="{ active: isSelected }"
        @click.stop="$emit('select', database)"
      >
        {{ isSelected ? '已选择' : '选择' }}
      </button>
    </div>
  </article>
</template>

<script setup>
defineProps({
  database: {
    type: Object,
    required: true
  },
  isSelected: {
    type: Boolean,
    default: false
  }
})

defineEmits(['select', 'delete'])
</script>

<style scoped>
.database-card {
  min-height: 230px;
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 18px;
  background: #fff;
  border: 1px solid #dfe8f1;
  border-radius: 8px;
  box-shadow: 0 8px 24px rgba(31, 47, 66, 0.06);
  cursor: pointer;
  transition: border-color 0.2s, box-shadow 0.2s, transform 0.2s, background 0.2s;
}

.database-card:hover {
  transform: translateY(-2px);
  border-color: #9fc8e3;
  box-shadow: 0 14px 34px rgba(31, 47, 66, 0.1);
}

.database-card.selected {
  background: #f4fbff;
  border-color: #1f8ed6;
  box-shadow: 0 14px 34px rgba(31, 142, 214, 0.18);
}

.card-topline,
.card-footer,
.meta-grid {
  display: flex;
  align-items: center;
}

.card-topline,
.card-footer {
  justify-content: space-between;
  gap: 12px;
}

.type-badge {
  padding: 6px 10px;
  background: #edf6fc;
  border: 1px solid #cfe4f3;
  border-radius: 999px;
  color: #1c6e9f;
  font-size: 12px;
  font-weight: 800;
  text-transform: uppercase;
}

.btn-delete {
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 7px;
  background: #fff1f2;
  color: #d33f49;
  cursor: pointer;
  font-size: 24px;
  line-height: 1;
}

.btn-delete:hover {
  background: #d33f49;
  color: #fff;
}

.card-main {
  flex: 1;
}

.card-main h3 {
  margin: 0 0 10px;
  color: #203348;
  font-size: 20px;
}

.card-main p {
  margin: 0;
  color: #66778a;
  line-height: 1.6;
}

.meta-grid {
  display: grid;
  grid-template-columns: 90px 1fr;
  gap: 10px;
}

.meta-grid div {
  min-width: 0;
  padding: 10px;
  border-radius: 7px;
  background: #f7fafc;
}

.meta-grid span {
  display: block;
  color: #7b8998;
  font-size: 12px;
  margin-bottom: 4px;
}

.meta-grid strong {
  display: block;
  color: #263445;
  font-size: 14px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.status-text {
  color: #66778a;
  font-size: 13px;
}

.btn-select {
  min-width: 80px;
  min-height: 38px;
  border: 1px solid #1f8ed6;
  border-radius: 7px;
  background: #fff;
  color: #1f8ed6;
  cursor: pointer;
  font-weight: 800;
}

.btn-select.active,
.btn-select:hover {
  background: #1f8ed6;
  color: #fff;
}
</style>
