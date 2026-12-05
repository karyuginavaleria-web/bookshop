
import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import { fetchOrders, cancelOrder } from '../api.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { formatPrice } from '../utils/format.js'

const statuses = {
  new: 'Новый',
  confirmed: 'Подтверждён',
  shipped: 'Отправлен',
  done: 'Выполнен',
  cancelled: 'Отменён',
}

function MyOrdersPage() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [actionError, setActionError] = useState('')
  const [cancellingId, setCancellingId] = useState(null)

  useDocumentTitle('Мои заказы')

  async function loadOrders() {
    const data = await fetchOrders()
    setOrders(data)
  }

  useEffect(() => {
    loadOrders()
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  async function handleCancel(orderId) {
    if (!window.confirm('Точно отменить заказ?')) return

    setCancellingId(orderId)
    setActionError('')

    try {
      await cancelOrder(orderId)
      await loadOrders()
    } catch (err) {
      setActionError(err.message)
    } finally {
      setCancellingId(null)
    }
  }

  if (loading) return <p className="empty">Загрузка заказов…</p>

  if (error) {
    return (
      <section className="details narrow">
        <h2>Не удалось загрузить заказы</h2>
        <p>{error}</p>
        <Link to="/login">Войти в аккаунт</Link>
      </section>
    )
  }

  return (
    <section className="details">
      <h1>Мои заказы</h1>

      {actionError && <p className="error">{actionError}</p>}

      {orders.length === 0 ? (
        <p className="empty">
          У вас пока нет заказов. <Link to="/">Перейти в каталог</Link>
        </p>
      ) : (
        <div className="orders-list">
          {orders.map((order) => (
            <article className="card" key={order.id}>
              <h2>Заказ №{order.id}</h2>
              <p>Дата: {new Date(order.created_at).toLocaleString('ru-RU')}</p>
              <p>Статус: {statuses[order.status] || order.status}</p>

              <ul>
                {order.items.map((item) => (
                  <li key={item.id}>
                    {item.book_title} — {item.quantity} шт.
                  </li>
                ))}
              </ul>

              <p>
                <strong>Итого: {formatPrice(order.total_price)}</strong>
              </p>

              <Link to={`/orders/${order.id}`}>Подробнее о заказе →</Link>

              {order.status === 'new' && (
                <button
                  type="button"
                  disabled={cancellingId === order.id}
                  onClick={() => handleCancel(order.id)}
                >
                  {cancellingId === order.id ? 'Отмена…' : 'Отменить заказ'}
                </button>
              )}
            </article>
          ))}
        </div>
      )}
    </section>
  )
}

export default MyOrdersPage
