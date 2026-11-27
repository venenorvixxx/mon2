import React from 'react'
import './MonitorCard.css'

function MonitorCard({ monitor, onEdit, onDelete, onTriggerCheck }) {
  const getStatusBadge = () => {
    if (!monitor.is_enabled) {
      return <span className="status-badge disabled">Отключен</span>
    }
    if (monitor.is_up === null) {
      return <span className="status-badge pending">Ожидание</span>
    }
    return monitor.is_up ? (
      <span className="status-badge up">Online</span>
    ) : (
      <span className="status-badge down">Offline</span>
    )
  }

  const formatTime = (dateStr) => {
    if (!dateStr) return '—'
    return new Date(dateStr).toLocaleString('ru-RU')
  }

  return (
    <div className={`monitor-card ${!monitor.is_enabled ? 'disabled' : ''}`}>
      <div className="card-header">
        <div className="card-title" style={{ flexDirection: 'column', alignItems: 'flex-start', gap: '2px' }}>
          {/* Выводим Имя монитора жирным, а метод как вспомогательный маркер */}
          <span style={{ fontSize: '1.1rem', fontWeight: '700' }}>{monitor.name || 'Без названия'}</span>
          <span className="badge muted" style={{ marginLeft: 0, marginTop: '4px', background: 'var(--bg-primary)' }}>
            {monitor.method}
          </span>
        </div>
        {getStatusBadge()}
      </div>
      
      {/* --- НОВЫЙ БЛОК: ОТОБРАЖЕНИЕ ОПИСАНИЯ НА КАРТОЧКЕ --- */}
      {monitor.description && (
        <div style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', marginBottom: '8px', italic: 'true' }}>
          {monitor.description}
        </div>
      )}
      {/* -------------------------------------------------- */}
      
      <div className="card-url" style={{ marginTop: '4px' }}>{monitor.url}</div>
      
      <div className="card-stats">
        <div className="stat-item">
          <span className="stat-item-label">Статус</span>
          <span className="stat-item-value">{monitor.last_status_code || '—'}</span>
        </div>
        <div className="stat-item">
          <span className="stat-item-label">Время</span>
          <span className="stat-item-value">
            {monitor.last_response_time_ms ? `${monitor.last_response_time_ms.toFixed(0)}мс` : '—'}
          </span>
        </div>
        <div className="stat-item">
          <span className="stat-item-label">Интервал</span>
          <span className="stat-item-value">{monitor.check_interval_seconds}с</span>
        </div>
        <div className="stat-item">
          <span className="stat-item-label">Последняя проверка</span>
          <span className="stat-item-value" style={{ fontSize: '0.85rem' }}>
            {formatTime(monitor.last_checked_at)}
          </span>
        </div>
      </div>
      
      <div className="card-actions">
        <button className="card-action-btn" onClick={onTriggerCheck}>
          🔄 Проверить
        </button>
        <button className="card-action-btn" onClick={() => onEdit(monitor)}>
          ✏️ Изменить
        </button>
        <button className="card-action-btn danger" onClick={onDelete}>
          🗑 Удалить
        </button>
      </div>
    </div>
  )
}

export default MonitorCard
