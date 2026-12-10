import React, { useState, useEffect } from 'react'
import './MonitorForm.css'

function MonitorForm({ monitor, onSave, onClose }) {
  const [formData, setFormData] = useState({
    name: '',
    description: '', // Добавлено поле описания по умолчанию
    url: '',
    method: 'GET',
    expected_status: 200,
    check_interval_seconds: 60,
    is_enabled: true,
  })

  useEffect(() => {
    console.log('🔍 Monitor prop:', monitor)
    if (monitor) {
      setFormData({
        name: monitor.name || '',
        description: monitor.description || '', // Подгружаем описание при редактировании
        url: monitor.url || '',
        method: monitor.method || 'GET',
        expected_status: monitor.expected_status || 200,
        check_interval_seconds: monitor.check_interval_seconds || 60,
        is_enabled: monitor.is_enabled !== undefined ? monitor.is_enabled : true,
      })
    }
  }, [monitor])

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target
    setFormData((prev) => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value,
    }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    onSave({
      ...formData,
      expected_status: Number(formData.expected_status),
      check_interval_seconds: Number(formData.check_interval_seconds),
    })
  }

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>{monitor ? 'Редактировать монитор' : 'Новый монитор'}</h3>
          <button className="modal-close" onClick={onClose}>×</button>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>Название *</label>
            <input
              type="text"
              name="name"
              value={formData.name}
              onChange={handleChange}
              placeholder="Google"
              required
            />
          </div>

          {/* --- НОВОЕ ПОЛЕ: ОПИСАНИЕ МОНИТОРА --- */}
          <div className="form-group">
            <label>Описание</label>
            <textarea
              name="description"
              value={formData.description}
              onChange={handleChange}
              placeholder="Например:&#10;— Основной корпоративный сайт&#10;— Сервер авторизации пользователей"
              rows={3} // Задает начальную высоту в 3 строки
              style={{ 
                width: '100%', 
                resize: 'vertical', 
                minHeight: '80px',
                padding: '10px 14px',
                borderRadius: 'var(--radius-sm)',
                border: '1px solid var(--border-color)',
                background: 'var(--bg-primary)',
                color: 'var(--text-primary)',
                fontFamily: 'inherit',
                fontSize: '0.95rem'
              }}
            />
          </div>
          {/* ------------------------------------- */}

          <div className="form-group">
            <label>URL *</label>
            <input
              type="url"
              name="url"
              value={formData.url}
              onChange={handleChange}
              placeholder="https://google.com"
              required
            />
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Метод</label>
              <select name="method" value={formData.method} onChange={handleChange}>
                <option value="GET">GET</option>
                <option value="POST">POST</option>
                <option value="PUT">PUT</option>
                <option value="DELETE">DELETE</option>
                <option value="HEAD">HEAD</option>
              </select>
            </div>

            <div className="form-group">
              <label>Ожидаемый статус</label>
              <input
                type="number"
                name="expected_status"
                value={formData.expected_status}
                onChange={handleChange}
                min={100}
                max={599}
              />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label>Интервал (сек)</label>
              <input
                type="number"
                name="check_interval_seconds"
                value={formData.check_interval_seconds}
                onChange={handleChange}
                min={10}
              />
            </div>

            <div className="form-group" style={{ justifyContent: 'flex-end' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  name="is_enabled"
                  checked={formData.is_enabled}
                  onChange={handleChange}
                />
                Активен
              </label>
            </div>
          </div>

          <div className="form-actions">
            <button type="button" className="btn-secondary" onClick={onClose}>
              Отмена
            </button>
            <button type="submit" className="btn-primary">
              {monitor ? 'Сохранить' : 'Создать'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default MonitorForm
