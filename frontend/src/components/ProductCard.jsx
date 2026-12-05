import { Link } from 'react-router'
import { useCart } from '../context/CartContext.js'
import { formatPrice } from '../utils/format.js'

function ProductCard({ product }) {
  const { getQuantity, addToCart } = useCart()
  const inCart = getQuantity(product.id)
  const available = product.stock - inCart

  const discount = product.oldPrice
    ? Math.round((1 - product.price / product.oldPrice) * 100)
    : null

  return (
    <article className="card">
      <span className="card-category">{product.category}</span>

      <h2>
        <Link to={`/products/${product.id}`} className="title-link">
          {product.title}
        </Link>
      </h2>

      <div className="card-prices">
        <p className="card-price">{formatPrice(product.price)}</p>

        {product.oldPrice && (
          <div className="card-discount">
            <s>{formatPrice(product.oldPrice)}</s>
            <span className="discount">−{discount}%</span>
          </div>
        )}
      </div>

      {product.stock > 0 ? (
        <p className="card-stock">Осталось: {available} шт.</p>
      ) : (
        <p className="card-stock out">Нет в наличии</p>
      )}

      <button
        type="button"
        disabled={available <= 0}
        onClick={() => addToCart(product.id)}
      >
        В корзину
      </button>
      {inCart > 0 && <p className="card-incart">В корзине: {inCart}</p>}
    </article>
  )
}

export default ProductCard