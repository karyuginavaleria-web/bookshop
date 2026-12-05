
import { useState } from 'react'
import { Navigate, useNavigate } from 'react-router'
import { createOrder, fetchProducts } from '../api.js'
import CatalogStatus from '../components/CatalogStatus.jsx'
import CheckoutForm from '../components/CheckoutForm.jsx'
import { useCart } from '../context/CartContext.js'
import { useCatalog } from '../context/CatalogContext.js'
import { useDocumentTitle } from '../hooks/useDocumentTitle.js'

function CheckoutPage() {
  const { lines, total, clearCart } = useCart()
  const { status } = useCatalog()
  const navigate = useNavigate()

  const [isSubmitting, setIsSubmitting] = useState(false)
  const [submitError, setSubmitError] = useState(null)
  const [placedOrderId, setPlacedOrderId] = useState(null)

  useDocumentTitle('Оформление заказа')

  async function placeOrder(customer) {
    setIsSubmitting(true)
    setSubmitError(null)

    try {
      // Проверяем актуальные остатки на сервере
      const fresh = await fetchProducts()

      const shortages = lines
        .map((line) => {
          const actual = fresh.find(
            (product) => product.id === line.productId
          )

          return {
            title: line.product.title,
            wanted: line.quantity,
            stock: actual ? actual.stock : 0,
          }
        })
        .filter((row) => row.stock < row.wanted)

      if (shortages.length > 0) {
        setSubmitError(
          'Недостаточно книг на складе: ' +
          shortages
            .map(
              (row) =>
                `${row.title} (в наличии ${row.stock}, в корзине ${row.wanted})`
            )
            .join('; ')
        )
        return
      }

      // Отправляем заказ в Django API
      const order = await createOrder({
  full_name: customer.full_name,
  phone: customer.phone,
  address: customer.address,
  comment: customer.comment,
  customer,
  items: lines.map((line) => ({
    productId: line.productId,
    quantity: line.quantity,
  })),
})

      setPlacedOrderId(order.id)
      clearCart()
    } catch (error) {
      setSubmitError(error.message)
    } finally {
      setIsSubmitting(false)
    }
  }

  if (placedOrderId !== null) {
    return <Navigate to={`/orders/${placedOrderId}`} replace />
  }

  if (status !== 'success') {
    return <CatalogStatus />
  }

  if (lines.length === 0) {
    return <Navigate to="/cart" replace />
  }

  return (
    <div className="narrow">
      <CheckoutForm
        total={total}
        isSubmitting={isSubmitting}
        submitError={submitError}
        onSubmit={placeOrder}
        onCancel={() => navigate('/cart')}
      />
    </div>
  )
}

export default CheckoutPage
