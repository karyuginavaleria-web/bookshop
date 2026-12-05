
import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router'
import { fetchOrder } from '../api.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'
import { formatPrice } from '../utils/format.js'

function OrderPage() {
  const { orderId } = useParams()
  const [result, setResult] = useState({
    orderId: null,
    order: null,
    error: null,
  })

  useDocumentTitle('Заказ оформлен')

  useEffect(() => {
    let ignore = false

    fetchOrder(orderId)
      .then((order) => {
        if (!ignore) {
          setResult({ orderId, order, error: null })
        }
      })
      .catch((error) => {
        if (!ignore) {
          setResult({ orderId, order: null, error })
        }
      })

    return () => {
      ignore = true
    }
  }, [orderId])

  if (result.orderId !== orderId) {
    return <p className="empty">Загрузка заказа…</p>
  }

  if (result.error) {
    return (
      <section className="details narrow">
        <h2>Ошибка загрузки заказа</h2>
        <p>{result.error.message}</p>
        <Link to="/">← Вернуться в каталог</Link>
      </section>
    )
  }

  const order = result.order

  if (!order) {
    return <p className="empty">Загрузка заказа…</p>
  }

  return (
    <section className="details narrow">
      <p className="success">
        Спасибо, {order.full_name}! Заказ №{order.id} оформлен.
      </p>

      <p>Статус заказа: {order.status}</p>

      <table className="order-items">
        <tbody>
          {order.items.map((item) => (
            <tr key={item.id}>
              <td>{item.book_title}</td>
              <td>{item.quantity} шт.</td>
              <td>{formatPrice(Number(item.price) * item.quantity)}</td>
            </tr>
          ))}
        </tbody>
      </table>

      {Number(order.discount_amount) > 0 && (
        <p className="discount-line">
          Скидка по промокоду: {formatPrice(order.discount_amount)}
        </p>
      )}

      <p className="cart-total">
        Итого: {formatPrice(order.total_price)}
      </p>

      <Link to="/">← Продолжить покупки</Link>
    </section>
  )
}

export default OrderPage
