
import { Link } from 'react-router'
import { useCart } from '../context/CartContext.js'
import { formatPrice } from '../utils/format.js'

function ProductCard({ product }) {
  const { getQuantity, addToCart } = useCart()

  const inCart = getQuantity(product.id)
  const available = product.stock - inCart

  const author = product.author ||
    (Array.isArray(product.authors)
      ? product.authors
          .map((item) => typeof item === 'string' ? item : item.name)
          .filter(Boolean)
          .join(', ')
      : product.authors)

  return (
    <article className="card">
      <Link to={`/products/${product.id}`} className="book-cover-link">
        {product.cover ? (
          <img
            src={product.cover}
            alt={`Обложка книги «${product.title}»`}
            className="product-cover"
            onError={(event) => {
              event.currentTarget.style.display = 'none'
              event.currentTarget.nextElementSibling.style.display = 'flex'
            }}
          />
        ) : null}

        <div
          className="book-placeholder"
          style={{ display: product.cover ? 'none' : 'flex' }}
        >
          <span className="placeholder-icon">📖</span>
          <span className="placeholder-label">КНИЖНЫЙ МИР</span>
          <span className="placeholder-title">{product.title}</span>
          <span className="placeholder-author">
            {author || 'Автор книги'}
          </span>
        </div>
      </Link>

      <span className="card-category">
        {product.category || 'Книга'}
      </span>

      <h2>
        <Link to={`/products/${product.id}`} className="title-link">
          {product.title}
        </Link>
      </h2>

      {author && (
        <p className="card-author">{author}</p>
      )}

      <div className="card-prices">
        <p className="card-price">{formatPrice(product.price)}</p>
      </div>

      {product.stock > 0 ? (
        <p className="card-stock">
          Осталось: {available} шт.
        </p>
      ) : (
        <p className="card-stock out">
          Нет в наличии
        </p>
      )}

      <button
        type="button"
        disabled={available <= 0}
        onClick={() => addToCart(product.id)}
      >
        В корзину
      </button>

      {inCart > 0 && (
        <p className="card-incart">
          В корзине: {inCart}
        </p>
      )}
    </article>
  )
}

export default ProductCard
